"""Later sound groups on your PC: after Salty's clicks (600-950 ms) and after your clicks (380-900 ms). Output impacts.json"""
import csv, json, numpy as np
from common import *
Z = np.load('env.npz'); sa, me = Z['sa_dn'], Z['me_dn']
r = list(csv.DictReader(open(os.path.join(ME, 'onsets_all.csv'))))
t = np.array([float(x['t_wall_s']) for x in r]); t = t + off(t); s = np.array([float(x['strength']) for x in r])
def first(clicks, lo, hi, others, guard=3):
    out = []
    for c in clicks:
        if np.min(np.abs(others - c)) <= guard: continue
        k = t[(t > c + lo) & (t < c + hi)]
        out.append((k[0] - c) * 1000 if len(k) else np.nan)
    return np.array(out)
res = {}
a = first(sa, 0.6, 0.95, me); res['salty_click_to_second_group_ms'] = dict(n=int(np.isfinite(a).sum()), of=len(a), pct_10_25_50_75_90=list(np.round(np.nanpercentile(a, [10, 25, 50, 75, 90]), 1)))
b = first(me, 0.38, 0.9, sa); res['your_click_to_later_sounds_ms'] = dict(n=int(np.isfinite(b).sum()), of=len(b), pct_10_25_50_75_90=list(np.round(np.nanpercentile(b, [10, 25, 50, 75, 90]), 1)))
print(json.dumps(res, indent=1)); json.dump(res, open('impacts.json', 'w'), indent=1)
