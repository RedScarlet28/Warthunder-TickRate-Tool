"""16 Nov air run: are the 79 'late' own shots (190-250 ms) a real delayed fire path or a missed first round?

For every press heard on Salty's PC, measure the high-passed audio energy on Salty's own recording in
130-175 ms (where the early cluster's first round sits) against the 100 ms before the press.
If late-cluster presses also show a sound burst at 130-175 ms, the detector simply missed a quieter first round.
Run from anywhere:  python analysis/20261127_audit/air_late_cluster.py
"""
import os, csv, wave, json
import numpy as np
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
D = os.path.join(ROOT, 'data', '20261116_air', 'SALTY')
dn, hold, own, _, rem, _ = np.load(os.path.join(ROOT, 'analysis', '20261116_air', 'air.npy')).T
r = list(csv.DictReader(open(os.path.join(D, 'audio_Salty_20261116_145305.onsets.csv'))))
tw = np.array([float(x['t_wall_s']) for x in r]); smp = np.array([int(x['sample']) for x in r])
f = wave.open(os.path.join(D, 'audio_Salty_20261116_145305.wav'))
x = np.frombuffer(f.readframes(f.getnframes()), np.int16).reshape(-1, 2).mean(1) / 32768
x = sosfilt(butter(4, 1500, 'hp', fs=48000, output='sos'), x)


def rms(p, a_ms, b_ms):
    s0, s1 = int(np.interp(p + a_ms / 1000, tw, smp)), int(np.interp(p + b_ms / 1000, tw, smp))
    return float(np.sqrt(np.mean(x[s0:s1] ** 2)) + 1e-9)


oh = ~np.isnan(own)
early = oh & (own < 185); late = oh & (own >= 185)
res = {}
for name, m in (('early (<185 ms)', early), ('late (>=185 ms)', late)):
    ratio = np.array([20 * np.log10(rms(p, 130, 175) / rms(p, -100, 0)) for p in dn[m]])
    res[name] = dict(n=int(m.sum()), own_median_ms=round(float(np.median(own[m])), 1),
                     burst_130_175_vs_before_db_median=round(float(np.median(ratio)), 1),
                     share_with_burst_over_6db=round(float(np.mean(ratio > 6)), 2),
                     hold_median_ms=round(float(np.median(hold[m])), 1),
                     remote_heard_share=round(float(np.mean(~np.isnan(rem[m]))), 2))
allown = own[oh]
res['all heard'] = dict(n=int(oh.sum()), median=round(float(np.median(allown)), 1),
                        iqr=round(float(np.subtract(*np.percentile(allown, [75, 25]))), 1))
json.dump(res, open(os.path.join(HERE, 'air_late_cluster.json'), 'w'), indent=1)
print(json.dumps(res, indent=1))
