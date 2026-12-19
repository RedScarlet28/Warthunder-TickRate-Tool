"""Shots and damage bursts in Salty's client replay.
Boat ids (from the two exported hits): 81d8 = your boat, 8198 = Salty's boat.
shot msg  = ff0f<boat> with byte 5 = 0x1b (the first of the two short messages before an impact)
damage    = ff0f<boat> or ff8f<boat> messages longer than 150 bytes (bursts within 20 ms counted once)"""
import json, numpy as np
P = np.load('wrpl_packets.npz'); s = open('wrpl_stream.bin', 'rb').read()
t = P['t'] / 1000; off = P['off']; ln = P['ln']; typ = P['typ']
head = np.array([s[o:o + 6] if l >= 6 else b'' for o, l in zip(off, ln)], dtype=object)
BOAT = {'yours': b'\x81\xd8', "Salty's": b'\x81\x98'}
def is_(h, pre, boat): return len(h) >= 6 and h[:2] in pre and h[2:4] == boat
ev = {}
for name, b in BOAT.items():
    shot = np.array([x for x, h, l, ty in zip(t, head, ln, typ) if ty == 4 and l <= 13 and is_(h, (b'\xff\x0f',), b) and h[5] == 0x1b])
    dmg = np.array([x for x, h, l, ty in zip(t, head, ln, typ) if ty == 4 and l > 150 and is_(h, (b'\xff\x0f', b'\xff\x8f'), b)])
    dmg = dmg[np.r_[True, np.diff(dmg) > 0.02]] if len(dmg) else dmg
    ev[name] = dict(shot=shot, dmg=dmg)
    print(f'{name} boat: shot messages {len(shot)}, damage bursts {len(dmg)}')
# pair: shot on boat A, then damage on boat B 0.3-0.7 s later
Z = np.load('env.npz')
out = {}
for shooter, target in [("Salty's", 'yours'), ('yours', "Salty's")]:
    sh, dm = ev[shooter]['shot'], ev[target]['dmg']
    fl = np.array([(dm[(dm > x + 0.25) & (dm < x + 0.8)][0] - x) for x in sh if ((dm > x + 0.25) & (dm < x + 0.8)).any()])
    out[f'{shooter} boat shoots'] = dict(shots=len(sh), shots_followed_by_damage=len(fl), hit_rate=round(len(fl) / max(len(sh), 1), 2),
                                        shot_to_damage_ms_pct_10_50_90=np.round(np.percentile(fl, [10, 50, 90]) * 1000).tolist() if len(fl) else None)
    print(f'{shooter} boat shoots:', out[f'{shooter} boat shoots'])
np.savez('wrpl_events.npz', **{f'{k}_{kk}': v for k, d in ev.items() for kk, v in d.items()})
json.dump(out, open('wrpl_events.json', 'w'), indent=1)
