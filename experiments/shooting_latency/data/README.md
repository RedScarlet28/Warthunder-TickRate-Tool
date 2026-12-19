# Shooting-latency data index

Every folder holds one session. `DESKTOP-42SCBR7` is your PC (observer/shooter); `SALTY` is Salty's PC (192.168.1.225, the reference clock).

**In git:**
- `inputs_*.jsonl`: mouse fire-button press/release times only. There are no keyboard keys unless `-Keys` was given.
- `clock_*.jsonl`: LAN clock pairing.
- `*.onsets*.csv` / `onsets_*.csv`: detected sound onsets.
- `*.pcapng`: game packet captures.
- `*.meta.json`.

**Not in git** (too large):
- `audio_*.wav`: 100–250 MB each.
- `audio_*.timing.jsonl`: ≈ 20 MB each.

Both are meant to go to a GitHub Release. As of 27 Nov 2026 no Release exists yet, so the audio can't be re-analysed from the repo alone.

| Folder | Date | What | Vehicles / mode | Settings known | Missing |
|---|---|---|---|---|---|
| `20261113/` | 13 Nov, runs 1–2 (09:05–09:55) | Salty shoots, then you shoot; your PC records | tank MG, ground custom battle | 120 FPS, 50–100 m, sound travel off | Salty's audio (wrong device) and **Salty's press logs** (not on this PC; runs 1–2 rest on `analysis/*/presses.csv`) |
| `20261113_run3/` | 13 Nov, run 3 (10:14–10:31) | both directions, both PCs record | tank MG, ground custom battle | 60 FPS, ping 60–70 ms (remembered), sound travel off | packet capture on Salty's PC |
| `20261116_air/` | 16 Nov (14:53–15:04) | Salty shoots, both PCs record | planes, air custom battle | | sound-travel setting, ping, client version; packet capture on Salty's PC. **Canonical copy.** |
| `20261116/` | 16 Nov | identical copy of `20261116_air/DESKTOP-42SCBR7` | | | (duplicate; keep `20261116_air/`) |
| `20261118/` | 18 Nov (18:04–18:20) | you in a plane vs Salty in an Ostwind, both PCs record | plane + SPAA, ground RB custom battle | | Salty's fire key (not logged), packet capture on Salty's PC, ping, sound-travel setting, client version |
| `20261127/` | 27 Nov (10:22–10:27) | ships 7.09 km apart, both fire next to each other (near misses, no hits), both PCs record (Exp. M, first run) | 128 mm naval guns, naval custom battle | | ping, client version, sound-travel setting; packet capture on Salty's PC; video |
| `20261210/` | 10 Dec (21:43–21:52) | boats ~0.4 km apart shooting each other, both PCs record, **packet capture on both PCs**, video on both | small boats, naval custom battle | 120 FPS, ping 36/33 ms, PL 0 %, sound travel off (inferred) | **Salty's game audio** (recorder and ShadowPlay both on his monitor's HDMI output); boats/guns and hits not written down |

**Other data:**
- `data/session_20261113_02/` (repo root) holds the 16 Nov passive captures and telemetry, despite the folder name. It includes a 149 s packet capture with the "A8 custom 2 players" marker, which has not been analysed yet.
- `pcA_partial` analysed a non-game (Teredo) flow; ignore it.

**Recording quality per run** (clock drift, offset range, RTT, audio gaps): `analysis/20261127_audit/quality.json`.

**Before the next session**, fill in `templates/session_log.md`:
- client version
- server region and ping (screenshot the overlay)
- FPS cap
- sound-travel setting
- distance
- fire keys
- whether `[OK] tshark` appeared on **both** PCs
