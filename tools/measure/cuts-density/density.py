#!/usr/bin/env python3
"""Visual information-density curve, brightness and colour per second and per shot.

Density proxy = % of pixels whose Sobel gradient magnitude > 60 (text, lines, hard
edges). It tracks "how much is on screen", not legibility.

Usage:
  python -I density.py VIDEO OUTDIR [--cuts cuts.txt] [--fps 4]
Outputs OUTDIR/density.json; prints a per-second sparkline and per-shot table
(edge %, mean luma 0-255, mean RGB hex, max luma).
"""
import argparse, json, os, subprocess
import numpy as np
from scipy import ndimage as nd

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('outdir'); ap.add_argument('--cuts'); ap.add_argument('--fps', type=float, default=4)
    a = ap.parse_args(); os.makedirs(a.outdir, exist_ok=True)
    W = 640
    wh = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                         '-of', 'csv=p=0', a.video], capture_output=True, text=True, check=True).stdout.strip().split(',')
    H = int(round(W * int(wh[1]) / int(wh[0]) / 2) * 2)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.video, '-vf', f'fps={a.fps},scale={W}:{H},format=rgb24',
                          '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    rgb = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32)
    grey = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    edge = np.array([(np.hypot(nd.sobel(g, 0), nd.sobel(g, 1)) > 60).mean() * 100 for g in grey])
    luma = grey.mean(axis=(1, 2)); lmax = grey.max(axis=(1, 2)); mrgb = rgb.mean(axis=(1, 2))
    t = np.arange(len(grey)) / a.fps; dur = len(grey) / a.fps
    sec = [dict(s=s, edge=round(float(edge[(t >= s) & (t < s + 1)].mean()), 2), luma=round(float(luma[(t >= s) & (t < s + 1)].mean()), 1))
           for s in range(int(np.ceil(dur))) if ((t >= s) & (t < s + 1)).any()]
    cuts = [float(x) for x in open(a.cuts).read().split()] if a.cuts else []
    B = [0.0] + cuts + [dur]
    shots = []
    for i in range(len(B) - 1):
        m = (t >= B[i]) & (t < B[i + 1])
        if not m.any():  # shot shorter than the sampling step: take nearest sample
            m = np.zeros_like(t, bool); m[min(len(t) - 1, int(round(B[i] * a.fps)))] = True
        c = mrgb[m].mean(0)
        shots.append(dict(shot=i + 1, start=round(B[i], 3), end=round(B[i + 1], 3), edge=round(float(edge[m].mean()), 2),
                          edge_max=round(float(edge[m].max()), 2), luma=round(float(luma[m].mean()), 1),
                          luma_max=round(float(lmax[m].max()), 1), rgb_hex='#%02x%02x%02x' % tuple(int(v) for v in c)))
    json.dump(dict(per_second=sec, per_shot=shots), open(os.path.join(a.outdir, 'density.json'), 'w'), indent=1)
    bars = ' ▁▂▃▄▅▆▇█'; mx = max(x['edge'] for x in sec) or 1
    print('edge density per second:'); print(''.join(bars[min(8, int(x['edge'] / mx * 8.99))] for x in sec))
    mxl = max(x['luma'] for x in sec) or 1
    print('mean luma per second:'); print(''.join(bars[min(8, int(x['luma'] / mxl * 8.99))] for x in sec))
    for s in shots:
        print(f"shot {s['shot']:3d} {s['start']:7.2f}-{s['end']:7.2f}  edge {s['edge']:5.2f}% (max {s['edge_max']:5.2f})  "
              f"luma {s['luma']:6.1f} (max {s['luma_max']:5.1f})  {s['rgb_hex']}")

if __name__ == '__main__':
    main()
