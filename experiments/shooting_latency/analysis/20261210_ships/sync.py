"""Map each video's time axis onto wall-clock time (Salty's clock).

- Your OBS videos: cross-correlate their audio with your audio recorder (which has wall-clock timing).
- Salty's ShadowPlay video: his audio recorder caught only ~1 s every 30 s (it was on the monitor's HDMI output),
  but each of those bursts is timed, so each burst is cross-correlated with his video's audio.
Fits video_t -> wall_t = a * video_t + b per video; prints residuals. Output: sync.json
"""
import os, sys, glob, json
import numpy as np
from scipy.signal import fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, ROOT)
import audio_onsets as ao
from analyze_shooting import load_clock
D = os.path.join(ROOT, 'data', '20261210')
ME, SA, V = [os.path.join(D, x) for x in ('DESKTOP-42SCBR7', 'SALTY', 'video')]
off, _ = load_clock(glob.glob(os.path.join(ME, 'clock_*.jsonl'))[0])


def hp(x, sr): return ao.highpass(x.astype(np.float32), sr, 300)


def best_lag(ref, seg):
    """lag (samples) of seg inside ref maximising normalised cross-correlation."""
    c = fftconvolve(ref, seg[::-1], 'valid')
    e = np.sqrt(fftconvolve(ref ** 2, np.ones(len(seg)), 'valid')) * np.sqrt((seg ** 2).sum()) + 1e-12
    r = c / e; i = int(np.argmax(r)); return i, float(r[i])


def recorder(folder):
    w = glob.glob(os.path.join(folder, 'audio_*.wav'))[0]
    x, sr = ao.load_wav(w); s2w, _ = ao.clock_fit(w[:-4] + '.timing.jsonl', sr)
    return hp(x, sr), sr, s2w


out = {}
# ---- your videos: 4 s windows of the video every 20 s, found in your recorder audio
xr, sr, s2w = recorder(ME)
for name in ('me_video_audio_a', 'me_video_audio_b'):
    xv, _ = ao.load_wav(os.path.join(V, name + '.wav')); xv = hp(xv, sr)
    pts = []
    for t in np.arange(2, len(xv) / sr - 6, 20.0):
        seg = xv[int(t * sr): int((t + 4) * sr)]
        if np.sqrt((seg ** 2).mean()) < 1e-4: continue
        i, r = best_lag(xr, seg)
        if r > 0.5:
            w = float(s2w(i)); pts.append((t, w + float(off(w)), r))
    pts = np.array(pts)
    if len(pts) < 2:
        print(name, 'not enough overlap with the audio recorder (video started before it)'); continue
    a, b = np.polyfit(pts[:, 0], pts[:, 1], 1); res = (pts[:, 1] - (a * pts[:, 0] + b)) * 1000
    out[name] = dict(a=a, b=b, n=len(pts), resid_ms_max=float(np.abs(res).max()), resid_ms_sd=float(res.std()), corr_min=float(pts[:, 2].min()))
    print(name, out[name])

# ---- Salty's video: each recorder burst found in the video audio
w = glob.glob(os.path.join(SA, 'audio_*.wav'))[0]
xs, sr = ao.load_wav(w); xs = hp(xs, sr)
s2ws, _ = ao.clock_fit(w[:-4] + '.timing.jsonl', sr)
tim = [json.loads(l) for l in open(w[:-4] + '.timing.jsonl')][1:]
se = np.array([r['sample_end'] for r in tim]); tw = np.array([r['t_wall_ns'] / 1e9 for r in tim])
cuts = np.where(np.diff(tw) > 0.5)[0]
starts = np.r_[0, se[cuts]]; ends = np.r_[se[cuts], se[-1]]
xv, _ = ao.load_wav(os.path.join(V, 'salty_video_audio.wav')); xv = hp(xv, sr)
pts = []
for s0, s1 in zip(starts, ends):
    seg = xs[s0 + 2400: s1 - 2400]          # trim 50 ms each side
    if len(seg) < sr * 0.4: continue
    i, r = best_lag(xv, seg)
    # wall time of sample s0+2400: use the burst's own buffer timing (lower envelope)
    k = np.where((se > s0) & (se <= s1))[0]
    wall0 = np.min(tw[k] - (se[k] - (s0 + 2400)) / sr)
    pts.append((i / sr, wall0, r))
pts = np.array(pts)
print('salty bursts (video_t, wall, corr):'); print(np.round(pts[:, [0, 2]], 3))
good = pts[pts[:, 2] > 0.5]
if len(good) >= 3:
    a, b = np.polyfit(good[:, 0], good[:, 1], 1); res = (good[:, 1] - (a * good[:, 0] + b)) * 1000
    out['salty_video'] = dict(a=a, b=b, n=len(good), resid_ms_max=float(np.abs(res).max()), resid_ms_sd=float(res.std()), corr_min=float(good[:, 2].min()))
    print('salty_video', out['salty_video'], 'resid', np.round(res, 1))
json.dump(out, open(os.path.join(HERE, 'sync.json'), 'w'), indent=1)
