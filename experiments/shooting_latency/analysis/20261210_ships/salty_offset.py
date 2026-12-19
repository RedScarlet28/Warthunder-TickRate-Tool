"""Coarse+fine offset of Salty's video: wall = video_t + b. Uses his clicks -> his own gun rise."""
import numpy as np, json
Z = np.load('env.npz'); tv, ds, sa = Z['tv'], Z['ds'], Z['sa_dn']
def rises(t, d, jump=15, refr=0.3):
    base = np.convolve(d, np.ones(20) / 20, 'full')[:len(d)]  # mean of previous 100 ms
    base = np.r_[np.full(20, d[:20].mean()), base[19:-1]]
    idx = np.where(d - base > jump)[0]; out = []
    for i in idx:
        if not out or t[i] - out[-1] > refr: out.append(t[i])
    return np.array(out)
r = rises(tv, ds)
print('rises in Salty video:', len(r))
def score(b, lo=0.05, hi=0.35):
    rr = r + b; k = np.searchsorted(rr, sa + lo); k = k[k < len(rr)]
    d = rr[k] - sa[:len(k)]
    return ((d > lo) & (d < hi)).sum()
bs = np.arange(1796935630, 1796935665, 0.01); sc = np.array([score(b) for b in bs])
b0 = bs[sc.argmax()]; print('best b', b0, 'matched', sc.max(), 'of clicks in video span', ((sa > b0) & (sa < b0 + tv[-1])).sum())
# delays click -> first rise with that b
rr = r + b0; d = []
for c in sa[(sa > b0) & (sa < b0 + tv[-1])]:
    k = rr[(rr > c + 0.03) & (rr < c + 0.5)]
    d.append((k[0] - c) * 1000 if len(k) else np.nan)
d = np.array(d); print('click->rise ms (with b0):', np.round(np.nanpercentile(d, [10, 25, 50, 75, 90])), 'n', np.isfinite(d).sum())
json.dump(dict(b_coarse=float(b0), raw_delays_ms=[None if np.isnan(x) else round(float(x), 1) for x in d]), open('salty_offset.json', 'w'), indent=1)
