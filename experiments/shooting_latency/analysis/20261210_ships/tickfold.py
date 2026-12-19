"""(A) Fold per-click delays by where the click fell inside the server tick. (B) Per Salty shot: relay (first c000 on your PC) -> sound on your PC.
Tick phase of a click = time since the last regular downstream 4000 packet on Salty's PC, divided by the local tick period
(the packet arrives one downlink after the server tick, so phase 0 is 'server tick + downlink', a constant shift).
All times on Salty's clock. Usage: python tickfold.py <scratchpad dir with hdr_you.tsv/hdr_salty.tsv>. Output tickfold.json"""
import sys, csv, json, numpy as np
from common import *
S = sys.argv[1]; SRV = '188.42.39.244'
Z = np.load('env.npz'); me, sa = Z['me_dn'], Z['sa_dn']
def load(p, shift):
    r = [l.rstrip('\n').split('\t') for l in open(p) if l.count('\t') == 3]
    t = np.array([float(x[0]) for x in r]); t = t + (off(t) if shift else 0)
    src = np.array([x[1] == SRV for x in r]); fl = np.array([x[3] for x in r]); return t, src, fl
ty, sy, fy = load(f'{S}/hdr_you.tsv', True); ts, ss, fs = load(f'{S}/hdr_salty.tsv', False)
grid = np.sort(ts[ss & (fs == '4000')])                  # regular state stream on Salty's PC
c0 = {'your PC': np.sort(ty[sy & (fy == 'c000')]), "Salty's PC": np.sort(ts[ss & (fs == 'c000')])}
T = 1 / 24.27
def phase(c):
    g = grid[(grid > c - 1) & (grid < c + 1)]
    if len(g) < 20: return np.nan
    k = np.round((g - g[0]) / T); ph0 = np.median((g - g[0]) - k * T) + g[0]   # robust local grid origin
    return ((c - ph0) / T) % 1.0
r = list(csv.DictReader(open(os.path.join(ME, 'onsets_all.csv'))))
on = np.array([float(x['t_wall_s']) for x in r]); on = on + off(on)
def first_after(arr, c, lo, hi):
    k = arr[(arr > c + lo) & (arr < c + hi)]; return (k[0] - c) * 1000 if len(k) else np.nan
rows = []
for who, cl, oth in [('you', me, sa), ('salty', sa, me)]:
    for c in cl:
        if np.min(np.abs(oth - c)) < 3: continue
        rows.append(dict(who=who, click=float(c), phase=phase(c),
                         c000_you=first_after(c0['your PC'], c, 0.02, 0.3), c000_salty=first_after(c0["Salty's PC"], c, 0.02, 0.3),
                         sound_you=first_after(on, c, 0.1, 0.3) if who == 'you' else first_after(on, c, 0.2, 0.6)))
def col(k, w): return np.array([x[k] for x in rows if x['who'] == w], float)
out = {}; nb = 6
print('(A) median delay (ms) by tick-phase bin (6 bins of 6.9 ms; phase 0 = just after a downstream packet arrived)')
for w in ('you', 'salty'):
    ph = col('phase', w)
    for k in ('c000_you', 'c000_salty', 'sound_you'):
        v = col(k, w); m = ~np.isnan(ph) & ~np.isnan(v); b = (ph[m] * nb).astype(int)
        med = [float(np.median(v[m][b == i])) if (b == i).sum() > 3 else None for i in range(nb)]
        sl = np.polyfit(ph[m], v[m], 1)[0]
        z = abs(np.exp(2j * np.pi * ph[m]).mean()) * np.sqrt(m.sum())  # click phases uniform? (sanity)
        out[f'{w} clicks: {k}'] = dict(n=int(m.sum()), bin_medians=[round(x, 1) if x else None for x in med], slope_ms_per_tick=round(float(sl), 1),
                                       spread_of_bin_medians=round(float(np.nanmax([x for x in med if x]) - np.nanmin([x for x in med if x])), 1))
        print(f'  {w:5s} clicks -> {k:10s} n={m.sum():3d}  ' + ' '.join(f'{x:6.1f}' if x else '   -  ' for x in med) + f'   slope {sl:+6.1f} ms per tick')
print('    (a pure "wait for the next tick" would give a slope of about -41 ms per tick: a sawtooth)')
# (B) relay -> sound hold
h = col('sound_you', 'salty') - col('c000_you', 'salty'); h = h[~np.isnan(h)]
o = col('sound_you', 'you') - col('c000_you', 'you'); o = o[~np.isnan(o)]
own = col('sound_you', 'you'); own = own[~np.isnan(own)]
pc = lambda a: np.round(np.percentile(a, [10, 25, 50, 75, 90]), 1).tolist()
out['hold'] = {"Salty's shot: first c000 on your PC -> sound on your PC": dict(n=len(h), pct_10_25_50_75_90=pc(h), iqr=round(float(np.subtract(*np.percentile(h, [75, 25]))), 1)),
               "Salty's shot: click -> first c000 on your PC": dict(pct_10_25_50_75_90=pc(col('c000_you', 'salty')[~np.isnan(col('c000_you', 'salty'))])),
               "Salty's shot: click -> sound on your PC": dict(pct_10_25_50_75_90=pc(col('sound_you', 'salty')[~np.isnan(col('sound_you', 'salty'))])),
               'your shot: click -> sound on your PC': dict(n=len(own), pct_10_25_50_75_90=pc(own)),
               'your shot: first c000 on your PC -> sound (sound usually comes first)': dict(n=len(o), pct_10_25_50_75_90=pc(o))}
print('\n(B)'); [print(' ', k, v) for k, v in out['hold'].items()]
c = np.corrcoef(col('c000_you', 'salty'), col('sound_you', 'salty')); m = ~np.isnan(col('c000_you', 'salty')) & ~np.isnan(col('sound_you', 'salty'))
rr = float(np.corrcoef(col('c000_you', 'salty')[m], col('sound_you', 'salty')[m])[0, 1]); out['hold']['corr relay time vs sound time (Salty shots)'] = round(rr, 2)
print('  correlation per shot, relay time vs sound time:', round(rr, 2))
json.dump(dict(summary=out, rows=rows), open('tickfold.json', 'w'), indent=1)
