import sys, glob, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, '../..'); import audio_onsets as ao
from common import ME, SA, off
Z = np.load('env.npz'); t0 = Z['ts'][0]
cache = {}
def seg(folder, a, b, me):
    if folder not in cache:
        w = glob.glob(folder + '/audio_*.wav')[0]; x, sr = ao.load_wav(w); s2w, _ = ao.clock_fit(w[:-4] + '.timing.jsonl', sr)
        k = np.arange(0, len(x), 480); tt = s2w(k)
        if me: tt = tt + off(tt)
        cache[folder] = (x, sr, k, tt)
    x, sr, k, tt = cache[folder]
    i0 = k[np.searchsorted(tt, t0 + a)]; i1 = k[np.searchsorted(tt, t0 + b)]
    return x[i0:i1], sr
wins = [(SA, 1, 45.9, 50.5, "Salty PC, your no-click salvo at 46.29"), (ME, 1, 45.9, 50.5, "your PC same"),
        (ME, 1, 93.8, 97.5, "your PC, Salty no-click salvo 94.06"), (SA, 0, 93.8, 97.5, "Salty PC same"),
        (SA, 0, 81.5, 83.5, "Salty PC, your CLICKED salvo 81.81"), (ME, 1, 81.5, 83.5, "your PC same")]
fig, ax = plt.subplots(3, 2, figsize=(22, 13)); ax = ax.ravel()
for A, (f, me, a, b, ttl) in zip(ax, wins):
    x, sr = seg(f, a, b, me)
    A.specgram(x, NFFT=1024, Fs=sr, noverlap=768, cmap='magma', vmin=-150, vmax=-40)
    A.set_ylim(0, 12000); A.set_title(ttl)
plt.tight_layout(); plt.savefig('spec.png', dpi=60)
