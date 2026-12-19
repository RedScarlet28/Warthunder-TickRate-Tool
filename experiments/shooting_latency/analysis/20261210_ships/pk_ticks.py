"""Pair downstream packets of both PCs into server ticks; per tick: bytes on each PC (sum of packets in the tick).
Click-triggered extra bytes per tick on each PC, and the lag (in ticks) at which the two PCs' extra bytes correlate."""
import json, numpy as np
from common import off
Z = np.load('env.npz'); me, sa = Z['me_dn'], Z['sa_dn']
A = np.load('pk_you.npy'); A[:, 0] += off(A[:, 0]); B = np.load('pk_salty.npy')
Y = A[A[:, 1] == 1]; S = B[B[:, 1] == 1]
F = 24.27; T = 1 / F
# tick index from a common grid (fit phase on your packets)
ph = np.angle(np.exp(2j * np.pi * F * Y[:, 0]).mean()) / (2 * np.pi)
def tick(t): return np.round(t * F - ph).astype(np.int64)
lo = max(Y[0, 0], S[0, 0]); hi = min(Y[-1, 0], S[-1, 0])
k0 = tick(np.array([lo]))[0]; n = tick(np.array([hi]))[0] - k0
by = np.bincount(tick(Y[(Y[:, 0] > lo) & (Y[:, 0] < hi), 0]) - k0, Y[(Y[:, 0] > lo) & (Y[:, 0] < hi), 2], n + 1)
bs = np.bincount(tick(S[(S[:, 0] > lo) & (S[:, 0] < hi), 0]) - k0, S[(S[:, 0] > lo) & (S[:, 0] < hi), 2], n + 1)
def detr(x):  # excess over a running median (1 s)
    from scipy.ndimage import median_filter
    return x - median_filter(x, 25)
ey, es = detr(by), detr(bs)
print('ticks', n, ' corr of excess bytes same tick:', np.corrcoef(ey, es)[0, 1].round(3), ' lag +1:', np.corrcoef(ey[:-1], es[1:])[0, 1].round(3), ' lag -1:', np.corrcoef(ey[1:], es[:-1])[0, 1].round(3))
res = {}
for who, clicks, other in [('you shoot', me, sa), ('salty shoots', sa, me)]:
    cl = np.array([c for c in clicks if np.min(np.abs(other - c)) > 3 and lo < c < hi - 2])
    lags = np.arange(-4, 40)
    my = np.array([[ey[tick(np.array([c]))[0] - k0 + L] for L in lags] for c in cl]).mean(0)
    ms = np.array([[es[tick(np.array([c]))[0] - k0 + L] for L in lags] for c in cl]).mean(0)
    print(f'\n== {who} (n={len(cl)}): mean extra bytes per tick after the click (tick = {T*1000:.1f} ms)')
    print('  tick :', ' '.join(f'{L:4d}' for L in lags))
    print('  yours:', ' '.join(f'{v:4.0f}' for v in my))
    print('  Salty:', ' '.join(f'{v:4.0f}' for v in ms))
    # within the event window, which lag between PCs maximises correlation of per-shot excess?
    W = (lags >= 9) & (lags <= 18)
    Ey = np.array([[ey[tick(np.array([c]))[0] - k0 + L] for L in lags[W]] for c in cl]).ravel()
    best = {}
    for d in (-2, -1, 0, 1, 2):
        Es = np.array([[es[tick(np.array([c]))[0] - k0 + L + d] for L in lags[W]] for c in cl]).ravel()
        best[d] = round(float(np.corrcoef(Ey, Es)[0, 1]), 3)
    print('  per-shot correlation your tick t vs Salty tick t+d (event window):', best)
    res[who] = dict(n=len(cl), lags=lags.tolist(), yours=np.round(my, 1).tolist(), salty=np.round(ms, 1).tolist(), corr_by_lag=best)
json.dump(res, open('pk_ticks.json', 'w'), indent=1)
