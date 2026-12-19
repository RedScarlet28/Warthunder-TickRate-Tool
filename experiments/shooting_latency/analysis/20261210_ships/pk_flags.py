"""Readable 2-byte packet header (the rest is encrypted): how each header type behaves around shots.
Input: hdr_you.tsv / hdr_salty.tsv in the folder given as argv[1], made with
  tshark -r <pcap> -Y "ip.addr==188.42.39.244 && data" -T fields -e frame.time_epoch -e ip.src -e udp.length -e data.data
  and cut to the first 4 hex chars of the payload. Output pk_flags.json"""
import sys, json, numpy as np, collections
from common import off
S = sys.argv[1]; SRV = '188.42.39.244'
Z = np.load('env.npz'); me, sa = Z['me_dn'], Z['sa_dn']
def load(p, shift):
    r = [l.rstrip('\n').split('\t') for l in open(p) if l.count('\t') == 3]
    t = np.array([float(x[0]) for x in r]); t = t + (off(t) if shift else 0)
    return t, np.array([x[1] == SRV for x in r]), np.array([int(x[2]) for x in r]), np.array([x[3] for x in r])
out = {}
for pc, shift in [('you', True), ('salty', False)]:
    t, down, ln, h = load(f'{S}/hdr_{pc}.tsv', shift)
    for d in (True, False):
        m = down == d; name = f"{pc}_{'down' if d else 'up'}"
        cnt = collections.Counter(h[m]); rows = {}
        for flag, n in cnt.most_common(5):
            k = m & (h == flag); tt = t[k]
            gaps = np.diff(tt) * 1000
            rec = dict(count=n, per_s=round(n / (t[m][-1] - t[m][0]), 2), median_len=float(np.median(ln[k])),
                       gap_median_ms=round(float(np.median(gaps)), 1) if len(gaps) else None)
            # click-triggered rate of this flag (per click per 50 ms bin) minus shifted control, 0-1 s
            for who, cl, oth in [('after_your_clicks', me, sa), ('after_salty_clicks', sa, me)]:
                cl = np.array([c for c in cl if np.min(np.abs(oth - c)) > 3]); bins = np.arange(-0.1, 1.0, 0.05)
                hh = lambda cc: np.histogram(np.concatenate([tt[(tt > c - 0.1) & (tt < c + 1)] - c for c in cc]), bins)[0] / len(cc)
                rng = np.random.default_rng(0); ctrl = np.mean([hh(cl + rng.uniform(5, 9, len(cl)) * rng.choice([-1, 1], len(cl))) for _ in range(10)], 0)
                ex = hh(cl) - ctrl; i = int(np.argmax(ex))
                rec[who] = dict(peak_bin_ms=int(bins[i] * 1000), peak_extra_per_click=round(float(ex[i]), 3), total_extra_0_1s=round(float(ex.sum()), 2))
            rows[flag] = rec
        out[name] = rows
        print(name, json.dumps(rows, indent=1))
json.dump(out, open('pk_flags.json', 'w'), indent=1)
