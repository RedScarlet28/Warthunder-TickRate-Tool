"""10 Dec ship session: loaders. All times are on Salty's clock (seconds)."""
import os, sys, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, ROOT)
import audio_onsets as ao
from analyze_shooting import load_clock
D = os.path.join(ROOT, 'data', '20261210')
ME, SA, V = [os.path.join(D, x) for x in ('DESKTOP-42SCBR7', 'SALTY', 'video')]
off, _ = load_clock(glob.glob(os.path.join(ME, 'clock_*.jsonl'))[0])

def presses(folder, btn='mouse_left'):
    dn, up = [], []
    for l in open(glob.glob(os.path.join(folder, 'inputs_*.jsonl'))[0]):
        d = json.loads(l)
        if d.get('btn') == btn: (dn if d['down'] else up).append(d['t_wall_ns'] / 1e9)
    dn, up = np.array(dn), np.array(up)
    return dn, np.array([(up[up > t][0] - t) * 1000 if (up > t).any() else np.nan for t in dn])

def env(x, sr, hop_ms=5.0, hp=300.0):
    x = ao.highpass(x.astype(np.float32), sr, hp); h = int(round(sr * hop_ms / 1000)); n = len(x) // h
    return 10 * np.log10((x[:n * h].reshape(n, h).astype(np.float64) ** 2).mean(1) + 1e-12), h
