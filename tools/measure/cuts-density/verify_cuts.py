#!/usr/bin/env python3
"""Before/after frame pairs for every cut candidate, for eyeball verification.

Usage: python -I verify_cuts.py VIDEO SHOTS_JSON OUT_JPG [--extra 13.9,24.0] [--per-page 24]
Each row: frame before the cut | first frame after the cut | +3 frames, labelled with
time, diff, ratio and isolation. --extra adds arbitrary times (e.g. rejected bursts) for checking.
"""
import argparse, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('shots_json'); ap.add_argument('out')
    ap.add_argument('--extra', default=''); ap.add_argument('--per-page', type=int, default=24)
    a = ap.parse_args()
    S = json.load(open(a.shots_json)); fps = S['stats']['fps']
    pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                    '-of', 'json', a.video], capture_output=True, text=True).stdout)['streams'][0]
    W = 240; H = int(W * pr['height'] / pr['width']) // 2 * 2
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.video, '-vf', f'scale={W}:{H},format=rgb24', '-f', 'rawvideo', '-'],
                         capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    rows = [(c['frame'], f"{c['t']:.3f}s d={c['diff']} r={c['ratio']} iso={c['isolation']}") for c in S['cuts']]
    for x in [v for v in a.extra.split(',') if v.strip()]:
        rows.append((int(round(float(x) * fps)), f'{float(x):.3f}s (extra)'))
    rows.sort()
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
    for p in range(0, len(rows), a.per_page):
        chunk = rows[p:p + a.per_page]; lab = 260
        im = Image.new('RGB', (lab + 3 * (W + 4), len(chunk) * (H + 4)), (40, 40, 40)); d = ImageDraw.Draw(im)
        for r, (f, txt) in enumerate(chunk):
            y = r * (H + 4); d.text((6, y + 6), txt, font=font, fill=(255, 220, 0))
            for j, ff in enumerate([f - 1, f, f + 3]):
                ff = min(max(ff, 0), len(fr) - 1); im.paste(Image.fromarray(fr[ff]), (lab + j * (W + 4), y))
        out = a.out if p == 0 else a.out.replace('.jpg', f'_p{p // a.per_page + 1}.jpg'); im.save(out, quality=85)
        print(out)

if __name__ == '__main__':
    main()
