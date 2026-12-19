# 10 Dec 2026: boats shooting each other at ~0.4 km

**Setup (from the HUD in the videos):**
- Two small boats, stationary, about 0.37–0.65 km apart, in a naval custom battle.
- Both PCs at 120 FPS. Ping 36 ms (you) and 33 ms (Salty), 0 % packet loss.
- Sound-travel delay was evidently **off**: Salty's gun is heard on your PC 0.35 s after his click, while sound at 0.4 km would need 1.1 s.
- Single taps about every 1.4 s.
- **Firing blocks** (seconds from the start of your recording):
  - you: 22–147 s and 275–395 s;
  - Salty: 150–270 s and 395–448 s.

**What was recorded:**

| | Your PC | Salty's PC |
|---|---|---|
| Fire presses | 183 | 138 |
| Game audio recorder | ✔ 472 s | ✘ **wrong device**: it looped back his monitor's HDMI output, which carried only a short burst every ~30 s |
| Packet capture | ✔ | ✔ (first time; the automatic start worked) |
| Clock pairing | ✔ | reference |
| Video | ✔ OBS, 48 fps, 2 files (the first starts before the recorders and isn't used) | ✔ ShadowPlay, ~57 fps variable, 292 s. **No game sound** either: same HDMI device. |

So Salty's side has clicks, packets and picture, but no sound. Everything below that needs a sound on Salty's PC is missing.

**Data:** `data/20261210/DESKTOP-42SCBR7/`, `data/20261210/SALTY/`, `data/20261210/video/`. The videos and wav files are git-ignored.

**Scripts:** `common.py`, `env.py`, `sync.py`, `remote.py`, `own_hist.py`, `impacts.py`, `packets.py`, `phase.py`, `pk_eta.py`, `pk_big.py`, `pk_ticks.py`, `pk_pershot.py`, `pk_flags.py`, `pk_fire.py` (needs the header extract described in its docstring), `motion.py`, `vis_own.py`. The tick tests ran with `tick_sawtooth.py` (output in `sawtooth_own/` and `sawtooth_remote/`).

## 1. Your own naval gun: no 24 Hz tick

Click → own gunshot on your PC (n = 168 of 183):

| | Value |
|---|---|
| Median | **156 ms** |
| 5–95 % | 126–198 ms |
| IQR | 30.5 ms |

- Removing a 24 Hz wait only lowers the IQR to 27.6 ms. A blind scan finds nothing better than noise, and there's no sawtooth.
- Phase lock at 24 Hz is weak (Z = 2.8). The only strong lock is the sound card's mixing block (Z = 46 at 46.875 Hz).
- **So a ship's shot doesn't visibly wait for a 24 Hz tick, unlike a tank's** (tanks gave a clear 24 Hz sawtooth on 13 Nov). The 30 ms spread is wider than in planes (15 ms), probably because the naval gun sound rises slowly, which blurs the onset.

## 2. Salty's shot heard on your PC: 346 ms

For each of Salty's clicks with none of yours within 3 s (n = 117 of 130 matched):

| | Value |
|---|---|
| Median | **346 ms** |
| 5–95 % | 302–376 ms |
| IQR | 30.5 ms |

- A chance control (clicks shifted by 3–8 s) gives a flat 17 per 50 ms bin; the 300–400 ms bins hold 71 and 53.
- No 24 Hz pattern (Z = 0.3; removing a 24 Hz wait gives 28.9 ms).
- **Remote minus own:** if Salty's own delay is like yours (156 ms), the network path adds about **190 ms**. That is the same as tank to tank on 13 Nov (152–184 ms), but ping was only 33–36 ms this time against 60–70 then. So the extra delay is mostly buffering on the way, not the network itself.
- The remote spread (30.5 ms) is no wider than your own-shot spread, so no extra server tick wait is visible on this path.

## 3. Server updates: ~24.3 Hz, the same beat on both PCs

Both PCs talked to the same game server (188.42.39.244:20066). The per-PC figures are in `packets.json`:

| | Your PC | Salty's PC |
|---|---|---|
| Server → you | 29.3 /s, grid **24.26–24.30 Hz** | 29.5 /s, grid **24.26–24.30 Hz** |
| You → server | 42.0 /s, grid **24.000 Hz** | 41.2 /s, grid **24.000 Hz** |

- **Same beat** (`phase.py`): on Salty's clock, Salty's downstream packets arrive a median 3.1 ms after the nearest of yours (10–90 %: −1.1 to +6.0 ms, n = 13 630). The difference grows steadily from 0.7 to 6.1 ms over the run, which looks like capture-clock drift rather than the game.
- So **the server sends both players their updates on one shared ~24.27 Hz clock.** This is the clearest sign so far of a server-side rate (R2) at ~24 Hz for ships and tanks. It is still not the server's simulation step (R1).
- This matches the 27 Nov ship capture (24.25 Hz) and tanks (24.3 Hz), and differs from planes (48.5 Hz).

## 4. Hits/impacts: the server tells both players in the same tick

Even without Salty's sound, the packet captures show each impact. After every shot, the server sends a burst of extra bytes to **both** PCs (`pk_eta.py`, `pk_ticks.py`, `pk_pershot.py`). The two PCs' packets are paired into server ticks of 41.2 ms (99 % of ticks have a packet on both PCs).

**Extra bytes per tick after the click** (from `pk_ticks.json`):

| Shooter | Event ticks after the click | Peak, your PC | Peak, Salty's PC |
|---|---|---|---|
| You (n = 181) | ticks 12–15 (≈ 495–620 ms) | +100 B | +79 B |
| Salty (n = 134) | ticks 14–17 (≈ 575–700 ms) | +83 B | +107 B |

- Outside the event the extra bytes stay at about 10–25 B per tick.
- **Same tick on both PCs:**
  - Per shot, the excess bytes on the two PCs correlate at **0.74 (your shots) and 0.77 (Salty's) in the same tick**, and at most 0.15 one or two ticks apart.
  - Per shot, the event packet reaches Salty's PC a median 2.3 ms (your shots) and 3.3 ms (Salty's shots) after yours. That is the capture-clock drift from section 3, not the game.
  - **So neither the shooter nor the target gets the impact first.** The server sends it to both in one tick, which points to the server deciding impacts and hits and broadcasting them on its ~24.27 Hz send clock.
- **Click → impact packet:** median **541 ms** for your shots and **566 ms** for Salty's (10–90 %: about 420–740 ms). The spread includes the shell's flight, which changed as the range changed (0.37–0.65 km).
- **Packet → sound on your PC:** for Salty's shells, the next sound on your PC (the impact on your boat) comes a median **160 ms** after the packet (10–90 %: 81–315 ms). That matches your click → own gunshot (156 ms). So your client takes about **150 ms from "event" to "sound"**, whether the event is your own click or a server message.
- This also explains the sound group 700–850 ms after Salty's clicks (median 747 ms): it is roughly the ~570 ms packet plus that ~160 ms client delay.

**What it doesn't give yet:**
- It doesn't tell a hit from a splash: both are server events, and the payload isn't decoded.
- It doesn't give the server's simulation step (R1). The messages can only arrive on the 24.27 Hz send grid, so a finer server step would be hidden by it.
- It doesn't show when each player's screen shows the hit. That needs Salty's sound or synced videos.

## 5. What's inside the packets (`pk_flags.py`, `pk_fire.py`)

**The game traffic is encrypted.**
- After a 2-byte header, the payload looks random: 7.95 bits of entropy per byte, and almost no payload ever repeats.
- The captures also keep only the first 54 payload bytes (`-s 96`).
- Decrypting would mean pulling keys out of the running game. That isn't passive measurement and goes against the EasyAntiCheat rule, so it wasn't attempted.

**The 2-byte header is readable** and splits the traffic into types:

| Header | Direction | Rate | Typical length | Behaviour |
|---|---|---|---|---|
| `4000` | down | 22 /s | 34 B | the regular state stream (24.27 Hz grid) |
| `c000` | down | 6–7 /s | 124 B | **extra messages after shots** (below) |
| `4000` / `4001` | up | 38–39 /s | 66–67 B | your inputs (24 Hz grid plus extras). Salty's client uses `4001`, yours `4000`. |
| `c000` / `c001` | up | 1.8 /s | 20 B | every ~545 ms; acknowledgements? |
| `ffff` | both | 1.0 /s | 16 B | keep-alive, once a second |

**`c000` after a click:** after **either** player's click, both PCs receive extra `c000` packets in two waves:
- at **60–100 ms** after the click;
- again two ticks later at **140–190 ms**.

The first `c000` after a click arrives a median **67–74 ms** after it, the same on both PCs and whoever fired. So it is the server relaying the shot to both players. Which encrypted message is the shot itself can't be confirmed.

**What follows, if `c000` carries the shot:**
- Salty's shot reaches your PC after ~70 ms, but you **hear** it after 346 ms. So about **270 ms** pass on your PC between the message and the sound.
- For impacts it's only ~160 ms (section 4), and for your own click 156 ms.
- So **remote gunfire is held back about 100 ms longer than impacts**, most likely in the client's playback schedule for other players' events (about 2–3 ticks). This is a hold on **events** (gunfire). It says nothing about where other vehicles are drawn: Gaijin states that movement is **extrapolated** (Anton 2017, research/raw/anton_reddit_2017.md), and we did not measure positions.
- The network itself is only ~70 ms of the 346 ms.

This is the strongest evidence so far that the "remote delay" is mostly deliberate client-side buffering, not the connection. It is still an inference: it rests on `c000` being the shot message.

## 6. Salty's replay and hit exports (`wrpl.py`, `wrpl_events.py`, `hit_vs_miss.py`)

**The replay can be read.** The saved client replay (`2026.12.10 22.22.55.wrpl`, Salty's PC) is not encrypted, only compressed. Reading it offline from the file is passive and doesn't touch the game.
- The framing follows the public wrpl-inspector library (github.com/maxsupermanhd/wrpl-inspector). Each message has a size, a type and a **millisecond timestamp**.
- The file holds 191,898 messages covering battle time 603–3402 s. 177,762 of them are game messages (type 4).
- The message bodies are only partly understood. What's used below is the message header, the boat id and the message length.

**Shots and damage, found with the two exported hits:**
- Around both exported hits (battle time 1383.31 s and 1442.91 s) the replay shows the same pattern. Two short messages tagged with the **shooter's** boat come first (`ff0f…` with byte 5 = `1b`, then `1c`). About 0.4–0.5 s later comes a burst of large messages (200–520 bytes) tagged with the **target's** boat. Boat ids: `81d8` = yours, `8198` = Salty's.
- Using that pattern over the whole run:

| | Shot messages | Shots followed by damage | Hit rate | Shot → damage (10 / 50 / 90 %) |
|---|---|---|---|---|
| your boat fires | 199 (183 clicks detected) | 30 | 15 % | 408 / **450** / 467 ms |
| Salty's boat fires | 119 (138 clicks detected) | 24 | 20 % | 447 / **492** / 506 ms |

- Shot → damage is the **shell's flight time**. It agrees with the exported hits: 383 m at 960 → 810 m/s ≈ 0.43 s for you; 402 m at 850 → 712 m/s ≈ 0.51 s for Salty.
- The shot messages line up with the clicks: one sharp peak for each player, IQR 23–31 ms.
- In Salty's replay, **your** shots are stamped at the same offset from your click as **his own** shots are from his click (difference 6 ms). So the replay stamps a shot with the time it was fired on the server, not with when Salty's PC heard about it. The replay therefore can't show the remote delay. It does give clean shot, hit and flight times.

**The "impact packets" are hit messages.** The shots were split into hits and misses using the replay, and the extra server bytes were averaged per tick after the click (bytes above normal, both PCs):

| | n | ticks 12–16 after the click, your PC | same, Salty's PC | the other ticks |
|---|---|---|---|---|
| your shots that **hit** | 30 | 490, 384, 248, 97 (from tick 12) | 335, 310, 272, 106 | ~0–30 |
| your shots that **missed** | 151 | flat, ~20 | flat, ~20 | ~20 |
| Salty's shots that **hit** | 23 | 132, 360, 238, 111 (from tick 13) | 168, 496, 255, 138 | ~0–40 |
| Salty's shots that **missed** | 111 | flat, ~20 | flat, ~20 | ~20 |

- **A miss sends nothing extra; a hit sends a burst of ~1 kB to both players in the same ticks.** This is the per-hit damage report seen in the replay. The burst starts ~12 ticks (≈ 495 ms) after your click and ~13–14 ticks (≈ 535–575 ms) after Salty's, matching the flight-time difference.
- Timeline of one hit, on Salty's clock:
  1. the click;
  2. the shot is relayed to both PCs after ~70 ms (`c000`, section 5);
  3. the shell flies 450–490 ms;
  4. the damage burst reaches both PCs about 540–570 ms after the click;
  5. your PC plays the impact sound ~160 ms after that (section 4).
- Click → damage on the wire ≈ shot uplink and tick (~70 ms) + flight (~450–490 ms). Only a few tens of ms are left for waiting on ticks and the downlink. **The server works out the hit as soon as the shell arrives and reports it in the next tick or two.**

## 7. Server tick vs client hold (`tickfold.py`, `tickfold2.py`, `timeline_fig.py`)

**The server relay waits for the next tick. The sound does not.**
- Each click was given a phase inside the 41.2 ms server tick (taken from the regular `4000` packets on Salty's PC).
- Then the delays were plotted against that phase.
- In the table, a slope of about −41 ms per tick means the delay goes down as the click lands later in the tick: a "wait for the next tick" sawtooth.

| Delay | Slope (ms per tick) | 12-bin medians across the tick |
|---|---|---|
| your click → first `c000` on your PC | **−23** | 95 → 57 ms |
| Salty's click → first `c000` on your PC | **−23** | 95 → 58 ms |
| Salty's click → first `c000` on Salty's PC | **−28** | 81–98 → 62 ms |
| your click → your gun sound | −5 (flat) | 146–173 ms, no trend |
| Salty's click → his gun sound on your PC | −11 (noise) | 298–356 ms, no clear trend |

- The `c000` relay falls about 35–40 ms across one tick, which is a **sawtooth**. The server takes the shot at its next 24.27 Hz tick and relays it in that tick.
- This is the first direct sign of the 24 Hz server tick on a naval shot. The fitted slope is smaller than 41 because the medians at the bin edges are smeared.
- **Your own sound has no sawtooth.** That fits section 1: your client fires locally, without waiting for the server.
- **Salty's shot on your PC has no sawtooth either.** So the client doesn't play the remote shot "as soon as the message arrives". It plays it on its own schedule, which hides the tick wait.

**Relay → sound hold, per Salty shot (on your PC):**
- Salty's click → first `c000` on your PC: 46 / 56 / **75** / 85 / 97 ms (10/25/50/75/90 %).
- First `c000` → his gun sound on your PC: 220 / 254 / **269** / 282 / 301 ms (IQR 28.5 ms).
- Click → sound: 303 / 323 / **345** / 356 / 370 ms.
- Per shot, the relay time and the sound time are only weakly correlated (r = 0.27). A shot that reaches your PC early is **not** played earlier. The client holds remote fire about 270 ms and lines it up to a schedule tied to the shot time, not to when the message arrived. That is how an event playback buffer behaves. This is a hold on **events** (gunfire). It says nothing about where other vehicles are drawn: Gaijin states that movement is **extrapolated** (Anton 2017, research/raw/anton_reddit_2017.md), and we did not measure positions.
- For comparison, on your own shots the sound comes before the server echo: `c000` → sound is about −84 ms.
- Caveat: this still assumes the first `c000` after a click carries the shot. The sawtooth and the both-PCs timing support that, but the payload is encrypted.

**Figure for the video:** `timeline_one_shot.png` (1920×1080) shows, from the click:
- your own shot, heard at 156 ms;
- Salty's shot on your PC: 75 ms of network and tick, then ~270 ms held in your client, heard at 345 ms;
- a hit: 70 ms to the server, ~450 ms of shell flight, the hit report, then 160 ms in the client, impact heard at ~705 ms.

## What to fix before the next run

1. **Salty's audio device.**
   - Salty's game plays through his headset or speakers, but Windows' default output (which both his recorder and ShadowPlay recorded) is his monitor.
   - The fix is to start with `-AudioDevice "<his headset name>"`, or set Windows' default output to the device the game uses.
   - In ShadowPlay, select the same device.
   - Check that the `[OK ] audio` line is followed by sound in the first wav: the start window doesn't check this yet.
2. **A sync flash on both videos** (`tools/sync_flash.html` at the start and end), so both videos map to the clock without needing sound.
3. **Note the boats and guns**, the range and whether shells hit. With hits, the shooter's hit marker against the target's damage is the R1 test.
