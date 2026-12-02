"""Composite rendered UI frames onto a screen plate, frame by frame, keeping typing fingers in front.

usage: python3 compose_screen.py SRC.mp4 SS UI_DIR NFRAMES OUT.mp4
         --quad "x,y;x,y;x,y;x,y"        screen corners TL,TR,BR,BL in 1920x1080 coordinates (fit_screen.py)
         [--zone x0,y0,x1,y1]            where fingers can overlap the screen, 1920x1080 coordinates
         [--size 3840x2160] [--fps 25]
         [--skin-rb 18] [--skin-r 70]    skin test: R - B > skin-rb and R > skin-r

UI_DIR holds the frames render.mjs wrote with --alpha at the same size as --size (use --scale 2 for 4K).
The skin matte is a plain colour test, so it only works where nothing else in the zone is skin-coloured;
limit --zone to the part of the screen the hands actually cover.
"""
import argparse
import glob
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("ss", type=float)
    ap.add_argument("ui_dir")
    ap.add_argument("n", type=int)
    ap.add_argument("out")
    ap.add_argument("--quad", required=True)
    ap.add_argument("--zone", default="0,760,1320,1080")
    ap.add_argument("--size", default="3840x2160")
    ap.add_argument("--fps", type=int, default=25)
    ap.add_argument("--skin-rb", type=float, default=18)
    ap.add_argument("--skin-r", type=float, default=70)
    a = ap.parse_args()

    W, H = map(int, a.size.split("x"))
    k = W / 1920
    quad_pts = [tuple(float(v) * k for v in p.split(",")) for p in a.quad.split(";")]
    quad = Image.new("L", (W, H), 0)
    ImageDraw.Draw(quad).polygon(quad_pts, fill=255)
    quad = np.asarray(quad) > 0
    zx0, zy0, zx1, zy1 = (int(float(v) * k) for v in a.zone.split(","))
    zone = np.zeros((H, W), bool)
    zone[zy0:zy1, zx0:zx1] = True

    uis = sorted(glob.glob(f"{a.ui_dir}/*.png"))
    if not uis:
        raise SystemExit(f"no PNG frames in {a.ui_dir}")
    reader = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-ss", str(a.ss), "-i", a.src, "-vf", f"fps={a.fps},scale={W}:{H}",
         "-frames:v", str(a.n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    writer = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(a.fps),
         "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "10", "-pix_fmt", "yuv420p", a.out],
        stdin=subprocess.PIPE)
    done = 0
    for i in range(a.n):
        buf = reader.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
        u = np.asarray(Image.open(uis[min(i, len(uis) - 1)]).convert("RGBA")).astype(np.float32)
        r, b = f[..., 0], f[..., 2]
        skin = (r - b > a.skin_rb) & (r > a.skin_r) & quad & zone
        m = Image.fromarray((skin * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2.5))
        hand = np.asarray(m).astype(np.float32)[..., None] / 255
        alpha = u[..., 3:4] / 255 * (1 - hand)
        comp = f * (1 - alpha) + u[..., :3] * alpha
        writer.stdin.write(comp.clip(0, 255).astype(np.uint8).tobytes())
        done += 1
    writer.stdin.close()
    writer.wait()
    reader.kill()
    print(a.out, done, "frames")


if __name__ == "__main__":
    main()
