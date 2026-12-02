"""Find a laptop screen's four corners in a frame of the plate.

Flood-fill the plain screen colour from a point inside the screen, line-fit each edge using only
the clean part of it (away from hands and reflections), and intersect the four lines.
Eyeballed corners were 5-14 px off in our short; that shows once the shot is pushed in.

usage: python3 fit_screen.py FRAME.png CX CY [--rgb R G B] [--tol 30]
                             [--left 0 0.55] [--right 0.45 1] [--top 0 0.35] [--bottom 0.5 1]
  CX CY     a pixel inside the screen
  --rgb     the screen colour (default: the mean of a 40 px square around CX CY)
  --tol     colour distance that still counts as screen
  --left etc.  which fraction of each edge to fit (0 = top/left end, 1 = bottom/right end).
               Pick the stretches no finger, cable or highlight touches on your plate.

Prints the corners (TL, TR, BR, BL) and writes FRAME-quad.png with the fitted quad drawn on it.
Run it on a frame extracted at 1920x1080 so the corners are in scenes.html coordinates, and run it on
the first and last frame of the plate: if they differ, the screen drifts and needs tracking.
"""
import argparse
from collections import deque

import numpy as np
from PIL import Image, ImageDraw


def fit_line(pts):
    """Least-squares v = a*u + b, dropping outliers over a few rounds."""
    p = np.array(pts, float)
    for _ in range(5):
        A = np.c_[p[:, 0], np.ones(len(p))]
        sol, *_ = np.linalg.lstsq(A, p[:, 1], rcond=None)
        r = np.abs(A @ sol - p[:, 1])
        p = p[r < max(1.5, np.percentile(r, 75))]
    return sol


def flood(mask, cy, cx):
    H, W = mask.shape
    lab = np.zeros_like(mask)
    q = deque([(cy, cx)])
    lab[cy, cx] = True
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            Y, X = y + dy, x + dx
            if 0 <= Y < H and 0 <= X < W and mask[Y, X] and not lab[Y, X]:
                lab[Y, X] = True
                q.append((Y, X))
    return lab


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frame")
    ap.add_argument("cx", type=int)
    ap.add_argument("cy", type=int)
    ap.add_argument("--rgb", type=float, nargs=3)
    ap.add_argument("--tol", type=float, default=30)
    ap.add_argument("--left", type=float, nargs=2, default=[0, 0.55])
    ap.add_argument("--right", type=float, nargs=2, default=[0.45, 1])
    ap.add_argument("--top", type=float, nargs=2, default=[0, 0.35])
    ap.add_argument("--bottom", type=float, nargs=2, default=[0.5, 1])
    a = ap.parse_args()

    im = np.asarray(Image.open(a.frame).convert("RGB")).astype(float)
    cx, cy = a.cx, a.cy
    c = np.array(a.rgb) if a.rgb else im[cy - 20:cy + 20, cx - 20:cx + 20].reshape(-1, 3).mean(0)
    lab = flood(np.sqrt(((im - c) ** 2).sum(2)) < a.tol, cy, cx)

    ys, xs = np.nonzero(lab)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    span = lambda lo, hi, f: range(int(lo + 20 + f[0] * (hi - lo - 40)), int(lo + 20 + f[1] * (hi - lo - 40)), 2)
    nz = lambda v: np.nonzero(v)[0]
    left = [(y, nz(lab[y]).min()) for y in span(y0, y1, a.left) if lab[y].any()]
    right = [(y, nz(lab[y]).max()) for y in span(y0, y1, a.right) if lab[y].any()]
    top = [(x, nz(lab[:, x]).min()) for x in span(x0, x1, a.top) if lab[:, x].any()]
    bot = [(x, nz(lab[:, x]).max()) for x in span(x0, x1, a.bottom) if lab[:, x].any()]
    L, R, T, B = fit_line(left), fit_line(right), fit_line(top), fit_line(bot)  # L, R: x = a*y + b; T, B: y = a*x + b

    def cross(v, h):
        a1, b1 = v
        a2, b2 = h
        y = (a2 * b1 + b2) / (1 - a1 * a2)
        return a1 * y + b1, y

    pts = [cross(L, T), cross(R, T), cross(R, B), cross(L, B)]
    print("corners (TL, TR, BR, BL):", [(round(float(x), 1), round(float(y), 1)) for x, y in pts])
    print("quad=" + ";".join(f"{x:.1f},{y:.1f}" for x, y in pts))
    img = Image.open(a.frame).convert("RGB")
    ImageDraw.Draw(img).line([*pts, pts[0]], fill=(255, 0, 255), width=3)
    img.save(a.frame.rsplit(".", 1)[0] + "-quad.png")


if __name__ == "__main__":
    main()
