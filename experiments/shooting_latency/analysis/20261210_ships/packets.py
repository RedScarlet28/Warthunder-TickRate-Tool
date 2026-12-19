"""Packet timing on both PCs, 10 Dec boat session (same game server 188.42.39.244:20066).
Output: packets.json and console. Times in each capture are that PC's own clock."""
import os, subprocess, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SRV, PORT = '188.42.39.244', '20066'
caps = {'you': os.path.join(ROOT, 'data', '20261210', 'DESKTOP-42SCBR7', 'shoot_DESKTOP-42SCBR7_214450.pcapng'),
        'salty': os.path.join(ROOT, 'data', '20261210', 'SALTY', 'shoot_SALTY_214331.pcapng')}
def rz(t, f):
    ph = 2 * np.pi * f * t; return len(t) * (np.cos(ph).mean() ** 2 + np.sin(ph).mean() ** 2)
res = {}
for who, pc in caps.items():
    cache = os.path.join(HERE, f'pk_{who}.npy')
    if not os.path.exists(cache):
        out = subprocess.run([r'C:\Program Files\Wireshark\tshark.exe', '-r', pc, '-Y', f'ip.addr=={SRV} && udp.port=={PORT}',
                              '-T', 'fields', '-e', 'frame.time_epoch', '-e', 'ip.src', '-e', 'udp.length'], capture_output=True, text=True).stdout.split('\n')
        np.save(cache, np.array([(float(t), 1 if s == SRV else 0, int(l)) for t, s, l in (x.split('\t') for x in out if x.strip())]))
    A = np.load(cache)
    for name, m in [('down', A[:, 1] == 1), ('up', A[:, 1] == 0)]:
        t = A[m, 0]; dur = t[-1] - t[0]; g = np.diff(t) * 1000
        h, e = np.histogram(g, bins=np.arange(0, 80.5, 0.5)); top = np.argsort(h)[::-1][:4]
        W = 120; best = []
        for s in np.arange(t[0], t[-1] - W, W):
            tw = t[(t >= s) & (t < s + W)]; fs = np.arange(15, 70, 0.002); z = np.array([rz(tw, f) for f in fs])
            best.append(round(float(fs[z.argmax()]), 2))
        res[f'{who}_{name}'] = dict(packets=len(t), per_s=round(len(t) / dur, 1), median_bytes=float(np.median(A[m, 2])),
                                     common_gaps_ms=[round(e[i] + 0.25, 2) for i in top], best_grid_hz_per_120s=best,
                                     gap_p99_ms=round(float(np.percentile(g, 99)), 1), gap_max_ms=round(float(g.max()), 1))
        print(who, name, res[f'{who}_{name}'])
json.dump(res, open(os.path.join(HERE, 'packets.json'), 'w'), indent=1)
