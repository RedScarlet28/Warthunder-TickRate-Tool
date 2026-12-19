"""Click-triggered average of frame motion. Your video uses the audio sync; Salty's video offset is scanned."""
import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
Z = np.load('env.npz'); S = json.load(open('sync.json'))['me_video_audio_b']
def eta(t, m, clicks, lo=-0.3, hi=1.2, step=1/240):
    g = np.arange(lo, hi, step); acc = []
    for c in clicks:
        if c + lo < t[0] or c + hi > t[-1]: continue
        acc.append(np.interp(c + g, t, m))
    A = np.array(acc); A = A - A[:, g < 0].mean(1, keepdims=True); return g, A
M = np.load('motion_me.npz'); tw = S['a'] * M['t'] + S['b']
g, A = eta(tw, M['m'], Z['me_dn'])
mean = A.mean(0); print('your video: n', len(A))
# first frame where the average rises above 25% of its max after 0
print('avg motion every 50 ms:', np.round(mean[::12], 2))
# per-click onset: first frame (after 60 ms) whose motion jumps > 4 sd of the pre-click frames
on = []
for c in Z['me_dn']:
    m_ = (tw > c - 0.4) & (tw < c); post = np.where((tw > c + 0.06) & (tw < c + 0.5))[0]
    if m_.sum() < 5 or not len(post): continue
    thr = M['m'][m_].mean() + 4 * M['m'][m_].std(); j = post[M['m'][post] > thr]
    if len(j): on.append((tw[j[0]] - c) * 1000)
on = np.array(on); print('per-click visible onset: n', len(on), 'pct 10/25/50/75/90', np.round(np.percentile(on, [10, 25, 50, 75, 90])))
Ms = np.load('motion_salty.npz')
best = []
for b in np.arange(1796935630, 1796935665, 0.02):
    gs, As = eta(Ms['t'] + b, Ms['m'], Z['sa_dn'], lo=-0.2, hi=0.6)
    if len(As) < 20: continue
    mm = As.mean(0); best.append((mm.max(), b, gs[np.argmax(mm)]))
best.sort(reverse=True); print('salty offset scan top:', [(round(a, 2), round(b, 2), round(c * 1000)) for a, b, c in best[:5]])
fig, ax = plt.subplots(2, 1, figsize=(10, 7)); ax[0].plot(g * 1000, mean); ax[0].set_title('your video: motion around your clicks'); ax[0].axvline(0, c='k')
b0 = best[0][1]; gs, As = eta(Ms['t'] + b0, Ms['m'], Z['sa_dn']); ax[1].plot(gs * 1000, As.mean(0)); ax[1].set_title(f"Salty's video at offset {b0:.2f}: motion around his clicks"); ax[1].axvline(0, c='k')
for a in ax: a.set_xlabel('ms after click'); a.grid(alpha=.3)
plt.tight_layout(); plt.savefig('vis_own.png', dpi=70)
json.dump(dict(me_visual_onset_pct=list(np.percentile(on, [10, 25, 50, 75, 90])), salty_scan=[(float(a), float(b), float(c)) for a, b, c in best[:10]]), open('vis_own.json', 'w'), indent=1)
