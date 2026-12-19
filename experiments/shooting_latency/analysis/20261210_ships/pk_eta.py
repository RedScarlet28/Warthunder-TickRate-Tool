"""Click-triggered packet sizes: for each shooter's clicks, the mean extra bytes per packet in 25 ms bins after the click,
for each PC and direction (all on Salty's clock). Control: shifted clicks."""
import numpy as np
from common import off
Z = np.load('env.npz'); me, sa = Z['me_dn'], Z['sa_dn']
A = np.load('pk_you.npy'); A[:, 0] = A[:, 0] + off(A[:, 0]); B = np.load('pk_salty.npy')
streams = {'you_down': A[A[:, 1] == 1], 'you_up': A[A[:, 1] == 0], 'salty_down': B[B[:, 1] == 1], 'salty_up': B[B[:, 1] == 0]}
bins = np.arange(-0.2, 1.6, 0.025)
def eta(P, clicks):
    t, L = P[:, 0], P[:, 2] - np.median(P[:, 2]); tot = np.zeros(len(bins) - 1); cnt = np.zeros(len(bins) - 1)
    for c in clicks:
        m = (t > c + bins[0]) & (t < c + bins[-1]); i = np.digitize(t[m] - c, bins) - 1
        np.add.at(tot, i, L[m]); np.add.at(cnt, i, 1)
    return tot / len(clicks), cnt / len(clicks)
rng = np.random.default_rng(0)
for who, clicks, other in [('YOUR clicks', me, sa), ("SALTY's clicks", sa, me)]:
    cl = np.array([c for c in clicks if np.min(np.abs(other - c)) > 3])
    print(f'\n===== {who} (n={len(cl)}): extra bytes per click in each 25 ms bin (x = 25 ms from click) =====')
    for name, P in streams.items():
        e, n = eta(P, cl); ctrl = np.mean([eta(P, cl + rng.uniform(5, 9, len(cl)) * rng.choice([-1, 1], len(cl)))[0] for _ in range(10)], 0)
        ex = e - ctrl
        top = np.argsort(ex)[::-1][:6]
        print(f'{name:11s} top bins (ms, extra B): ' + ', '.join(f'{int(bins[i]*1000)}:{ex[i]:.0f}' for i in sorted(top)))
        print('            ' + ''.join('#' if v > 15 else ('+' if v > 5 else '.') for v in ex))
