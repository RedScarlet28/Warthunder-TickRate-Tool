# Part 2: what we have and what we don't (1 Dec 2026)

**What part 2 has to answer.** The first video's description and the pinned correction promised three things for part 2:

1. **Naval tick rate.**
2. **48 Hz planes inside 24 Hz ground battles.**
3. **When a hit really counts on the server.** This is the server tick (R1), and the only thing that can settle "10 Hz server" for good.

**Status in one line:** topic 2 is mostly ready. Topic 1 has its packet rate but not its fire tick. Topic 3 has no data yet. A single 1.5–2 h session can fill all three gaps.

---

## 1. Naval tick rate

| Have | Source |
|---|---|
| **Server updates to a ship arrive on a ≈ 24.25 Hz grid** (29 packets/s), the same as tanks and unlike planes (48.5 Hz). The uplink is on 24.000 Hz (39 packets/s). | 27 Nov capture, your PC (`analysis/20261127_ships/packets.txt`) |
| Click → own salvo sound ≈ 144 ms (IQR 24 ms, n = 15), in line with tanks and planes | `analysis/20261127_ships/hits.json` |
| A 128 mm shell takes ≈ 12.3 s to fly 7.09 km; you can't hear the other ship's guns at that range, so the splashes are clean | same |
| The **same splash plays ≈ 86 ms later on the shooter's PC** than on the target's (n = 12, −106 to +320). So the target's PC runs the shell from its fire time and is not ≈ 175 ms behind. | `analysis/20261127_ships/FINDINGS.md` |

| Missing | Why it matters | How to get it |
|---|---|---|
| **Naval fire tick** (does a ship's shot wait for a 24 Hz tick, as in tanks?) | This is the headline number for "naval tick rate". 15 salvos can't show it: a tick test needs ≥ 150 presses. | ≥ 150 single-gun shots at random intervals, press log on, then `tick_sawtooth.py` |
| Salty's packet capture | Without it the naval rate is one PC and one run | Starts automatically now; check `[OK ] capture file` |
| Shooter video | Separates "the shooter's splash waits for the server" from "the distant splash sound just starts slowly" | OBS at 120 fps on the shooter's side, zoomed on the target |
| Metadata | Ping, client version, sound-travel setting, server region | Write them down at the start |

## 2. 48 Hz planes in 24 Hz ground battles

| Have | Source |
|---|---|
| A plane gets ≈ 48.5–49 Hz updates **even inside a ground battle**; tanks get ≈ 24.3 Hz. So the rate follows the vehicle, not the mode. | 18 Nov and 16 Nov captures, your PC |
| The plane's own shot waits for **no 24 Hz or 48 Hz tick** (4.1 ms of spread left after removing the sound block; chance level 9.4 ms) | `analysis/20261118_plane_vs_ostwind/FINDINGS.md` |
| Plane → Ostwind: heard ≈ 256 ms after the click (≈ 120 ms more than the plane's own sound, n = 19–29). Ostwind → plane: ≈ 137 ms more (n = 68). Both are ≈ 40–60 ms quicker than tank to tank. | same, `ostwind.json` |
| Tanks fire on a 24 Hz client tick (3 runs), with the same result at 120 and 60 FPS | main FINDINGS |

| Missing | Why it matters | How to get it |
|---|---|---|
| **The Ostwind's own fire tick** (Salty's fire key wasn't logged) | The story is "the plane runs at 48 Hz, the tank shooting at it runs at 24 Hz". The second half is measured for tanks, but not for the AA tank in the same battle. | Salty fires on the left mouse button, or starts with `-Keys <key>`: ≥ 150 single shots |
| **The Ostwind's update rate in the same battle** (Salty's capture) | Shows both rates side by side in one match, which is the cleanest on-screen proof | Salty's capture (now automatic) |
| Who decides a hit between the plane and the AA tank | That is the part players actually feel | Belongs to topic 3 |
| A second day, metadata | Air rests on one run, with ping and sound-travel setting unknown | Repeat once, write things down |

## 3. When a hit counts (server tick R1)

| Have | Source |
|---|---|
| **Nothing direct.** The server tick is only bounded at ≥ ~17 Hz. | PLAN R1 |
| Indirect: the target's PC runs shells from their fire time (splash test above) | 27 Nov ships |

| Missing | Why it matters | How to get it |
|---|---|---|
| **Any recorded hit.** No session has one: the 27 Nov shells all landed next to the ships on purpose, and no other session had video or damage events. | Without hits there is no "when does a hit count", and the pinned comment promised this test | Fire some salvos *onto* the ship as well (≥ 30 hits, besides the near misses) |
| Hit marker and damage timing on both PCs | Shooter's hit marker vs target's damage, per shell | OBS at 120 fps on both PCs with `sync_flash.html` at start and end; game audio on both |
| ≥ 150 server-decided events | Phase-folding them against the downstream packet grid is the only direct R1 measurement we have planned | Near misses count too, as long as both PCs time the same shell: one gun per salvo |
| Both packet captures | Needed for the folding | Automatic now |

---

## Things the first video leaned on that part 2 could fix

- **The "10 tick" myth explanation** (server replays record 10–15 positions a second) comes from Gaijin's documentation. We never analysed a replay ourselves. One replay from any of our custom battles would make it ours. *(Exp. I; not done)*
- **The ghost-shell explanation** (you aim at a guess of where the target is) is an inference from the delays. A side-by-side of what each player sees in the same second would show it directly. *(Exp. C / D; not run)*
- **"Raw data is on GitHub"**: the audio files (100–250 MB each) still aren't published as a GitHub Release.
- **Gameplay footage:** the 27 Nov run has no video. Part 2 needs our own clips of the ship test (the splash, the 12 s flight) and of the plane vs Ostwind.

## Suggested session (one evening, both PCs, private custom battle)

**Before:**
- The updated scripts are already on Salty's share; he doesn't need to copy anything.
- He double-clicks `START_salty_reference.bat` and checks that `[OK ] tshark` and `[OK ] capture file` appear.
- Salty's tshark needs the Npcap driver, which a winget install of Wireshark skips: he installs it once from https://npcap.com/#download (default options). The start window says so if it's missing.
- Both start OBS at 120 fps and open `tools/sync_flash.html` (at the start and at the end).
- Write down ping, client version, region and the sound-travel setting.

| Block | Time | What | Fills |
|---|---|---|---|
| A. Ships at ~7 km | 40 min | One gun per salvo, random gaps above reload. ≥ 150 near misses, then ≥ 30 hits. Swap roles halfway. | Naval fire tick, R1 folding, hit timing (topics 1 and 3) |
| B. Plane vs Ostwind | 30 min | Salty in the Ostwind fires ≥ 150 single shots on the left mouse button at your plane flying straight; then you fire single bursts at the parked Ostwind | Ostwind fire tick, both rates in one match, AA hit authority (topics 2 and 3) |
| C. Replay | 5 min | Save the server replay of block A or B | The "10 tick" explanation, our own data |

**After:** run `STOP_recording.bat` on both PCs and copy Salty's folder over. The analysis scripts for every block already exist.
