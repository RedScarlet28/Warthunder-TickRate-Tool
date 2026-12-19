import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
Z = np.load('env.npz'); b = float(sys.argv[2]); t0 = Z['tm'][0]
segs = [tuple(map(float, s.split(':'))) for s in sys.argv[3:]]
fig, ax = plt.subplots(len(segs), 1, figsize=(22, 3.3 * len(segs))); ax = np.atleast_1d(ax)
for A, (a, e) in zip(ax, segs):
    m = (Z['tm'] - t0 > a) & (Z['tm'] - t0 < e); A.plot(Z['tm'][m] - t0, Z['dm'][m], 'C0', lw=.5)
    tv = Z['tv'] + b; m = (tv - t0 > a) & (tv - t0 < e); A.plot(tv[m] - t0, Z['ds'][m] - 40, 'C3', lw=.5)
    for p in Z['me_dn'] - t0:
        if a < p < e: A.axvline(p, color='C0', ls='--', lw=.8)
    for p in Z['sa_dn'] - t0:
        if a < p < e: A.axvline(p, color='C3', ls=':', lw=1)
    A.set_xlim(a, e); A.grid(alpha=.3)
ax[-1].set_xlabel('s from start of your recording; blue = your recorder, red = Salty video audio (shifted -40 dB)')
plt.tight_layout(); plt.savefig(sys.argv[1], dpi=60)
