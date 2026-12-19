"""Shared loaders for the 27 Nov ship session (both PCs). All times end up on Salty's clock (seconds)."""
import os, sys, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, ROOT)
from analyze_shooting import load_clock  # noqa: E402

D = os.path.join(ROOT, 'data', '20261127')
ME, SA = os.path.join(D, 'DESKTOP-42SCBR7'), os.path.join(D, 'SALTY')
off, _ = load_clock(glob.glob(os.path.join(ME, 'clock_*.jsonl'))[0])  # ref = local + off(local)


def presses(folder, btn='mouse_left'):
    p = glob.glob(os.path.join(folder, 'inputs_*.jsonl'))[0]
    dn, up = [], []
    for l in open(p):
        d = json.loads(l)
        if d.get('btn') != btn: continue
        (dn if d['down'] else up).append(d['t_wall_ns'] / 1e9)
    dn, up = np.array(dn), np.array(up)
    hold = np.array([(up[up > t][0] - t) * 1000 if (up > t).any() else np.nan for t in dn])
    return dn, hold


def envelope(folder, hop_ms=5.0, hp=300.0):
    """dB energy envelope (high-passed). Returns (t_wall_s on the PC's own clock, db)."""
    import audio_onsets as ao
    w = glob.glob(os.path.join(folder, 'audio_*.wav'))[0]
    x, sr = ao.load_wav(w)
    x = ao.highpass(x, sr, hp)
    h = int(round(sr * hop_ms / 1000))
    n = len(x) // h
    e = (x[:n * h].reshape(n, h).astype(np.float64) ** 2).mean(1)
    s2w, _ = ao.clock_fit(w[:-4] + '.timing.jsonl', sr)
    return s2w(np.arange(n) * h + h / 2), 10 * np.log10(e + 1e-12)
