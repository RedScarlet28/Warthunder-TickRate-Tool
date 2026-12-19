"""All click-to-message differences within +-3 s (battle time + b0), 10 ms bins: where is the sharp peak, how wide."""
import numpy as np, json
P = np.load('wrpl_packets.npz'); s = open('wrpl_stream.bin', 'rb').read()
t = P['t'] / 1000; typ = P['typ']; off = P['off']; ln = P['ln']
sig = np.array([f'{ty}:' + s[o:o + 4].hex() if l >= 4 else f'{ty}:short' for ty, o, l in zip(typ, off, ln)])
Z = np.load('env.npz'); me, sa = Z['me_dn'], Z['sa_dn']; b0 = 1796934322.0
out = {}
for kind in ['4:ff0f8198', '4:ff0f81d8', '4:ff8f8198', '4:ff8f81d8']:
    tm = np.sort(t[sig == kind]) + b0
    for who, cl in [('you', me), ('salty', sa)]:
        d = np.concatenate([tm[(tm > c - 3) & (tm < c + 3)] - c for c in cl])
        h, e = np.histogram(d, np.arange(-3, 3.001, 0.01)); i = int(np.argmax(h))
        pk = e[i] + 0.005; near = d[np.abs(d - pk) < 0.06]
        out[f'{kind} vs {who}'] = dict(peak_s=round(float(pk), 3), in_peak_bin=int(h[i]), within_60ms=len(near),
                                      iqr_ms=round(float(np.subtract(*np.percentile(near, [75, 25]))) * 1000, 1) if len(near) > 4 else None,
                                      background_per_bin=round(float(np.median(h)), 1))
        print(kind, who, out[f'{kind} vs {who}'])
json.dump(out, open('wrpl_peaks.json', 'w'), indent=1)
