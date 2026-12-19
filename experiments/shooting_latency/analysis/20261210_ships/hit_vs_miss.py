"""Extra downstream bytes per tick after shots that HIT (damage in Salty's replay) vs shots that MISSED, on both PCs."""
import json, numpy as np
exec(open('pk_ticks.py').read().split("res = {}")[0].split("print('ticks'")[0])
H = json.load(open('wrpl_hits.json'))['hits']
hit_clicks = {'you': np.array([h['click'] for h in H if h['shooter'] == 'you']), 'salty': np.array([h['click'] for h in H if h['shooter'] == 'Salty'])}
lags = np.arange(-2, 22); out = {}
for who, clicks, other in [('you', me, sa), ('salty', sa, me)]:
    cl = np.array([c for c in clicks if np.min(np.abs(other - c)) > 3 and lo < c < hi - 2])
    ishit = np.array([np.min(np.abs(hit_clicks[who] - c)) < 0.01 if len(hit_clicks[who]) else False for c in cl])
    for lab, sel in [('hit', ishit), ('miss', ~ishit)]:
        kc = [tick(np.array([c]))[0] - k0 for c in cl[sel]]
        my = np.array([[ey[k + L] for L in lags] for k in kc]).mean(0); ms = np.array([[es[k + L] for L in lags] for k in kc]).mean(0)
        out[f'{who} shoots, {lab}'] = dict(n=int(sel.sum()), yours=np.round(my).tolist(), salty=np.round(ms).tolist())
        print(f'{who} shoots, {lab:4s} n={sel.sum():3d}  ticks {lags[0]}..{lags[-1]}')
        print('   your PC :', ' '.join(f'{v:4.0f}' for v in my)); print('   Salty PC:', ' '.join(f'{v:4.0f}' for v in ms))
json.dump(dict(lags=lags.tolist(), **out), open('hit_vs_miss.json', 'w'), indent=1)
