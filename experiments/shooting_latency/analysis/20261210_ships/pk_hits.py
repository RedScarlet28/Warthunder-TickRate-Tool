"""Per shot: the biggest downstream packet 0.35-0.8 s after the click on each PC (the impact/hit message),
its size, and the arrival difference between the PCs. Output pk_hits.json"""
import json, numpy as np
from common import off
Z = np.load('env.npz'); me, sa = Z['me_dn'], Z['sa_dn']
A = np.load('pk_you.npy'); A[:, 0] = A[:, 0] + off(A[:, 0]); B = np.load('pk_salty.npy')
D = {'you': A[A[:, 1] == 1], 'salty': B[B[:, 1] == 1]}
med = {k: np.median(v[:, 2]) for k, v in D.items()}
print('median downstream size', med)
def big(P, c, lo=0.35, hi=0.8):
    m = (P[:, 0] > c + lo) & (P[:, 0] < c + hi)
    if not m.any(): return None
    i = np.argmax(P[m, 2]); return P[m][i, 0], P[m][i, 2]
rows = []
for who, clicks, other in [('you', me, sa), ('salty', sa, me)]:
    for c in clicks:
        if np.min(np.abs(other - c)) <= 3: continue
        a, b = big(D['you'], c), big(D['salty'], c)
        if not a or not b: continue
        rows.append(dict(shooter=who, click=c, you_t=(a[0] - c) * 1000, you_len=a[1], salty_t=(b[0] - c) * 1000, salty_len=b[1]))
for who in ('you', 'salty'):
    R = [r for r in rows if r['shooter'] == who]
    yl = np.array([r['you_len'] for r in R]); sl = np.array([r['salty_len'] for r in R])
    yt = np.array([r['you_t'] for r in R]); st = np.array([r['salty_t'] for r in R])
    print(f'\nshooter={who}: n={len(R)}')
    print('  size of biggest packet, your PC  pct 10/50/90:', np.percentile(yl, [10, 50, 90]), ' Salty PC:', np.percentile(sl, [10, 50, 90]))
    big_both = (yl > med['you'] + 60) & (sl > med['salty'] + 60)
    print('  shots with a big (>+60 B) packet on BOTH PCs:', big_both.sum())
    d = st[big_both] - yt[big_both]
    print('  arrival after click (ms), your PC  pct 10/25/50/75/90:', np.round(np.percentile(yt[big_both], [10, 25, 50, 75, 90])))
    print('                            Salty PC pct 10/25/50/75/90:', np.round(np.percentile(st[big_both], [10, 25, 50, 75, 90])))
    print('  Salty minus you (same shot) pct 10/25/50/75/90:', np.round(np.percentile(d, [10, 25, 50, 75, 90]), 1))
    print('  size difference salty-you median:', np.median(sl[big_both] - yl[big_both]))
json.dump(rows, open('pk_hits.json', 'w'), indent=0)
