"""The c000 downstream packets right after a click (probably the server relaying the shot to both players).
Fine histogram (10 ms) after each shooter's clicks, per PC, and the first c000 per click. Output pk_fire.json"""
import sys, json, numpy as np
from common import off
S = sys.argv[1]; SRV = '188.42.39.244'
Z = np.load('env.npz'); me, sa = Z['me_dn'], Z['sa_dn']
def load(p, shift, flag):
    r = [l.rstrip('\n').split('\t') for l in open(p) if l.count('\t') == 3]
    t = np.array([float(x[0]) for x in r]); t = t + (off(t) if shift else 0)
    k = np.array([x[1] == SRV and x[3] == flag for x in r]); return t[k], np.array([int(x[2]) for x in r])[k]
C = {'your PC': load(f'{S}/hdr_you.tsv', True, 'c000'), "Salty's PC": load(f'{S}/hdr_salty.tsv', False, 'c000')}
out = {}; rng = np.random.default_rng(0); bins = np.arange(0, 0.31, 0.01)
for who, cl, oth in [('your clicks', me, sa), ("Salty's clicks", sa, me)]:
    cl = np.array([c for c in cl if np.min(np.abs(oth - c)) > 3])
    for pc, (t, L) in C.items():
        hh = lambda cc: np.histogram(np.concatenate([t[(t > c) & (t < c + 0.31)] - c for c in cc]), bins)[0] / len(cc)
        ex = hh(cl) - np.mean([hh(cl + rng.uniform(5, 9, len(cl)) * rng.choice([-1, 1], len(cl))) for _ in range(20)], 0)
        first = np.array([(t[(t > c) & (t < c + 0.3)][0] - c) * 1000 for c in cl if ((t > c) & (t < c + 0.3)).any()])
        first_len = np.array([L[(t > c) & (t < c + 0.3)][0] for c in cl if ((t > c) & (t < c + 0.3)).any()])
        key = f'{who} -> {pc}'
        out[key] = dict(n=len(cl), extra_per_10ms_bin=np.round(ex, 2).tolist(), first_c000_ms_pct_10_25_50_75_90=np.round(np.percentile(first, [10, 25, 50, 75, 90]), 1).tolist(),
                        first_c000_len_median=float(np.median(first_len)))
        print(f'{key:30s} extra c000 per click, 10 ms bins 0-300 ms:'); print('   ', ' '.join(f'{v:+.2f}' for v in ex))
        print('    first c000 after click (ms) pct 10/25/50/75/90:', out[key]['first_c000_ms_pct_10_25_50_75_90'], ' len', out[key]['first_c000_len_median'])
json.dump(out, open('pk_fire.json', 'w'), indent=1)
