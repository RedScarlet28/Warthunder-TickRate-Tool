"""Do both PCs get their server updates on the same server beat? Downstream packets of both PCs on Salty's clock,
folded at the best common frequency in 20 s windows; phase difference (ms) between the PCs per window."""
import json, numpy as np
from common import off
A = np.load('pk_you.npy'); B = np.load('pk_salty.npy')
ty = A[A[:, 1] == 1, 0]; ty = ty + off(ty); ts = B[B[:, 1] == 1, 0]
lo, hi = max(ty[0], ts[0]), min(ty[-1], ts[-1])
def ph(t, f): return np.angle(np.exp(2j * np.pi * f * t).mean())
def R(t, f): return abs(np.exp(2j * np.pi * f * t).mean())
rows = []
for s in np.arange(lo, hi - 20, 20):
    a = ty[(ty >= s) & (ty < s + 20)]; b = ts[(ts >= s) & (ts < s + 20)]
    fs = np.arange(24.15, 24.40, 0.0005); z = [R(np.r_[a, b], f) for f in fs]; f = fs[int(np.argmax(z))]
    d = ((ph(b, f) - ph(a, f) + np.pi) % (2 * np.pi) - np.pi) / (2 * np.pi * f) * 1000   # >0: Salty's packets later
    rows.append((round(s - lo), round(f, 3), round(R(a, f), 2), round(R(b, f), 2), round(d, 1)))
for r in rows: print(r)
d = np.array([r[4] for r in rows]); print('Salty minus you, median', np.median(d), 'IQR', np.subtract(*np.percentile(d, [75, 25])))
# per-packet pairing: for each of your packets, nearest of Salty's within 20 ms
k = np.searchsorted(ts, ty); k = np.clip(k, 1, len(ts) - 1)
near = np.where(np.abs(ts[k] - ty) < np.abs(ts[k - 1] - ty), ts[k], ts[k - 1]) - ty
near = near[np.abs(near) < 0.02] * 1000
print('nearest-packet differences (ms): n', len(near), 'pct 10/25/50/75/90', np.round(np.percentile(near, [10, 25, 50, 75, 90]), 1))
json.dump(dict(windows=rows, salty_minus_you_median_ms=float(np.median(d)), nearest_pct=list(np.round(np.percentile(near, [10, 25, 50, 75, 90]), 2))), open('phase.json', 'w'), indent=1)
