"""Salty's click -> sounds on your PC (all on Salty's clock). Histogram of every onset 0-3 s after each of his clicks,
with a control (clicks shifted by random 3-8 s)."""
import csv, json, numpy as np
from common import *
Z = np.load('env.npz'); sa, me = Z['sa_dn'], Z['me_dn']
r = list(csv.DictReader(open(os.path.join(ME, 'onsets_all.csv'))))
t = np.array([float(x['t_wall_s']) for x in r]); t = t + off(t); s = np.array([float(x['strength']) for x in r])
# only Salty clicks with none of yours within 3 s before/after (your own gun dominates otherwise)
clean = np.array([c for c in sa if np.min(np.abs(me - c)) > 3 and t[0] < c < t[-1] - 3])
print('Salty clicks:', len(sa), ' clean (none of yours within 3 s):', len(clean))
def hist(cl):
    d = np.concatenate([(t[(t > c) & (t < c + 3)] - c) * 1000 for c in cl]); return np.histogram(d, bins=np.arange(0, 3001, 50))[0]
h = hist(clean); rng = np.random.default_rng(1)
hc = np.mean([hist(clean + rng.choice([-1, 1], len(clean)) * rng.uniform(3, 8, len(clean))) for _ in range(20)], 0)
for i in range(0, 60):
    print(f'{i*50:5d}-{i*50+50:<5d} {h[i]:4d} ctrl {hc[i]:5.1f} ' + '#' * int(h[i] // 2))
# first onset after click in 150-900 ms
first = []
for c in clean:
    k = t[(t > c + 0.15) & (t < c + 0.9)]
    if len(k): first.append((k[0] - c) * 1000)
first = np.array(first); print('first onset 150-900 ms: n', len(first), 'pct 10/25/50/75/90', np.round(np.percentile(first, [10, 25, 50, 75, 90])))
