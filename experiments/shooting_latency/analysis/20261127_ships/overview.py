import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
Z = np.load('env.npz'); t0 = Z['ts'][0]
fig, ax = plt.subplots(4, 1, figsize=(22, 14))
for k, (a, b) in enumerate([(0, 85), (85, 170), (170, 255), (255, 340)]):
    A = ax[k]
    for t, d, c, lab in [(Z['tm'], Z['dm'], 'C0', 'your PC'), (Z['ts'], Z['ds'], 'C3', "Salty's PC")]:
        m = (t - t0 > a) & (t - t0 < b)
        A.plot(t[m] - t0, d[m] + (0 if c == 'C3' else 0), c, lw=.5, alpha=.8, label=lab)
    for p in Z['me_dn'] - t0:
        if a < p < b: A.axvline(p, color='C0', ls='--', lw=1)
    for p in Z['sa_dn'] - t0:
        if a < p < b: A.axvline(p, color='C3', ls=':', lw=1.3)
    A.set_xlim(a, b); A.set_ylim(-110, -10); A.grid(alpha=.3)
ax[0].legend(); ax[-1].set_xlabel("s from start of Salty's recording (dashed = your clicks, dotted = Salty's)")
plt.tight_layout(); plt.savefig('overview.png', dpi=70)
