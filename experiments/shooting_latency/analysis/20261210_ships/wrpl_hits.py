"""Per hit: the click that fired it, the replay shot and damage messages, and the impact packet on Salty's PC.
c = (damage message + b0) - impact packet arrival; if c is constant, it calibrates the replay clock to Salty's clock."""
import json, numpy as np
from common import off
E = np.load("wrpl_events.npz"); Z = np.load("env.npz"); K = -0.635; b0 = 1796934322.0 - K; K = 0.0   # b0 re-anchored: shot message ~ click + 0 (unknown constant X)
B = np.load('pk_salty.npy'); S = B[B[:, 1] == 1]; A = np.load('pk_you.npy'); A[:, 0] += off(A[:, 0]); Y = A[A[:, 1] == 1]
med = 62.0
def first_big(P, a, b, extra=60):   # first downstream packet clearly above normal size in [a, b]
    m = (P[:, 0] > a) & (P[:, 0] < b) & (P[:, 2] > med + extra); return P[m, 0][0] if m.any() else np.nan
rows = []
for shooter, target, clicks in [("Salty's", 'yours', Z['sa_dn']), ('yours', "Salty's", Z['me_dn'])]:
    sh = E[f'{shooter}_shot'] + b0; dm = E[f'{target}_dmg'] + b0
    for x in sh:
        d = dm[(dm > x + 0.25) & (dm < x + 0.8)]
        if not len(d): continue
        c = clicks[np.argmin(np.abs(clicks - (x - K)))]
        if abs(c - (x - K)) > 0.08: continue
        d = d[0]
        # impact packet: first big downstream packet within +-250 ms of where the damage should be
        rows.append(dict(shooter='Salty' if shooter == "Salty's" else 'you', click=float(c), shot_msg_ms=(x - c) * 1000, dmg_msg_ms=(d - c) * 1000,
                         salty_pkt_ms=(first_big(S, d - 0.35, d + 0.35) - c) * 1000, your_pkt_ms=(first_big(Y, d - 0.35, d + 0.35) - c) * 1000))
r = lambda k, w: np.array([x[k] for x in rows if x['shooter'] == w], float)
out = {}
for w in ('you', 'Salty'):
    c1 = r('dmg_msg_ms', w) - r('salty_pkt_ms', w); c2 = r('salty_pkt_ms', w) - r('your_pkt_ms', w)
    out[w] = dict(hits=len(r('dmg_msg_ms', w)), shot_to_damage_ms=np.round(np.percentile(r('dmg_msg_ms', w) - r('shot_msg_ms', w), [10, 50, 90])).tolist(),
                  damage_msg_minus_salty_packet_ms=np.round(np.nanpercentile(c1, [10, 25, 50, 75, 90]), 1).tolist(),
                  salty_packet_minus_your_packet_ms=np.round(np.nanpercentile(c2, [10, 50, 90]), 1).tolist(),
                  click_to_impact_packet_salty_pc_ms=np.round(np.nanpercentile(r('salty_pkt_ms', w), [10, 50, 90])).tolist())
    print(w, 'shoots:', out[w])
json.dump(dict(summary=out, hits=rows), open('wrpl_hits.json', 'w'), indent=1)
