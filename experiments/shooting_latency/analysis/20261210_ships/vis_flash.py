"""Per frame of your OBS video: count of very bright warm pixels (muzzle flash / tracer head), HUD corners masked.
Writes vis_flash.npz (t = video s, n = bright pixel count)."""
import subprocess, numpy as np, json
VID = r'F:\videos\2026-12-10 21-45-12.mov'; W, H = 480, 270
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', VID, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
mask = np.ones((H, W), bool); mask[:, :90] = False; mask[:, -100:] = False; mask[:25] = False; mask[-40:] = False
out = []
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.int16)
    r, g, bl = f[..., 0], f[..., 1], f[..., 2]
    out.append(int(((r > 200) & (g > 150) & (bl < 170) & (r - bl > 70) & mask).sum()))
n = np.array(out); t = np.arange(len(n)) / 48.0
np.savez('vis_flash.npz', t=t, n=n); print('frames', len(n))
