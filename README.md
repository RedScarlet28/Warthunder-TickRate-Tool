# War Thunder Netcode Experiment

Measuring War Thunder's real server timing, update rates and hit-registration behaviour with two PCs, passive packet capture, the official localhost telemetry API (port 8111), synchronized high-frame-rate video and server replays.

## Results so far

Videos: [Part 1](https://youtu.be/AaZoNhMdBb8) (tanks and planes) · [Part 2](https://youtu.be/dDOaDyw40TE) (naval, planes in ground battles, when a hit counts).

**Part 1: tanks and planes** ([FINDINGS](experiments/shooting_latency/analysis/20261113_findings/FINDINGS.md), [18 Nov plane vs Ostwind](experiments/shooting_latency/analysis/20261118_plane_vs_ostwind/FINDINGS.md))
- A tank's own shot waits for a **24 Hz client fire tick** (the same at 60 and 120 FPS). A plane's shot shows no tick.
- Server updates arrive on a **≈ 24.3 Hz** grid with a tank and **≈ 48.5 Hz** with a plane, **also inside a ground battle**. So the rate follows the vehicle, not the mode.
- The other player hears your tank shot **≈ 327 ms** after the click (4 runs, 305–332 ms).
- Short air taps often never reach the other player (≈ 22 %; 50 % for taps under 50 ms).

**Part 2: naval and hit timing** ([27 Nov, 7 km](experiments/shooting_latency/analysis/20261127_ships/FINDINGS.md), [10 Dec, 0.4 km](experiments/shooting_latency/analysis/20261210_ships/FINDINGS.md))
- A ship's own shot **doesn't wait for a tick**: gun heard ≈ 156 ms after the click (n = 168).
- The server sends ship updates at **≈ 24.3 Hz, on the same clock for both players**. Uplink 24.000 Hz.
- The "he fired" message reaches **both PCs ≈ 70 ms after the click**, in the same server send tick (a ≈ 40 ms sawtooth). This is the first time the server's own send tick shows up in the data.
- **Hits are decided on the server when the shell arrives**: shooter and target get the impact message in the **same server tick** (n = 181 + 134). A miss sends nothing.
- The biggest delay is on the receiving PC: the other player's shot is heard after **≈ 346 ms**, of which only ≈ 70 ms is network. The client holds remote gunfire back ≈ 270 ms on a fixed schedule. Movement is extrapolated, not held.
- At 7 km the target's PC runs the shell from its real fire time: the same splash plays a median **86 ms later on the shooter's PC** than on the target's (n = 12).

**Corrections to Part 1** ([GAP_AUDIT_20261127.md](GAP_AUDIT_20261127.md)): the remote delay is ≈ 327 ms, not 315; the 24 Hz tick is the client's fire tick, not the server tick; "ground battles run at 24" should read "tanks run at 24".

**Still open:** the server's internal simulation rate (R1). The captures show how often the server *sends*, not how often it *simulates*. The traffic is encrypted; messages were identified by timing and the 2-byte header only, and nothing was decrypted.

## Start here
1. **[research/01_RESEARCH_DOSSIER.md](research/01_RESEARCH_DOSSIER.md)**: everything Gaijin has officially said, community claims, and what Gaijin's open-source Dagor Engine code shows (tick-rate constants, lag compensation, interpolation).
2. **[PLAN.md](PLAN.md)**: the full experiment plan: the 7 different "rates", hypotheses H1–H9, experiments A–M (L = shooting latency by sound, M = ship hit timing), statistics, timeline, deliverables.

## Layout
```
PLAN.md                         master experiment plan
research/01_RESEARCH_DOSSIER.md sourced findings (official / source code / community)
research/raw/                   paste primary sources here (e.g. Anton's 2017 Reddit post)
reference/dagor_engine_netcode_src/  copies of the relevant DagorEngine files (Gaijin, BSD-3)
tools/
  telemetry_logger.py   polls 127.0.0.1:8111 at up to ~100 Hz -> JSONL with ns timestamps
  capture_packets.ps1   passive tshark UDP header capture (ring buffer + clock metadata)
  analyze_pcap.py       game-flow detection, send rates, inter-arrival comb, Rayleigh periodicity, gaps
  compare_tracks.py     Exp. C: where A is vs where B sees A -> per-object update rate, error, tau
  video_event_timer.py  frame-accurate onset detection in ROIs (muzzle / spark / server hit-lines)
  sync_flash.html       clock + flash + binary-second page for filming both screens (clock sync check)
  new_session.ps1       creates data/session_YYYYMMDD_NN/ with the standard layout + log
templates/session_log.md
data/  analysis/  report/
```

## Quick start (each PC)
```powershell
pip install -r tools\requirements.txt
.\tools\new_session.ps1                      # creates data\session_YYYYMMDD_NN
.\tools\start_recording.ps1                  # capture + telemetry + hotkeys, as detached processes
#   ... play; Ctrl+Shift+1..9/0/M = markers (high beep = OK, three low beeps = recording problem)
.\tools\stop_recording.ps1                   # stops everything, lists what was captured
python -I tools\analyze_pcap.py data\session_...\pcA\pcap\<file>.pcapng --out analysis\session_...\pcA --windows 30
```
On PC-B: `.\tools\start_recording.ps1 -Pc pcB -Interface <n>` (list interfaces with `.\tools\capture_packets.ps1 -ListInterfaces`).
The recorders don't depend on any terminal window, so closing windows or tabs can't stop them.

## Ground rules
Passive observation only: no memory reading, injection or client modification (Easy Anti-Cheat). No latency/loss injection in public matches. See the dossier §5.

## What is in this repository
The source, documentation, analysis outputs and packet captures (`.pcapng`) are versioned here.

Raw recordings are **not** in git — they are 100–250 MB per `.wav` and the edit folder alone is ~39 GB. That covers:

- `video/` (renders, edit media, stems)
- raw `*.wav` audio recordings
- raw `*.jsonl` telemetry and marker logs

Derived results (`.onsets.csv`, `.csv`, `summary.json`, figures) are committed, so every published number can be traced back. Raw captures are published as release assets where needed; see the Releases page.
