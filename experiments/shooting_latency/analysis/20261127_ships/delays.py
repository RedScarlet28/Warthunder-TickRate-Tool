import numpy as np
exec(open('shots.py').read().split("for name")[0])
me = [a for a, *_ in rises(Z['tm'], Z['dm'])]; sa = [a for a, *_ in rises(Z['ts'], Z['ds'])]
def onset_after(t, d, s, lo=0.0, hi=0.4, jump=12):
    m = (t > s - 0.3) & (t < s); base = np.median(d[m])
    k = np.where((t > s + lo) & (t < s + hi) & (d > base + jump))[0]
    if not len(k): return None
    j = k[0]
    while d[j-1] > base + 4 and t[j-1] > s + lo: j -= 1
    return t[j]
for nm, own, clicks, (tr, dr) in [('me', me, Z['me_dn'], (Z['ts'], Z['ds'])), ('salty', sa, Z['sa_dn'], (Z['tm'], Z['dm']))]:
    print('==', nm)
    for s in own:
        c = clicks[(clicks < s) & (clicks > s - 1.5)]
        r = onset_after(tr, dr, s)
        print(f"{s-t0:8.2f}  click->salvo {('%.0f ms' % ((s - c[-1]) * 1000)) if len(c) else '   -   ':>8}   salvo->other PC {('%.0f ms' % ((r - s) * 1000)) if r else '-':>7}")
