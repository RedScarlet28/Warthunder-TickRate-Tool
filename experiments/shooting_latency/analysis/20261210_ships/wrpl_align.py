"""Align replay battle time to wall time: cross-correlate each message kind's rate (20 ms bins) with the click trains.
wall = battle_t + b. Prints the kinds with the sharpest peaks (z-score) and their b. Output wrpl_align.json"""
import collections, numpy as np, json
P = np.load('wrpl_packets.npz'); s = open('wrpl_stream.bin', 'rb').read()
t = P['t'] / 1000; typ = P['typ']; off = P['off']; ln = P['ln']
sig = np.array([f'{ty}:' + s[o:o + 4].hex() if l >= 4 else f'{ty}:short' for ty, o, l in zip(typ, off, ln)])
Z = np.load('env.npz'); me, sa = Z['me_dn'], Z['sa_dn']
dt = 0.02
T0 = 600.0; N = int((3402 - T0) / dt)
W0 = min(me.min(), sa.min()) - 5; M = int((max(me.max(), sa.max()) + 5 - W0) / dt)
def train(x, base, n):
    v = np.zeros(n); i = ((x - base) / dt).astype(int); i = i[(i >= 0) & (i < n)]; np.add.at(v, i, 1); return v
res = []
for who, clicks in [('your clicks', me), ("Salty's clicks", sa)]:
    y = train(clicks, W0, M)
    for kind, n in collections.Counter(sig.tolist()).items():
        if n < 40: continue
        x = train(t[sig == kind], T0, N)
        # correlate: for battle bin j, wall bin = j*dt + T0 + b - W0 ; lag L = bins of (T0 + b - W0)
        c = np.correlate(x, y, 'valid') if N >= M else None
        if c is None: continue
        z = (c - c.mean()) / (c.std() + 1e-9); j = int(np.argmax(z))
        b = W0 - T0 - j * dt     # wall = battle + b
        res.append((round(float(z[j]), 1), who, kind, n, float(b)))
res.sort(reverse=True)
for r in res[:15]: print(r)
json.dump(res[:30], open('wrpl_align.json', 'w'), indent=1)
