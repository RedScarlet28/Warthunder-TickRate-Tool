"""Per message kind (ff0f/ff8f...): delay from each player's click to the nearest following message, with b0 from the header."""
import numpy as np
P = np.load('wrpl_packets.npz'); s = open('wrpl_stream.bin', 'rb').read()
t = P['t'] / 1000; typ = P['typ']; off = P['off']; ln = P['ln']
sig = np.array([f'{ty}:' + s[o:o + 4].hex() if l >= 4 else f'{ty}:short' for ty, o, l in zip(typ, off, ln)])
Z = np.load('env.npz'); me, sa = Z['me_dn'], Z['sa_dn']
b0 = 1796934322.0
for kind in ['4:ff0f8198', '4:ff0f81d8', '4:ff8f8198', '4:ff8f81d8']:
    tm = np.sort(t[sig == kind]) + b0
    inwin = tm[(tm > me.min() - 5) & (tm < max(me.max(), sa.max()) + 5)]
    print(f'\n{kind}: total {np.sum(sig == kind)}, in the recorded window {len(inwin)}; payload lengths {np.unique(ln[sig == kind])[:8]}')
    for who, cl in [('your clicks', me), ("Salty's", sa)]:
        d = np.array([(tm[tm > c - 0.5][0] - c) * 1000 for c in cl if (tm > c - 0.5).any()])
        d = d[d < 1500]
        print(f'  after {who:12s}: n {len(d):3d} of {len(cl)}  pct 10/25/50/75/90 {np.round(np.percentile(d, [10, 25, 50, 75, 90])) if len(d) > 4 else d}')
