"""Shot messages in Salty's replay vs the clicks (header offset b0; replay clock = Salty's client game clock).
For each click: the nearest shot message of that player's boat within +-1 s. The peak difference for Salty's own shots
vs for your shots tells how much later (in his client) a remote shot is recorded than his own."""
import json, numpy as np
E = np.load('wrpl_events.npz'); Z = np.load('env.npz'); b0 = 1796934322.0
res = {}
for who, msgs, clicks in [('Salty (own shot, local)', E["Salty's_shot"], Z['sa_dn']), ('you (remote shot)', E['yours_shot'], Z['me_dn'])]:
    m = msgs + b0
    d = np.array([(m[np.argmin(np.abs(m - c))] - c) for c in clicks]) * 1000
    h, e = np.histogram(d, np.arange(-1500, 1500, 10)); pk = e[np.argmax(h)] + 5
    near = d[np.abs(d - pk) < 80]
    res[who] = dict(clicks=len(clicks), matched=len(near), peak_ms=float(pk), median_ms=float(np.median(near)), iqr_ms=float(np.subtract(*np.percentile(near, [75, 25]))))
    print(who, res[who])
dd = res['you (remote shot)']['median_ms'] - res['Salty (own shot, local)']['median_ms']
print(f'\nIn Salty\'s client, your shot is recorded {dd:+.0f} ms (median) relative to your click, compared with his own shot relative to his click.')
res['remote_minus_local_ms'] = dd
json.dump(res, open('wrpl_vs_clicks.json', 'w'), indent=1)
