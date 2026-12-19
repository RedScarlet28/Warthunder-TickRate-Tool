"""Sawtooth test on tickfold.json: for each delay, find the phase shift where a 'wait for next tick' sawtooth fits best
(c000 sets the shift), report slope (ms per tick) and 12-bin medians at that shift. A slope near -41 = waits for the tick; ~0 = not."""
import json, numpy as np
R = json.load(open('tickfold.json'))['rows']; T = 1000 / 24.27
def col(k, w): return np.array([x[k] for x in R if x['who'] == w], float)
out = {}
for w in ('you', 'salty'):
    ph = col('phase', w); ref = col('c000_you', w) + col('c000_salty', w)
    m = ~np.isnan(ph) & ~np.isnan(ref)
    best = max(((-np.polyfit((ph[m] - s) % 1, ref[m], 1)[0], s) for s in np.arange(0, 1, 0.01)))[1]
    for k in ('c000_you', 'c000_salty', 'sound_you'):
        v = col(k, w); mm = ~np.isnan(ph) & ~np.isnan(v); p = (ph[mm] - best) % 1
        sl, ic = np.polyfit(p, v[mm], 1); res = v[mm] - (sl * p + ic)
        b = (p * 12).astype(int); med = [float(np.median(v[mm][b == i])) for i in range(12)]
        iqr_raw = float(np.subtract(*np.percentile(v[mm], [75, 25]))); iqr_res = float(np.subtract(*np.percentile(res, [75, 25])))
        out[f'{w} clicks: {k}'] = dict(shift=round(float(best), 2), slope_ms_per_tick=round(float(sl), 1), iqr_raw=round(iqr_raw, 1), iqr_after_removing_sawtooth=round(iqr_res, 1),
                                       medians_12_bins=[round(x, 1) for x in med])
        print(f'{w:5s} -> {k:10s} slope {sl:+6.1f} ms/tick  IQR {iqr_raw:5.1f} -> {iqr_res:5.1f}  |', ' '.join(f'{x:5.0f}' for x in med))
json.dump(out, open('tickfold2.json', 'w'), indent=1)
