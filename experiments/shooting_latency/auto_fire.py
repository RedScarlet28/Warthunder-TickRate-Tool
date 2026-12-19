#!/usr/bin/env python3
"""
Auto-fire for the shooting-latency test: clicks the LEFT MOUSE BUTTON (or presses a key) at RANDOM intervals
while you have it switched on with a keybind, and logs the exact moment of every press, in the same format
as input_logger.py.

!! Only for PRIVATE custom battles with just your own accounts. This injects input into the game:
!! that is what macros do, and Gaijin's rules on macros apply. Use it at your own risk, never in
!! public matches.

Why random and not "every 1.5 s": the analysis needs presses that land at random points within the
tick cycle. 1.5 s is exactly 36 cycles of a 24 Hz tick, so a fixed 1.5 s rhythm would hit the SAME
point of the cycle every time and the measurement would see no tick at all. Default: uniform 1.0-2.0 s
(mean 1.5 s), plus sub-millisecond random jitter.

Keybinds (global, work while the game has focus; change them with --toggle / --quit):
  F8              start / pause firing      (high beep = firing, low beep = paused)
  Ctrl+Shift+F9   quit
The toggle key is swallowed by Windows, so the game never sees it.

Why it may have "done nothing" before, and what this version does about it:
  * It used to press K by default, which only fires if the gun is bound to K. It now clicks the left
    mouse button by default (no binding needed); --key k gives the old behaviour.
  * If War Thunder runs as administrator, Windows silently drops input sent by a normal program (UIPI).
    The script checks this at start and restarts itself as administrator (UAC prompt) when needed.
  * It only fires while War Thunder (aces.exe) is the active window, and now says so when it isn't,
    instead of silently waiting.

Usage:
  python auto_fire.py                       # left mouse button, F8 toggles, data/<today>/<this PC>/
  python auto_fire.py --key k               # press K instead (bind the gun to K in War Thunder)
  python auto_fire.py --toggle ctrl+f7      # another toggle keybind
  python auto_fire.py --test                # 5 harmless F24 presses (no game needed)
Then analyse with:  analyze_shooting.py --shooter-inputs <dir>/inputs_autofire_*.jsonl --fire-button autofire
"""
import argparse, ctypes, json, os, random, socket, sys, threading, time
from ctypes import wintypes

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from telemetry_logger import wall_ns  # noqa: E402

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
advapi32 = ctypes.WinDLL("advapi32", use_last_error=True)
shell32 = ctypes.WinDLL("shell32")
winmm = ctypes.WinDLL("winmm")

ULONG_PTR = ctypes.c_size_t


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR)]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD),
                ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR)]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [("uMsg", wintypes.DWORD), ("wParamL", wintypes.WORD), ("wParamH", wintypes.WORD)]


class _U(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT), ("hi", HARDWAREINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("u", _U)]


INPUT_MOUSE, INPUT_KEYBOARD = 0, 1
KEYEVENTF_KEYUP, KEYEVENTF_SCANCODE = 0x0002, 0x0008
MOUSEEVENTF_LEFTDOWN, MOUSEEVENTF_LEFTUP = 0x0002, 0x0004
MOD = {"alt": 0x0001, "ctrl": 0x0002, "shift": 0x0004, "win": 0x0008}
MOD_NOREPEAT, WM_HOTKEY = 0x4000, 0x0312
GAME_EXE = "aces.exe"

VK = {"space": 0x20, "enter": 0x0D, "tab": 0x09, "pause": 0x13, "insert": 0x2D, "home": 0x24, "end": 0x23,
      "pageup": 0x21, "pagedown": 0x22, "scrolllock": 0x91}
VK.update({chr(c).lower(): c for c in range(ord("A"), ord("Z") + 1)})
VK.update({str(d): 0x30 + d for d in range(10)})
VK.update({f"f{i}": 0x6F + i for i in range(1, 25)})
VK.update({f"num{d}": 0x60 + d for d in range(10)})

user32.SendInput.argtypes = [wintypes.UINT, ctypes.c_void_p, ctypes.c_int]
user32.SendInput.restype = wintypes.UINT


# ----------------------------------------------------------------------------- keybinds
def parse_bind(spec):
    """'f8', 'ctrl+shift+f9', 'alt+k' -> (modifiers, vk, label)."""
    parts = [p.strip().lower() for p in spec.split("+") if p.strip()]
    mods = 0
    for p in parts[:-1]:
        if p not in MOD:
            sys.exit(f"unknown modifier '{p}' in '{spec}' (use ctrl, shift, alt, win)")
        mods |= MOD[p]
    if not parts or parts[-1] not in VK:
        sys.exit(f"unknown key in '{spec}'. Use a-z, 0-9, f1-f24, num0-num9, pause, insert, home, end, pageup, pagedown")
    return mods, VK[parts[-1]], "+".join(p.upper() if len(p) <= 3 else p.capitalize() for p in parts)


# ----------------------------------------------------------------------------- input
def make_sender(key, mouse):
    if mouse:
        def send(down):
            i = INPUT(type=INPUT_MOUSE)
            i.u.mi.dwFlags = MOUSEEVENTF_LEFTDOWN if down else MOUSEEVENTF_LEFTUP
            return user32.SendInput(1, ctypes.byref(i), ctypes.sizeof(INPUT))
        return send
    vk = VK.get(key.lower())
    if vk is None:
        sys.exit(f"unknown key '{key}'. Use a-z, 0-9, f1-f24, space")
    scan = user32.MapVirtualKeyW(vk, 0)       # games read scan codes (DirectInput/raw input)

    def send(down):
        i = INPUT(type=INPUT_KEYBOARD)
        i.u.ki.wVk = 0; i.u.ki.wScan = scan
        i.u.ki.dwFlags = KEYEVENTF_SCANCODE | (0 if down else KEYEVENTF_KEYUP)
        return user32.SendInput(1, ctypes.byref(i), ctypes.sizeof(INPUT))
    return send


# ----------------------------------------------------------------------------- the game window / process
PROCESS_QUERY_LIMITED_INFORMATION, TOKEN_QUERY, TOKEN_ELEVATION = 0x1000, 0x0008, 20


def process_name(pid):
    h = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not h:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(520); n = wintypes.DWORD(520)
        if kernel32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(n)):
            return os.path.basename(buf.value).lower()
        return ""
    finally:
        kernel32.CloseHandle(h)


def foreground():
    """(process name, window title) of the active window."""
    h = user32.GetForegroundWindow()
    buf = ctypes.create_unicode_buffer(256); user32.GetWindowTextW(h, buf, 256)
    pid = wintypes.DWORD(); user32.GetWindowThreadProcessId(h, ctypes.byref(pid))
    return process_name(pid.value), buf.value


def game_pids():
    """PIDs of running aces.exe processes (Toolhelp snapshot)."""
    class PROCESSENTRY32W(ctypes.Structure):
        _fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD), ("th32ProcessID", wintypes.DWORD),
                    ("th32DefaultHeapID", ULONG_PTR), ("th32ModuleID", wintypes.DWORD), ("cntThreads", wintypes.DWORD),
                    ("th32ParentProcessID", wintypes.DWORD), ("pcPriClassBase", wintypes.LONG),
                    ("dwFlags", wintypes.DWORD), ("szExeFile", ctypes.c_wchar * 260)]
    kernel32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    snap = kernel32.CreateToolhelp32Snapshot(0x2, 0)
    pids, e = [], PROCESSENTRY32W(); e.dwSize = ctypes.sizeof(e)
    ok = kernel32.Process32FirstW(snap, ctypes.byref(e))
    while ok:
        if e.szExeFile.lower() == GAME_EXE:
            pids.append(e.th32ProcessID)
        ok = kernel32.Process32NextW(snap, ctypes.byref(e))
    kernel32.CloseHandle(snap)
    return pids


def is_elevated(pid):
    """True / False, or None if Windows won't say. A non-admin program can't open an admin program's token,
    so 'access denied' there means the game most likely runs as administrator."""
    h = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not h:
        return None
    try:
        tok = wintypes.HANDLE()
        if not advapi32.OpenProcessToken(h, TOKEN_QUERY, ctypes.byref(tok)):
            return True if ctypes.get_last_error() == 5 else None
        try:
            val, n = wintypes.DWORD(), wintypes.DWORD()
            if advapi32.GetTokenInformation(tok, TOKEN_ELEVATION, ctypes.byref(val), 4, ctypes.byref(n)):
                return bool(val.value)
            return None
        finally:
            kernel32.CloseHandle(tok)
    finally:
        kernel32.CloseHandle(h)


def relaunch_as_admin():
    params = " ".join(f'"{x}"' for x in [os.path.abspath(__file__)] + sys.argv[1:] + ["--no-elevate"])
    r = shell32.ShellExecuteW(None, "runas", sys.executable, params, HERE, 1)
    return r > 32


def beep(freq, ms, n=1):
    def run():
        for _ in range(n):
            kernel32.Beep(freq, ms); time.sleep(0.05)
    threading.Thread(target=run, daemon=True).start()


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=os.path.join(HERE, "data", time.strftime("%Y%m%d"), os.environ.get("COMPUTERNAME", socket.gethostname())),
                    help="default: data/<today>/<this PC> (same folder as start_shooting.ps1)")
    ap.add_argument("--key", default=None, help="press this key instead of clicking the left mouse button")
    ap.add_argument("--mouse", action="store_true", help="(default) click the left mouse button")
    ap.add_argument("--toggle", default="f8", help="keybind that starts/pauses firing (default F8)")
    ap.add_argument("--quit", default="ctrl+shift+f9", help="keybind that quits (default Ctrl+Shift+F9)")
    ap.add_argument("--min", type=float, default=1.0, help="shortest gap between presses, s")
    ap.add_argument("--max-gap", type=float, default=2.0, help="longest gap between presses, s")
    ap.add_argument("--hold-ms", type=float, default=50, help="how long the button is held (short = 1 burst)")
    ap.add_argument("--max", type=int, default=300, help="stop after this many presses")
    ap.add_argument("--any-window", action="store_true", help="fire even when War Thunder is not the active window")
    ap.add_argument("--no-elevate", action="store_true", help="don't restart as administrator even if the game runs as admin")
    ap.add_argument("--test", action="store_true", help="5 harmless F24 presses, no game, no keybind")
    a = ap.parse_args()
    if a.max_gap <= a.min:
        sys.exit("--max-gap must be larger than --min")
    mouse = a.key is None
    if a.test:   # harmless: F24 exists on no keyboard, nothing reacts to it
        a.key, mouse, a.max, a.min, a.max_gap = "f24", False, 5, 0.3, 0.6

    # admin check: input from a normal program into an admin game is dropped without any error
    me_admin = bool(shell32.IsUserAnAdmin())
    pids = [] if a.test else game_pids()
    if not a.test:
        if not pids:
            print(f"Note: War Thunder ({GAME_EXE}) is not running yet. Start it before switching firing on.")
        else:
            elev = [is_elevated(p) for p in pids]
            if any(elev) and not me_admin:
                print("War Thunder is running as administrator, so Windows would silently drop the clicks.")
                if a.no_elevate:
                    print("  --no-elevate given: continuing anyway. Run this window as administrator to fix it.")
                elif relaunch_as_admin():
                    print("  Restarted auto-fire as administrator in a new window (accept the UAC prompt).")
                    return
                else:
                    print("  Could not restart as administrator. Right-click START_autofire.bat > Run as administrator.")
            elif None in elev and not me_admin:
                print("Couldn't check whether War Thunder runs as administrator. If nothing fires, run this as administrator.")

    send = make_sender(a.key, mouse)
    btn_name = "autofire"
    os.makedirs(a.out, exist_ok=True)
    host = socket.gethostname().lower()
    path = os.path.join(a.out, f"inputs_autofire_{host}_{time.strftime('%Y%m%d_%H%M%S')}.jsonl")
    f = open(path, "w", encoding="utf-8")
    f.write(json.dumps({"ep": "_meta", "host": host, "keys": [btn_name], "source": "auto_fire.py",
                        "sent": "mouse_left" if mouse else a.key, "gap_s": [a.min, a.max_gap], "hold_ms": a.hold_ms,
                        "admin": me_admin,
                        "clock": "t_wall_ns = GetSystemTimePreciseAsFileTime; t_mono_ns = QPC; taken right before SendInput"}) + "\n")
    f.flush()
    winmm.timeBeginPeriod(1)

    state = {"on": a.test, "quit": False, "n": 0, "fail": 0}
    need_game = not (a.test or a.any_window)

    def press_once():
        t_wall = wall_ns(); t_mono = time.perf_counter_ns()
        ok = send(True)
        f.write(json.dumps({"t_wall_ns": t_wall, "t_mono_ns": t_mono, "btn": btn_name, "down": True, "injected": True}) + "\n")
        time.sleep(a.hold_ms / 1000)
        t_wall = wall_ns(); t_mono = time.perf_counter_ns()
        ok2 = send(False)
        f.write(json.dumps({"t_wall_ns": t_wall, "t_mono_ns": t_mono, "btn": btn_name, "down": False, "injected": True}) + "\n")
        f.flush()
        state["n"] += 1
        if not (ok and ok2):
            state["fail"] += 1
            print(f"\n  Windows refused the input (SendInput error {ctypes.get_last_error()}). Run as administrator?")

    def fire_loop():
        last_msg = 0
        while not state["quit"]:
            if not state["on"]:
                time.sleep(0.02); continue
            gap = random.uniform(a.min, a.max_gap)
            t_end = time.perf_counter() + gap
            while time.perf_counter() < t_end and state["on"] and not state["quit"]:
                time.sleep(0.005)
            if not state["on"] or state["quit"]:
                continue
            if need_game:
                proc, title = foreground()
                if proc != GAME_EXE and "war thunder" not in title.lower():
                    if time.time() - last_msg > 5:
                        print(f"\n  (waiting: War Thunder is not the active window; active is '{title or proc}')")
                        last_msg = time.time()
                    continue
            press_once()
            print(f"\r  presses: {state['n']}/{a.max}   ", end="", flush=True)
            if state["n"] >= a.max:
                state["on"] = False; print("\n  reached --max, stopped."); beep(500, 150, 3)
                if a.test:
                    state["quit"] = True

    th = threading.Thread(target=fire_loop, daemon=True); th.start()

    if a.test:
        print("TEST: 5 harmless F24 presses ...")
        th.join()
    else:
        tm, tv, tl = parse_bind(a.toggle)
        qm, qv, ql = parse_bind(a.quit)
        ok1 = user32.RegisterHotKey(None, 1, tm | MOD_NOREPEAT, tv)
        ok2 = user32.RegisterHotKey(None, 2, qm | MOD_NOREPEAT, qv)
        if not (ok1 and ok2):
            sys.exit(f"could not register {tl} / {ql} (another program uses them?). Pick others with --toggle / --quit.")
        sent = "left mouse button" if mouse else f"key '{a.key.upper()}'"
        print(f"Auto-fire ready{' (administrator)' if me_admin else ''}. Clicks the {sent} every {a.min}-{a.max_gap} s "
              f"(random), held {a.hold_ms:.0f} ms, max {a.max} presses.")
        if need_game:
            print("Only fires while War Thunder is the active window.")
        print(f"  {tl} = start/pause    {ql} = quit")
        print(f"Log: {path}")
        user32.SetTimer(None, 0, 1000, None)     # wake GetMessage every second so Ctrl+C works
        msg = wintypes.MSG()
        try:
            while not state["quit"] and user32.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
                if msg.message == WM_HOTKEY:
                    if msg.wParam == 1:
                        state["on"] = not state["on"]
                        if state["on"] and state["n"] >= a.max:
                            state["n"] = 0
                        print(f"\n{'FIRING' if state['on'] else 'paused'}")
                        beep(1200 if state["on"] else 400, 120)
                    elif msg.wParam == 2:
                        state["quit"] = True
        except KeyboardInterrupt:
            pass
        state["quit"] = True
        user32.UnregisterHotKey(None, 1); user32.UnregisterHotKey(None, 2)
    th.join(timeout=3)
    winmm.timeEndPeriod(1)
    f.close()
    extra = f" ({state['fail']} refused by Windows)" if state["fail"] else ""
    print(f"\n{state['n']} presses logged{extra} -> {path}")


if __name__ == "__main__":
    main()
