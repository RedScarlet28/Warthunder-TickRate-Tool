# 18 Nov 2026: plane vs Ostwind in a ground RB custom battle

**Setup:** you in a plane with 2 MGs, Salty in an Ostwind (ground SPAA), private custom battle, ground RB rules.
**Data:**
- **Your PC** (`data/20261118/DESKTOP-42SCBR7/`): audio, 81 fire presses by hand (plus 4 right clicks), clock pairing, and a packet capture (15.5 min).
- **Salty's PC** (`data/20261118/SALTY/`): audio and an input log. His Ostwind fire key was not logged, and there is no packet capture on his side.

**Scripts:**
- `explore.py`: own shots.
- `packets.py`: packet timing.
- `cross.py`: raw cross-PC histograms.
- `ostwind.py`: loud-event timing in both directions, with chance controls (added 27 Nov), output `ostwind.json`.

**Onsets:** `data/*/onsets_all.csv` (`audio_onsets.py --burst-gap-ms 0 --refractory-ms 8`).

## 1. A plane's network runs at 48 Hz even inside a ground battle
Game server 23.111.31.236:20054.

| Direction | This session (plane in ground RB) | 13 Nov (tank in ground RB) | 16 Nov (plane in air RB) |
|---|---|---|---|
| Server → you | **38 /s on a 48.5 Hz grid** (most common gap 20.25 ms, then 40.25 ms) | ≈ 31 /s on a 24.3 Hz grid (gap 41.1 ms) | ≈ 31 /s on a 49.1 Hz grid |
| You → server | **73 /s, 48.000 Hz grid** (gaps 10.25 and 20.25 ms) | 45–49 /s, 24 Hz + 48 Hz harmonic | 59 /s, 48.0 Hz |

- The 48.5 Hz grid holds in all seven 120 s windows (48.51–48.57 Hz). About 40 % of packets sit within ±3 ms of it; the rest are extra packets in between, as before.
- 48.5 is 2 × 24.3, so it looks like the same server send clock as the ground battles, just doubled.
- **So the update rate follows the vehicle you're in, not the game mode.** Being in a plane gets you 48 Hz both ways, even in a ground battle where the tanks run at 24.
- What this can't show: how often the server updates *Salty's tank* inside those packets. A 48 Hz stream can still carry tank positions at 24 Hz.

## 2. Your own gunshot in the plane doesn't wait for a 24 Hz or a 48 Hz tick
Press → first gunshot onset on your PC, 100–260 ms window: **70 of 81 fire presses matched** (27 Nov rerun; the first version also counted 4 right clicks).

| | This session (plane, ground RB) | Plane, air RB (16 Nov) | Tank, ground RB (13 Nov) |
|---|---|---|---|
| Median | **136 ms** | 148 ms | 148–153 ms |
| IQR | **15.2 ms** | 13.3 ms | 21–23 ms |
| 24 Hz sawtooth | **no** | no | yes (Z ≈ 46–92) |

- **A 24 Hz wait is ruled out.** On its own it would spread the delay by an IQR of at least 20.8 ms. The measured 15.2 ms is too tight for that, and removing a 24 Hz wait makes the spread worse (24.8 ms), not better.
- **The only phase lock is the game's 21.33 ms sound block:** Z = 20 at 46.875 Hz, against Z = 0.5 at 24 Hz.
- **A 48 Hz wait is ruled out too** (27 Nov, block-removal method as on 16 Nov):
  - After removing the sound block, only **4.1 ms** of IQR is left (n = 69).
  - A shuffled-delay control gives 9.4–11.2 ms, so the fit is real.
  - Removing an extra 48 Hz or 24 Hz wait on top makes it worse (12.8 and 18.3 ms).
  - A uniform 20.83 ms wait alone would have an IQR of 10.4 ms.
  - An earlier version of this file said a 48 Hz wait couldn't be ruled out; that is superseded.
- The plane is about 12 ms quicker than in the air battle (136 vs 148 ms). The test differs too (hand taps, other server), so treat that as "about the same".

## 3. Things seen but not explained yet
- **A second cluster 350–380 ms after your presses** (about 45 presses), and another at 400–450 ms. These are sounds on *your* PC, so they aren't Salty hearing you. They could be your rounds hitting (impact sounds, which would depend on range) or the hit-confirmation sound. Can't tell without knowing the distance or seeing the screen.
- **Salty's Ostwind as heard on your PC:** 3,110 onsets that aren't yours. The gaps between them are all over the place (20–80 ms clusters), far shorter than a 37 mm gun's rate of fire, so the detector is picking up shell bursts, hits and echoes too. This can't be cleaned up without Salty's press log.
- **The "double-fire" on Salty's PC** that you heard needs Salty's recording. On your own PC, the two MGs fire together: almost every tap gives a single onset.

## 4. Salty's PC (copied from his "Mega Drive Sharing" share into `data/20261118/SALTY/`)
Scripts: `cross.py` and `ostwind.py` (all times on Salty's clock). The clock offset to your PC was not constant: it slewed from about −845 to −958 ms over the run (−131 ppm, 120 ms in total), probably Windows time sync on Salty's PC. `load_clock` follows it with 5 s windows.

**Your plane's gunfire heard on Salty's PC (in the Ostwind):**
- Salty's recording is noisy: about 8.8 onsets per second in the background. Plain onset matching shows no peak.
- **Loud events** are onsets more than k× the loudness in the 2 s before your press. Counting only those, **19–29 of your 81 shots** produced one 200–320 ms after your click, depending on k (`ostwind.py`):

  | k | Matched | Median | IQR | By chance (shifted presses, median / p95) |
  |---|---|---|---|---|
  | 3 | 29 | 256.1 ms | 29.5 ms | 13 / 17 |
  | 4 | 25 | 256.6 ms | 29.4 ms | 8 / 11 |
  | 6 | 19 | 256.6 ms | 23.1 ms | 5 / 10 |

- **The median doesn't move with k (256 ms)**, so the cluster is real. But the match rate is too low to say anything about lost taps here.
- Compared with the earlier runs:

| Path | Press → heard on the other PC | Minus the shooter's own sound |
|---|---|---|
| **Plane → Ostwind, ground RB (18 Nov)** | **≈ 256 ms** (n = 19–29) | **≈ 120 ms** |
| **Ostwind → plane, ground RB (18 Nov)** | (no press log) | **≈ 137 ms** (n = 68) |
| Tank → tank, ground RB (13 Nov) | 305–332 ms (median 327) | 152–184 ms (median 178) |
| Plane → plane, air RB (16 Nov) | 318 ms | ≈ 170 ms |

- **Both directions of the plane/Ostwind path look about 40–60 ms quicker than tank to tank.**
- **Caveats:**
  - In-game ping wasn't written down.
  - The in-game sound-travel-delay setting is unknown; if it was on, distance adds delay.
  - The samples are small.
  - The press-free direction rests on loud-event matching.
- **The "double-fire":** in 5 shots a second loud event follows the first about 110–140 ms later (250→370, 241→362, 277→390, 278→398, 284→…). That's roughly 3 ticks at 24 Hz (125 ms), but it's too few cases to call. It could just as well be the second MG, an echo or the rounds hitting.

**Salty's Ostwind as heard in your plane (27 Nov, no press log needed):**
- **Method:** in the engagement (440–915 s after your recording started), take the loudest 3 % of onsets on Salty's PC that are more than 1 s from any of your presses, and look for a loud onset on your PC 60–200 ms later.
- **68 of 100 matched**, median **136.5 ms**, IQR 19.7 ms.
- **Controls:** shifting your PC's onsets by 5 s gives 6/100. The quiet stretch before the fight (160–420 s) gives 1/103.
- **What it measures:** "sound on Salty's PC → the same sound on yours", i.e. remote − own. The comparisons are about 120 ms the other way, and 150–185 ms tank to tank.
- **What the events are:** "Salty-originated loud events", most likely Ostwind fire; impacts can't be excluded.
- **Second peak:** a 340–380 ms one shows up for only 8 of the 100, so it isn't a stable feature.

**Salty's Ostwind own shot: can't be timed.** His input log has only **20 left-mouse presses** (plus 3 right clicks), and none of them is followed by a loud gunshot on his own PC. He most likely fired with a different button or key, which the logger doesn't record by default (only the left mouse button). So the Ostwind tick test is still open.

## Next run
- Salty: start the logger with his real fire key (`-Keys <key>`), or fire with the left mouse button.
- Both: write down the in-game ping, and turn off the sound-travel delay (or keep the distance fixed).
- Fly or park close to the Ostwind so your shots stand out above his engine noise.
