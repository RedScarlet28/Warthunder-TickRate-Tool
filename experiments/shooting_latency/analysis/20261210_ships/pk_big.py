"""Big downstream packets (>= 200 B) after clicks, per PC, vs a shifted-click control; same-tick coincidence between PCs."""
import json, numpy as np
from common import off
Z = np.load('env.npz'); me, sa = Z['me_dn'], Z['sa_dn']
A = np.load('pk_you.npy'); A[:, 0] += off(A[:, 0]); B = np.load('pk_salty.npy')
Y = A[A[:, 1] == 1]; S = B[B[:, 1] == 1]
TH = 200
ty, ts = Y[Y[:, 2] >= TH, 0], S[S[:, 2] >= TH, 0]
print('big packets: you', len(ty), 'salty', len(ts), ' rate/s', len(ty) / (Y[-1, 0] - Y[0, 0]))
bins = np.arange(-0.2, 1.4, 0.05); rng = np.random.default_rng(0)
def h(ev, cl): return np.histogram(np.concatenate([ev[(ev > c - 0.2) & (ev < c + 1.4)] - c for c in cl]), bins)[0] / len(cl)
out = {}
for who, clicks, other in [('you shoot', me, sa), ('salty shoots', sa, me)]:
    cl = np.array([c for c in clicks if np.min(np.abs(other - c)) > 3])
    print(f'\n== {who} (n={len(cl)}): big packets per click per 50 ms bin (minus control)')
    for name, ev in [('your PC ', ty), ('Salty PC', ts)]:
        x = h(ev, cl); c = np.mean([h(ev, cl + rng.uniform(5, 9, len(cl)) * rng.choice([-1, 1], len(cl))) for _ in range(20)], 0)
        print(f'  {name}: ' + ' '.join(f'{v-cc:+.2f}' for v, cc in zip(x, c)))
    print('  bins start (ms):', ' '.join(f'{int(b*1000):5d}' for b in bins[:-1]))
# same tick? for each of your big packets, nearest Salty downstream packet of ANY size and its size
k = np.searchsorted(S[:, 0], ty).clip(1, len(S) - 1)
j = np.where(np.abs(S[k, 0] - ty) < np.abs(S[k - 1, 0] - ty), k, k - 1)
dt = (S[j, 0] - ty) * 1000; sz = S[j, 2]
print('\nfor your big packets: Salty packet in the same tick (|dt|<15 ms):', (np.abs(dt) < 15).mean().round(2), ' of which also big:', ((np.abs(dt) < 15) & (sz >= TH)).mean().round(2))
