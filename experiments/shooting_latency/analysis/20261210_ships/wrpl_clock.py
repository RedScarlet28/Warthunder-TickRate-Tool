"""Pin the replay clock to Salty's clock: replay message times (ms) vs the arrival times of the server packets in his capture.
Coarse: cross-correlate 1 ms trains near the header estimate. Output wrpl_clock.json (wall = battle_s + b, drift)."""
import json, numpy as np
P = np.load('wrpl_packets.npz'); B = np.load('pk_salty.npy'); D = B[B[:, 1] == 1, 0]
t = np.unique(P['t'][P['typ'] == 4]) / 1000          # distinct ms stamps of game messages
b0 = 1796934322.0
def fit(seg_lo, seg_hi):
    dw = D[(D > seg_lo) & (D < seg_hi)]
    tr = t[(t + b0 > seg_lo - 3) & (t + b0 < seg_hi + 3)]
    best = []
    for b in np.arange(b0 - 2, b0 + 2, 0.0005):
        k = np.searchsorted(dw, tr + b).clip(1, len(dw) - 1)
        d = np.minimum(np.abs(dw[k] - tr - b), np.abs(dw[k - 1] - tr - b))
        best.append(((d < 0.002).mean(), b))
    best.sort(reverse=True); return best[0]
lo, hi = D[0], D[-1]; segs = np.linspace(lo, hi, 5)
pts = []
for a, c in zip(segs[:-1], segs[1:]):
    frac, b = fit(a, c); pts.append(((a + c) / 2, b, frac)); print(f'segment {a - lo:5.0f}-{c - lo:5.0f} s: b = {b:.4f}, share of replay stamps within 2 ms of a packet = {frac:.2f}')
pts = np.array(pts); sl, ic = np.polyfit(pts[:, 0] - pts[0, 0], pts[:, 1], 1)
print('b drift over the capture (ms):', round((pts[-1, 1] - pts[0, 1]) * 1000, 1), ' slope ppm', round(sl * 1e6, 1))
json.dump(dict(points=pts.tolist(), b_mid=float(np.median(pts[:, 1])), slope=float(sl), t_ref=float(pts[0, 0]), b_ref=float(ic)), open('wrpl_clock.json', 'w'), indent=1)
