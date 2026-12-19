# 27 Nov 2026: ships at 7.09 km (Exp. M, first run)

**Setup:**
- Two German Leopard-class ships with 128 mm main guns, 7.09 km apart, in a private naval custom battle.
- Both PCs recorded game audio, mouse presses and clock pairing. There is a packet capture on your PC only.
- The run lasted 5.5 min (10:22–10:27).
- **Not written down:** sound-travel setting, ping, client version. There is no video.

**Data:** `data/20261127/DESKTOP-42SCBR7/` and `data/20261127/SALTY/` (Salty's files were copied from his share).

**Scripts:**
- `common.py`: loaders. All times are on Salty's clock; the clock offset was stable (−622 to −628 ms, pairing delay 0.4 ms).
- `env.py`: caches the loudness envelopes in `env.npz`.
- `shots.py` / `delays.py`: finds loud events.
- `hits.py`: per-shot timings, output `hits.json`. Its `tone` / `explosion` fields are the shooter's and the target's splash sounds (named before we knew nothing hit).
- Plots: `overview.png` (whole run), `z3.png` (every impact), `spec.png` (spectrograms).

## What is on the recordings

No shell hit a ship. Every salvo landed next to the target, where it was aimed (confirmed by you after the run). Each salvo produces three sounds:

1. **The shooter's own guns, about 144 ms after the click.**
   - n = 15, IQR 24 ms. This matches the 128–175 ms seen in tanks and planes.
   - Two onsets (78 and 105 ms) were probably picked from a click noise just before the salvo.
2. **About 12.3 s later, the splash next to the target ship, on the target's PC.**
   - Click → splash ranges from 12.02 to 12.45 s (median 12.32), the same in both directions.
   - It is loud because it lands right next to the listener.
   - The guns themselves are *not* audible across 7 km. So the loud events with no click in the recordings are these splashes, not gunfire.
3. **At about the same moment, a steady ~1 s tonal sound on the shooter's PC.**
   - Since nothing hit, this is not a hit confirmation. Most likely it is **the same splash as the shooter's PC plays it**, heard from 7 km through the zoomed view, so it sounds quieter and tonal.
   - It was found for 12 of the 15 salvos. The other 3 were missing or too quiet, maybe because the camera was elsewhere.
   - About 2.8 s later the shooter's PC often plays a second, speech-like sound, probably a crew callout.

## The same splash on both PCs

`splash on the shooter's PC − splash on the target's PC`, for the same salvo (n = 12). This is item (2) of Exp. M.

| | Value |
|---|---|
| Median | **+86 ms** (the shooter's PC plays it later) |
| IQR | 147 ms |
| Range | −106 to +320 ms |

Per shot (ms): 84, 149, −2, 87, 139, 320, 201, −8, 134, −50, −106, −4.

**What this says:**
- **The target's PC is not behind.** It received the shot about 175 ms after the shooter fired (the remote path measured in tanks). If it simply ran the shell from the moment the shot arrived, its splash would come about 175 ms *after* the shooter's. No salvo came close: the target's splash was never more than 106 ms behind, and usually it was ahead.
- **So the target's PC most likely runs the shell from the time it was fired** (catching up on the delay), and the splash lands on time there.
- **The shooter's PC plays its splash about 86 ms later than that.** One possibility is that the shooter's impact effects wait for the server (about a round trip; ping was 60–70 ms in earlier sessions). Another is that the distant splash sound simply starts more slowly. Audio alone can't tell these apart. Video of the shooter's zoomed view, or a packet capture on both PCs, would.

**Why the spread is wide (−106 to +320):**
- A salvo is several shells landing over a few hundred ms, and the two PCs may not pick up the same shell as the first one they hear.
- The distant splash is quiet and starts slowly, so its onset is less precise.
- n = 12 is small, so there is no tick estimate (R1) from this run.

## Naval packet rate (your PC)

`packets.py` -> `packets.txt` (game server 178.154.231.49:20029, 355 s):
- **Server → you:** 29.4 packets/s on a **24.25 Hz grid**. The most common gap is 40.25 ms. This is the same as with a tank (≈ 24.3 Hz), not the planes' 48.5 Hz.
- **You → server:** 38.6 packets/s on a 24.000 Hz grid (gaps of 40, 10, 20 and 30 ms), like the tank uplink.
- One run, your PC only. Salty's side wasn't captured.

## What is still needed for R1 (Exp. M as planned)

- **Single-gun fire** (or one shell per salvo), so that one shell is one splash on both PCs.
- **Keep aiming next to the ship** as in this run: a splash every time, no damage, no repairs.
- **≥ 150 shells.** This run had 15.
- **Video on the shooter's side**, to time the shooter's own view of the splash.
- **A packet capture on Salty's PC.** It now starts automatically (28 Nov); check `[OK ] tshark` and `[OK ] capture file` on both PCs.
- **Write down** ping, client version and the sound-travel setting.
- **Range:** 7 km works well. The 12 s flight keeps the shot, the impact and the tone far apart, and at this range the guns themselves are not audible on the other PC, which keeps the impacts clean.
