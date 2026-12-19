"""Per frame of your OBS video (960x540): number of pixels that are bright and warm AND got much brighter than the previous frame
(a muzzle flash or tracer head appearing). HUD side panels masked. Writes vis_flash2.npz."""
import subprocess, numpy as np
VID = r'F:\videos\2026-12-10 21-45-12.mov'; W, H = 960, 540
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', VID, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10**8)
mask = np.zeros((H, W), bool); mask[60:470, 180:780] = True
prev = None; out = []
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.int16)
    lum = f.sum(2)
    warm = (f[..., 0] > 170) & (f[..., 0] - f[..., 2] > 40)
    if prev is None: prev = lum
    out.append(int((warm & (lum - prev > 120) & mask).sum())); prev = lum
n = np.array(out); np.savez('vis_flash2.npz', t=np.arange(len(n)) / 48.0, n=n); print('frames', len(n), 'pct', np.percentile(n, [50, 99, 99.9]))
