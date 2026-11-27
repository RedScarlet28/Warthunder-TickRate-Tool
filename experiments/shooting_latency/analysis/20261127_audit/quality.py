"""Recording quality per run: clock pairing and audio delivery gaps, and whether the 16 Nov air
'missing taps' fall inside a recording gap (then they are recording losses, not game losses).
Run from anywhere:  python analysis/20261127_audit/quality.py   -> quality.json
"""
import os, glob, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
DATA = os.path.join(ROOT, 'data')


def clock_stats(path):
    t, off, dly = [], [], []
    for line in open(path, encoding='utf-8'):
        r = json.loads(line)
        if 'offset_ns' in r:
            t.append(r['t_local_ns'] / 1e9); off.append(r['offset_ns'] / 1e9); dly.append(r['delay_ns'] / 1e9)
    t, off, dly = map(np.array, (t, off, dly))
    b = np.floor((t - t[0]) / 5).astype(int); ct, co = [], []
    for k in np.unique(b):
        m = b == k; mm = m & (dly <= np.percentile(dly[m], 20)); ct.append(np.median(t[mm])); co.append(np.median(off[mm]))
    ct, co = np.array(ct), np.array(co)
    return dict(minutes=round(float((t[-1] - t[0]) / 60), 1), offset_ms_median=round(float(np.median(co)) * 1e3, 1),
                offset_ms_range=round(float(np.ptp(co)) * 1e3, 1),
                drift_ppm=round(float(np.polyfit(ct - ct[0], co, 1)[0]) * 1e6, 1),
                max_step_ms_between_5s_windows=round(float(np.max(np.abs(np.diff(co)))) * 1e3, 2),
                rtt_ms_p5=round(float(np.percentile(dly, 5)) * 1e3, 2), rtt_ms_p50=round(float(np.median(dly)) * 1e3, 2))


def gaps(timing):
    rows = [json.loads(l) for l in open(timing, encoding='utf-8')]
    rate = rows[0].get('rate', 48000); rows = [r for r in rows if 'sample_end' in r]
    t = np.array([r['t_wall_ns'] / 1e9 for r in rows]); s = np.array([r['sample_end'] for r in rows])
    late = np.diff(t) - np.diff(s) / rate
    g = np.where(late > 0.02)[0]
    return np.c_[t[g], t[g + 1]], dict(gaps=int(len(g)), missing_s=round(float(late[g].sum()), 2),
                                        minutes=round(float((t[-1] - t[0]) / 60), 1))


res = dict(clocks={}, audio={})
for p in sorted(glob.glob(os.path.join(DATA, '**', 'clock_*.jsonl'), recursive=True)):
    res['clocks'][os.path.relpath(p, DATA)] = clock_stats(p)
G = {}
for p in sorted(glob.glob(os.path.join(DATA, '**', 'audio_*.timing.jsonl'), recursive=True)):
    iv, st = gaps(p); G[p] = iv; res['audio'][os.path.relpath(p, DATA)] = st

# 16 Nov air: taps heard by the shooter but not by the other PC, vs the other PC's recording gaps
A = np.load(os.path.join(ROOT, 'analysis', '20261116_air', 'air.npy')); dn, hold, own, _, rem, _ = A.T
import sys; sys.path.insert(0, ROOT)
from analyze_shooting import load_clock
air = os.path.join(DATA, '20261116_air')
off, _ = load_clock(os.path.join(air, 'DESKTOP-42SCBR7', 'clock_desktop-42scbr7_vs_192-168-1-225_20261116_145309.jsonl'))
my_gaps = G[os.path.join(air, 'DESKTOP-42SCBR7', 'audio_desktop-42scbr7_20261116_145309.timing.jsonl')]
sa_gaps = G[os.path.join(air, 'SALTY', 'audio_Salty_20261116_145305.timing.jsonl')]
def in_gap(t, iv, a=0.0, b=0.8):     # any gap overlapping [t+a, t+b]
    return bool(np.any((iv[:, 0] < t + b) & (iv[:, 1] > t + a)))
oh, rh = ~np.isnan(own), ~np.isnan(rem)
miss = np.where(oh & ~rh)[0]
# presses are on Salty's clock; your PC's timing file is on your clock: ref = local + offset -> local = ref - offset
miss_in_my_gap = sum(in_gap(dn[i] - off(np.array([dn[i]]))[0], my_gap_iv) for i in miss) if False else None
my_local = lambda tref: tref - off(np.array([tref]))[0]
res['air_missing_taps'] = dict(
    heard_by_shooter_not_by_you=int(len(miss)),
    of_those_inside_a_gap_of_your_recording=int(sum(in_gap(my_local(dn[i]), my_gaps) for i in miss)),
    not_heard_by_shooter=int((~oh).sum()),
    of_those_inside_a_gap_of_saltys_recording=int(sum(in_gap(dn[i], sa_gaps, 0.0, 0.3) for i in np.where(~oh)[0])),
    heard_by_both=int((oh & rh).sum()),
    heard_by_both_inside_your_gap=int(sum(in_gap(my_local(dn[i]), my_gaps) for i in np.where(oh & rh)[0])))
json.dump(res, open(os.path.join(HERE, 'quality.json'), 'w'), indent=1)
print(json.dumps(res, indent=1))
