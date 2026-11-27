"""Ground runs (13 Nov): own-shot and remote delays with bootstrap 95 % CIs, and remote minus own per run.

Run from anywhere:  python analysis/20261127_audit/stats.py
Writes analysis/20261127_audit/ground_delays.json and prints a table.
Own shots are rebuilt from the raw press log + onsets exactly as tick_sawtooth.py does
(match 60-300 ms, keep +-80 ms around the median); remote delays come from each run's presses.csv.
"""
import os, sys, csv, json, datetime as dt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, ROOT)
import analyze_shooting as A

D1 = os.path.join(ROOT, 'data', '20261113', 'DESKTOP-42SCBR7')
D3 = os.path.join(ROOT, 'data', '20261113_run3')
AN = os.path.join(ROOT, 'analysis')
rng = np.random.default_rng(20261113)


def hhmm(ref, s):
    h, m = map(int, s.split(':'))
    return dt.datetime.fromtimestamp(ref).replace(hour=h, minute=m, second=0, microsecond=0).timestamp()


def own(inputs, onsets, t0, t1, button='mouse_left'):
    _, p = A.load_inputs(inputs, button, 300)
    p = p[(p >= hhmm(p[0], t0)) & (p < hhmm(p[0], t1))]
    d = A.match(p, A.load_wall_onsets(onsets), 60, 300)
    k = np.isfinite(d); k &= np.abs(d - np.median(d[k])) < 80
    return d[k]


def remote(folder):
    r = list(csv.DictReader(open(os.path.join(AN, folder, 'presses.csv'))))
    d = np.array([float(x['remote_delay_ms']) for x in r])
    return d[np.isfinite(d)]


def boot(x, f=np.median, B=4000):
    s = np.array([f(rng.choice(x, len(x))) for _ in range(B)])
    return [round(float(np.percentile(s, 2.5)), 1), round(float(np.percentile(s, 97.5)), 1)]


def boot_diff(a, b, B=4000):
    s = np.array([np.median(rng.choice(a, len(a))) - np.median(rng.choice(b, len(b))) for _ in range(B)])
    return [round(float(np.percentile(s, 2.5)), 1), round(float(np.percentile(s, 97.5)), 1)]


def iqr(x):
    return float(np.subtract(*np.percentile(x, [75, 25])))


RUNS = [
    ('run 1 (120 FPS): Salty -> your PC', 'run 1, your own shot',
     own(os.path.join(D1, 'inputs_desktop-42scbr7_20261113_085750.jsonl'),
         os.path.join(D1, 'audio_desktop-42scbr7_20261113_085750.onsets.csv'), '09:10', '09:16'),
     remote('20261113_salty_shoots')),
    ('run 2 (120 FPS): Salty -> your PC', 'run 2, your own shot',
     own(os.path.join(D1, 'inputs_desktop-42scbr7_20261113_094824.jsonl'),
         os.path.join(D1, 'audio_desktop-42scbr7_20261113_094824.onsets.csv'), '09:48', '09:52'),
     remote('20261113_run2_salty_shoots')),
    ('run 3 (60 FPS): you -> Salty\'s PC', 'run 3, your own shot',
     own(os.path.join(D3, 'DESKTOP-42SCBR7', 'inputs_autofire_desktop-42scbr7_20261113_101632.jsonl'),
         os.path.join(D3, 'DESKTOP-42SCBR7', 'audio_desktop-42scbr7_20261113_101419.onsets.csv'), '10:16', '10:26', 'autofire'),
     remote('20261113_run3_me_shoots')),
    ('run 3 (60 FPS): Salty -> your PC', 'run 3, Salty\'s own shot',
     own(os.path.join(D3, 'SALTY', 'inputs_Salty_20261113_101428.jsonl'),
         os.path.join(D3, 'SALTY', 'audio_Salty_20261113_101428.onsets.csv'), '10:26', '10:32'),
     remote('20261113_run3_salty_shoots')),
]

rows = []
for rl, ol, o, r in RUNS:
    rows.append(dict(path=rl, own_label=ol,
                     own_n=len(o), own_median=round(float(np.median(o)), 1), own_ci=boot(o), own_iqr=round(iqr(o), 1),
                     remote_n=len(r), remote_median=round(float(np.median(r)), 1), remote_ci=boot(r),
                     remote_iqr=round(iqr(r), 1), remote_p95=round(float(np.percentile(r, 95)), 1),
                     remote_p99=round(float(np.percentile(r, 99)), 1),
                     extra_median=round(float(np.median(r) - np.median(o)), 1), extra_ci=boot_diff(r, o)))
med_remote = float(np.median([x['remote_median'] for x in rows]))
med_extra = float(np.median([x['extra_median'] for x in rows]))
res = dict(runs=rows, median_of_run_remote_medians=round(med_remote, 1),
           median_of_run_extra_medians=round(med_extra, 1),
           range_extra=[min(x['extra_median'] for x in rows), max(x['extra_median'] for x in rows)])
json.dump(res, open(os.path.join(HERE, 'ground_delays.json'), 'w'), indent=1)
for x in rows:
    print(f"{x['path']:36s} own {x['own_median']:6.1f} {x['own_ci']} n={x['own_n']:3d} | remote {x['remote_median']:6.1f} "
          f"{x['remote_ci']} n={x['remote_n']:3d} IQR {x['remote_iqr']} p95 {x['remote_p95']} | extra {x['extra_median']:6.1f} {x['extra_ci']}")
print('median of run remote medians', res['median_of_run_remote_medians'], '| median extra', res['median_of_run_extra_medians'], res['range_extra'])
