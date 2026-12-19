"""27 Nov ships at 7.09 km: per shot, click -> own salvo, -> explosion on the target's PC, -> hit tone on the shooter's PC.
All on Salty's clock. Output hits.json."""
import json, numpy as np
from common import ME, SA, off
import glob
Z = np.load('env.npz'); t0 = Z['ts'][0]
PC = {'me': (Z['tm'], Z['dm']), 'salty': (Z['ts'], Z['ds'])}
def onset(pc, a, b, jump=15, hold=None):
    """First rise of `jump` dB over the 200 ms before `a`; with hold, the level must stay above it for 300 ms
    (the hit tone is a steady ~1 s block, so a short bump doesn't count)."""
    t, d = PC[pc]; m = np.where((t > a) & (t < b))[0]
    base = np.median(d[m[0]-40:m[0]])
    k = [i for i in m if d[i] > base + jump and (hold is None or np.median(d[i:i+60]) > hold)]
    if not len(k): return None
    j = k[0]
    while d[j-1] > base + 5: j -= 1
    return float(t[j])
# shooter, click (rel s), approx impact (rel s) -- pairs found by eye (flight ~12 s), see FINDINGS
ev = [('salty', 33.85, 46.29), ('salty', 60.20, 72.42), ('me', 81.68, 94.06), ('me', 97.60, 109.86), ('me', 111.30, 123.55),
      ('me', 126.92, 138.99), ('me', 140.56, 152.71), ('me', 153.82, 166.15), ('salty', 171.33, 183.75), ('salty', 203.87, 216.06),
      ('salty', 218.76, 231.08), ('salty', 247.79, 260.16), ('me', 255.20, 267.50), ('salty', 265.48, 277.69), ('me', 285.59, 297.98)]
rows = []
for sh, c, imp in ev:
    tgt = 'salty' if sh == 'me' else 'me'
    clicks = Z['me_dn'] if sh == 'me' else Z['sa_dn']
    ck = float(clicks[np.argmin(abs(clicks - (t0 + c)))])
    salvo = onset(sh, ck + 0.05, ck + 0.4, jump=15, hold=-50)
    boom = onset(tgt, t0 + imp - 0.25, t0 + imp + 0.25)
    tone = onset(sh, t0 + imp - 0.25, t0 + imp + 0.45, jump=12, hold=-60)
    r = dict(shooter=sh, t_rel=round(ck - t0, 2), click_to_salvo_ms=round((salvo - ck) * 1e3), click_to_target_explosion_s=round(boom - ck, 3),
             click_to_shooter_tone_s=round(tone - ck, 3) if tone else None, tone_minus_explosion_ms=round((tone - boom) * 1e3) if tone else None)
    rows.append(r); print(r)
d = np.array([r['tone_minus_explosion_ms'] for r in rows if r['tone_minus_explosion_ms'] is not None])
cs = np.array([r['click_to_salvo_ms'] for r in rows])
fl = np.array([r['click_to_target_explosion_s'] for r in rows])
summ = dict(n_shots=len(rows), n_with_tone=len(d), tone_minus_explosion_median_ms=float(np.median(d)),
            tone_minus_explosion_range_ms=[int(d.min()), int(d.max())], tone_minus_explosion_iqr_ms=float(np.subtract(*np.percentile(d, [75, 25]))),
            click_to_salvo_median_ms=float(np.median(cs)), click_to_salvo_iqr_ms=float(np.subtract(*np.percentile(cs, [75, 25]))),
            click_to_explosion_s=[float(fl.min()), float(np.median(fl)), float(fl.max())])
print(summ)
json.dump(dict(summary=summ, shots=rows), open('hits.json', 'w'), indent=1)
