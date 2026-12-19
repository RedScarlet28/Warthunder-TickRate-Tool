import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
Z = np.load('env.npz'); t0 = Z['ts'][0]
wins = [tuple(map(float, w.split(':'))) for w in sys.argv[2:]]
fig, ax = plt.subplots(len(wins), 1, figsize=(22, 3.6 * len(wins)))
ax = np.atleast_1d(ax)
for A, (a, b) in zip(ax, wins):
    for t, d, c in [(Z['tm'], Z['dm'], 'C0'), (Z['ts'], Z['ds'], 'C3')]:
        m = (t - t0 > a) & (t - t0 < b); A.plot(t[m] - t0, d[m], c, lw=.6)
    for p in Z['me_dn'] - t0:
        if a < p < b: A.axvline(p, color='C0', ls='--')
    for p in Z['sa_dn'] - t0:
        if a < p < b: A.axvline(p, color='C3', ls=':')
    A.set_xlim(a, b); A.set_ylim(-105, -10); A.grid(alpha=.3); A.minorticks_on(); A.grid(which='minor', alpha=.1)
plt.tight_layout(); plt.savefig(sys.argv[1], dpi=70)
