"""Per shot: the event tick (max of combined extra bytes, ticks 10-19 after the click), its arrival on each PC,
and on your PC the delay from that packet to the next sound onset. Output pk_pershot.json"""
import json, csv, numpy as np
exec(open('pk_ticks.py').read().split("res = {}")[0].split("print('ticks'")[0])
from common import ME, os
r = list(csv.DictReader(open(os.path.join(ME, 'onsets_all.csv'))))
on = np.array([float(x['t_wall_s']) for x in r]); on = on + off(on)
Yd = Y[(Y[:, 0] > lo) & (Y[:, 0] < hi)]; Sd = S[(S[:, 0] > lo) & (S[:, 0] < hi)]
ky, ks = tick(Yd[:, 0]) - k0, tick(Sd[:, 0]) - k0
out = {}
for who, clicks, other in [('you shoot', me, sa), ('salty shoots', sa, me)]:
    rows = []
    for c in clicks:
        if np.min(np.abs(other - c)) <= 3 or not (lo < c < hi - 2): continue
        kc = tick(np.array([c]))[0] - k0; L = np.arange(10, 20); e = ey[kc + L] + es[kc + L]
        if e.max() < 60: continue                       # no clear event
        kk = kc + L[np.argmax(e)]
        # first tick of the event (walk back while combined excess stays > 40)
        while ey[kk - 1] + es[kk - 1] > 40 and kk - 1 > kc + 8: kk -= 1
        ty_ = Yd[ky == kk, 0].min() if (ky == kk).any() else np.nan; ts_ = Sd[ks == kk, 0].min() if (ks == kk).any() else np.nan
        snd = on[(on > ty_ + 0.03) & (on < ty_ + 0.4)]
        rows.append(dict(click=c, tick_after_click=int(kk - kc), you_ms=(ty_ - c) * 1000, salty_ms=(ts_ - c) * 1000,
                         salty_minus_you_ms=(ts_ - ty_) * 1000, your_sound_after_packet_ms=(snd[0] - ty_) * 1000 if len(snd) else np.nan))
    a = lambda k: np.array([x[k] for x in rows], float)
    pr = lambda x: np.round(np.nanpercentile(x, [10, 25, 50, 75, 90]), 1).tolist()
    out[who] = dict(n=len(rows), of=int(sum(1 for c in clicks if np.min(np.abs(other - c)) > 3)),
                    event_tick_hist={int(k): int(v) for k, v in zip(*np.unique(a('tick_after_click'), return_counts=True))},
                    click_to_packet_your_pc=pr(a('you_ms')), click_to_packet_salty_pc=pr(a('salty_ms')),
                    salty_minus_you=pr(a('salty_minus_you_ms')), your_pc_packet_to_next_sound=pr(a('your_sound_after_packet_ms')))
    print(who, json.dumps(out[who], indent=1))
json.dump(out, open('pk_pershot.json', 'w'), indent=1)
