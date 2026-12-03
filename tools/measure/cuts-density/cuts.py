#!/usr/bin/env python3
"""Hard-cut detection by per-frame grey-level difference vs. a local median.

Why not ffmpeg scene>0.3: on dark UI films the scene score of a real cut can be
0.07-0.2, so the usual threshold finds nothing. A cut is a frame whose mean
absolute difference to the previous frame is far above the local median.

Usage:
  python -I cuts.py VIDEO OUTDIR [--ratio 4] [--min-diff 0.6] [--window 31] [--size 192x96]
Outputs (in OUTDIR):
  cuts.txt     one cut time per line (seconds, time of the FIRST frame of the new shot)
  shots.json   shot list + stats (n, ASL, median, min, max) + every candidate with its scores
  diff.npy     [time, diff, luma] per frame, for plotting / re-thresholding
Prints the candidates so you can eyeball false positives (motion blur, flashes,
UI elements flying in) and false negatives (dissolves are NOT detected).
"""
import argparse, json, os, subprocess, sys
import numpy as np
from scipy.ndimage import median_filter

def probe(video):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                          'stream=avg_frame_rate,r_frame_rate:format=duration', '-of', 'json', video],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out); s = j['streams'][0]
    num, den = (s.get('avg_frame_rate') or s['r_frame_rate']).split('/')
    return float(num) / float(den), float(j['format']['duration'])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('outdir')
    ap.add_argument('--ratio', type=float, default=4.0, help='diff / local median must exceed this')
    ap.add_argument('--min-diff', type=float, default=0.6, help='absolute diff floor (0-255 grey levels)')
    ap.add_argument('--window', type=int, default=31, help='local median window in frames')
    ap.add_argument('--size', default='192x96', help='analysis resolution WxH')
    ap.add_argument('--merge', type=float, default=0.1, help='merge candidates closer than this (s); keeps the strongest')
    ap.add_argument('--isolation', type=float, default=2.0,
                    help='a cut is a single-frame spike: diff must exceed this x the larger neighbour diff. '
                         'Multi-frame bursts (UI elements flying in, whip motion) are reported as bursts, not cuts')
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    fps, dur = probe(a.video)
    W, H = map(int, a.size.lower().split('x'))
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.video, '-vf', f'scale={W}:{H},format=gray',
                          '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
    n = len(fr)
    d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
    lum = fr.mean(axis=(1, 2))
    med = median_filter(d, size=a.window, mode='nearest')
    ratio = d / (med + 0.05)
    nb = np.maximum(np.r_[0, d[:-1]], np.r_[d[1:], 0])
    iso = d / (nb + 0.05)
    hit = (d > a.min_diff) & (ratio > a.ratio)
    idx = np.where(hit & (iso > a.isolation))[0]
    bursts = [round((i + 1) / fps, 3) for i in np.where(hit & (iso <= a.isolation))[0]]
    cands = [dict(t=round((i + 1) / fps, 3), frame=int(i + 1), diff=round(float(d[i]), 2),
                  local_median=round(float(med[i]), 2), ratio=round(float(ratio[i]), 1),
                  isolation=round(float(iso[i]), 1), luma_before=round(float(lum[i]), 1), luma_after=round(float(lum[i + 1]), 1)) for i in idx]
    # merge runs of adjacent candidates (e.g. a 3-frame animation burst) -> keep strongest
    cuts, group = [], []
    for c in cands:
        if group and c['t'] - group[-1]['t'] > a.merge:
            cuts.append(max(group, key=lambda x: x['diff'])); group = []
        group.append(c)
    if group: cuts.append(max(group, key=lambda x: x['diff']))
    end = n / fps
    bounds = [0.0] + [c['t'] for c in cuts] + [round(end, 3)]
    shots = [dict(shot=k + 1, start=bounds[k], end=bounds[k + 1], dur=round(bounds[k + 1] - bounds[k], 3))
             for k in range(len(bounds) - 1)]
    durs = np.array([s['dur'] for s in shots])
    stats = dict(fps=round(fps, 3), frames=n, duration=round(end, 3), n_cuts=len(cuts), n_shots=len(shots),
                 asl=round(float(durs.mean()), 3), median=round(float(np.median(durs)), 3),
                 min=round(float(durs.min()), 3), max=round(float(durs.max()), 3))
    with open(os.path.join(a.outdir, 'cuts.txt'), 'w') as f:
        f.write('\n'.join(f"{c['t']:.3f}" for c in cuts) + '\n')
    json.dump(dict(params=vars(a), stats=stats, shots=shots, cuts=cuts, all_candidates=cands, rejected_bursts=bursts),
              open(os.path.join(a.outdir, 'shots.json'), 'w'), indent=1)
    np.save(os.path.join(a.outdir, 'diff.npy'), np.stack([np.arange(1, n) / fps, d, lum[1:]]))
    print(json.dumps(stats))
    for c in cuts:
        print(f"cut t={c['t']:7.3f}s frame={c['frame']:5d} diff={c['diff']:6.2f} med={c['local_median']:5.2f} "
              f"ratio={c['ratio']:6.1f} iso={c['isolation']:6.1f} luma {c['luma_before']:5.1f}->{c['luma_after']:5.1f}")
    if bursts:
        print(f'rejected multi-frame bursts (not cuts; check visually): {bursts}')
    if len(cands) != len(cuts):
        print(f'({len(cands) - len(cuts)} adjacent candidates merged; see shots.json all_candidates)')

if __name__ == '__main__':
    main()
