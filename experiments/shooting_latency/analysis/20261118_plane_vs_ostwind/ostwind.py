"""18 Nov cross-PC timing from loud events, with chance controls. All times on Salty's clock.

A) Your plane's shots heard on Salty's PC (Ostwind): per press, the first LOUD onset on Salty's PC 200-320 ms
   later, for several loudness thresholds; control = the same presses shifted by +-3..8 s.
B) Salty's Ostwind heard on your PC, without a press log: the loudest onsets on Salty's PC during the
   engagement (no presses of yours nearby) matched to a loud onset on your PC 60-200 ms later.
   Control = your PC's onsets shifted by 5 s. Labelled "Salty-originated loud events (probably Ostwind fire)".
Run from anywhere:  python ostwind.py      -> ostwind.json
"""
import os, sys, csv, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, ROOT)
from analyze_shooting import load_clock
D = os.path.join(ROOT, 'data', '20261118')
off, _ = load_clock(os.path.join(D, 'DESKTOP-42SCBR7', 'clock_desktop-42scbr7_vs_192-168-1-225_20261118_180447.jsonl'))
Z = np.load(os.path.join(HERE, 'cross.npz'))
me_dn, me_hold = Z['me_dn'], Z['me_hold']


def onsets(p):
    r = list(csv.DictReader(open(p)))
    return np.array([float(x['t_wall_s']) for x in r]), np.array([float(x['strength']) for x in r])


t_sa, s_sa = onsets(os.path.join(D, 'SALTY', 'onsets_all.csv'))
t_me, s_me = onsets(os.path.join(D, 'DESKTOP-42SCBR7', 'onsets_all.csv')); t_me = t_me + off(t_me)
rng = np.random.default_rng(18)
iqr = lambda x: float(np.subtract(*np.percentile(x, [75, 25]))) if len(x) > 1 else float('nan')
res = {}

# ---- A) plane -> Ostwind
def loud_after(presses, k, lo=200, hi=320):
    d, held = [], []
    for p, h in zip(presses, me_hold):
        base = s_sa[(t_sa > p - 2) & (t_sa < p)]
        ref = np.median(base) if len(base) else np.median(s_sa)
        m = np.where((t_sa > p + lo / 1000) & (t_sa < p + hi / 1000) & (s_sa > k * ref))[0]
        if len(m): d.append((t_sa[m[0]] - p) * 1000); held.append(h)
    return np.array(d), np.array(held)

A = {}
for k in (3, 4, 6):
    d, h = loud_after(me_dn, k)
    ctrl = [len(loud_after(me_dn + rng.choice([-1, 1], len(me_dn)) * rng.uniform(3, 8, len(me_dn)), k)[0]) for _ in range(20)]
    A[f'k={k}'] = dict(n_presses=len(me_dn), matched=len(d), median_ms=round(float(np.median(d)), 1) if len(d) else None,
                       iqr_ms=round(iqr(d), 1), chance_matches_median=float(np.median(ctrl)), chance_p95=float(np.percentile(ctrl, 95)),
                       matched_short_holds_under50=int((h < 50).sum()), presses_short_holds_under50=int((me_hold < 50).sum()))
res['plane_to_ostwind'] = A

# ---- B) Ostwind -> plane (press-free)
t0 = t_me.min()
def engagement(a, b, q=97):
    m = (t_sa > t0 + a) & (t_sa < t0 + b)
    # skip anything within 1 s of one of your presses (your own gun)
    far = np.array([np.min(np.abs(me_dn - t)) > 1.0 for t in t_sa[m]])
    tt, ss = t_sa[m][far], s_sa[m][far]
    if not len(tt): return None
    top = tt[ss >= np.percentile(ss, q)]
    loud_me = t_me[s_me >= np.percentile(s_me, 90)]
    def match(shift):
        d = []
        for t in top:
            mm = (loud_me + shift > t + 0.06) & (loud_me + shift < t + 0.2)
            if mm.any(): d.append((loud_me[mm][0] + shift - t) * 1000)
        return np.array(d)
    d = match(0.0); c = match(5.0)
    return dict(window_s=[a, b], salty_loud_events=len(top), matched=len(d), median_ms=round(float(np.median(d)), 1) if len(d) else None,
                iqr_ms=round(iqr(d), 1), control_matched=len(c),
                second_peak_340_380=int(sum(((loud_me > t + 0.34) & (loud_me < t + 0.38)).any() for t in top)))
res['ostwind_to_plane_engagement'] = engagement(440, 915)
res['ostwind_to_plane_quiet_control'] = engagement(160, 420)
res['note'] = ('B has no press log: "Salty-originated loud events" are probably Ostwind fire but may include impacts. '
               'Times are on Salty\'s clock; the clock offset slews by ~120 ms over the run and load_clock follows it.')
json.dump(res, open(os.path.join(HERE, 'ostwind.json'), 'w'), indent=1)
print(json.dumps(res, indent=1))
