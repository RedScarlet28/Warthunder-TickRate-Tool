"""Frame-to-frame motion (mean abs difference, small grey frames) for each video, with each frame's real timestamp.
Writes motion_<name>.npz (t = video seconds from the frame's pts, m = motion)."""
import os, subprocess, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
BIN = r'C:\Users\Vault\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin'
VID = {'me': r'F:\videos\2026-12-10 21-45-12.mov',
       'salty': os.path.join(HERE, '..', '..', 'data', '20261210', 'video', 'salty_20261210_214726.mp4')}
W, H = 192, 108
for name, path in VID.items():
    outp = os.path.join(HERE, f'motion_{name}.npz')
    if os.path.exists(outp): continue
    pts = subprocess.run([os.path.join(BIN, 'ffprobe.exe'), '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'frame=pts_time',
                          '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.split()
    pts = np.array([float(x.strip(',')) for x in pts if x.strip(',')])
    raw = subprocess.run([os.path.join(BIN, 'ffmpeg.exe'), '-v', 'error', '-i', path, '-fps_mode', 'passthrough',
                          '-vf', f'scale={W}:{H},format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.int16)
    n = min(len(fr), len(pts))
    m = np.r_[0, np.abs(np.diff(fr[:n], axis=0)).mean((1, 2))]
    np.savez(outp, t=pts[:n], m=m)
    print(name, 'frames', n, 'pts frames', len(pts), 'dt median ms', np.median(np.diff(pts)) * 1000, 'dt p1/p99', np.percentile(np.diff(pts), [1, 99]) * 1000)
