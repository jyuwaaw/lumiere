#!/usr/bin/env python3
"""Contact sheets: one row per shot (first / middle / last frame) + one frame per N seconds.

Usage:
  python -I sheets.py VIDEO CUTS_TXT OUTDIR [--labels labels.txt] [--step 1] [--cols 6]
labels.txt: optional, one short description per shot (line k = shot k).
Outputs OUTDIR/contact_sheet_shots.jpg (split into _p2, _p3... every 25 shots) and
OUTDIR/contact_sheet_1fps.jpg (or _<step>s.jpg). Works for any aspect ratio.
"""
import argparse, json, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

def grab(video, t, w, h, path):
    subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, t):.3f}', '-i', video, '-frames:v', '1', '-vf', f'scale={w}:{h}', '-y', path], check=True)
    return Image.open(path).convert('RGB')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('cuts'); ap.add_argument('outdir')
    ap.add_argument('--labels'); ap.add_argument('--step', type=float, default=1.0); ap.add_argument('--cols', type=int, default=6)
    a = ap.parse_args(); os.makedirs(a.outdir, exist_ok=True)
    pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration',
                                    '-of', 'json', a.video], capture_output=True, text=True, check=True).stdout)
    vw, vh = pr['streams'][0]['width'], pr['streams'][0]['height']; dur = float(pr['format']['duration'])
    cuts = [float(x) for x in open(a.cuts).read().split()]
    B = [0.0] + cuts + [dur]
    labels = [l.strip() for l in open(a.labels)] if a.labels else []
    font, small = ImageFont.truetype(FB, 22), ImageFont.truetype(FR, 18)
    tmp = tempfile.mkdtemp()
    W = 560; H = int(W * vh / vw); pad, lab = 6, 160
    n = len(B) - 1; per = 25
    for page in range((n + per - 1) // per):
        rows = range(page * per, min(n, (page + 1) * per))
        sheet = Image.new('RGB', (lab + 3 * (W + pad), len(rows) * (H + pad)), (40, 40, 40)); d = ImageDraw.Draw(sheet)
        for r, i in enumerate(rows):
            a0, b0 = B[i], B[i + 1]; dd = b0 - a0; e = min(0.12, dd / 4)
            ts = [a0 + e, (a0 + b0) / 2, b0 - e]; y = r * (H + pad)
            d.text((8, y + 8), f'#{i + 1}', font=font, fill=(255, 220, 0))
            d.text((8, y + 40), f'{a0:.2f}-{b0:.2f}s', font=small, fill=(230, 230, 230))
            d.text((8, y + 64), f'{dd:.2f}s', font=small, fill=(230, 230, 230))
            if i < len(labels):
                words, line, yy = labels[i].split(), '', y + 92
                for wd in words:
                    if len(line + ' ' + wd) > 15: d.text((8, yy), line.strip(), font=small, fill=(180, 180, 180)); yy += 22; line = wd
                    else: line += ' ' + wd
                d.text((8, yy), line.strip(), font=small, fill=(180, 180, 180))
            for j, tt in enumerate(ts):
                im = grab(a.video, tt, W, H, f'{tmp}/s.png'); x = lab + j * (W + pad)
                sheet.paste(im, (x, y)); d.rectangle([x, y, x + 80, y + 24], fill=(0, 0, 0)); d.text((x + 5, y + 3), f'{tt:.2f}s', font=small, fill=(255, 220, 0))
        suffix = '' if page == 0 else f'_p{page + 1}'
        sheet.save(os.path.join(a.outdir, f'contact_sheet_shots{suffix}.jpg'), quality=86)
    w2 = 420; h2 = int(w2 * vh / vw); k = int(dur / a.step) + 1; cols = a.cols
    sb = Image.new('RGB', (cols * (w2 + 4), ((k + cols - 1) // cols) * (h2 + 4)), (40, 40, 40)); d2 = ImageDraw.Draw(sb)
    for q in range(k):
        tt = min(q * a.step, dur - 0.05); shot = max(i for i in range(n) if B[i] <= tt) + 1
        im = grab(a.video, tt, w2, h2, f'{tmp}/q.png'); x = (q % cols) * (w2 + 4); y = (q // cols) * (h2 + 4)
        sb.paste(im, (x, y)); d2.rectangle([x, y, x + 150, y + 26], fill=(0, 0, 0)); d2.text((x + 5, y + 3), f'{tt:5.1f}s #{shot}', font=small, fill=(255, 220, 0))
    name = 'contact_sheet_1fps.jpg' if a.step == 1 else f'contact_sheet_{a.step:g}s.jpg'
    sb.save(os.path.join(a.outdir, name), quality=85)
    print('sheets written to', a.outdir)

if __name__ == '__main__':
    main()
