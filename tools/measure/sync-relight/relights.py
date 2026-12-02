"""Find in-shot lighting changes (relights / time-lapse day<->night) from luma.csv.

Usage:
  python3 -I relights.py <luma.csv> <cuts.json> [--window 0.6] [--delta 15] [--guard 0.12]

luma.csv : t,yavg per frame (written by measure_film.sh)
cuts.json: output of scene_cuts.py (only "cuts" is used)

Inside each shot (ignoring --guard seconds around every hard cut) it slides a --window
second window and marks where mean luma changes by more than --delta (0-255 scale).
Overlapping marks are merged and reported as start-end with luma from->to.
Camera moves toward a bright window or a lamp also change luma, so check each hit on
the contact sheet; a relight is a change of light in the scene, not of framing.
"""
import argparse
import csv
import json

ap = argparse.ArgumentParser()
ap.add_argument("luma")
ap.add_argument("cuts")
ap.add_argument("--window", type=float, default=0.6)
ap.add_argument("--delta", type=float, default=15.0)
ap.add_argument("--guard", type=float, default=0.12)
a = ap.parse_args()

rows = [(float(t), float(y)) for t, y in list(csv.reader(open(a.luma)))[1:]]
cuts = [float(c) for c in json.load(open(a.cuts))["cuts"]]
bounds = [0.0] + cuts + [rows[-1][0] + 1e-3]

hits = []
for s0, s1 in zip(bounds, bounds[1:]):
    seg = [(t, y) for t, y in rows if s0 + a.guard <= t <= s1 - a.guard]
    for i, (t0, y0) in enumerate(seg):
        for t1, y1 in seg[i + 1:]:
            if t1 - t0 > a.window:
                break
            if abs(y1 - y0) >= a.delta:
                hits.append([t0, t1, s0])
                break

merged = []
for t0, t1, shot in hits:
    if merged and merged[-1][2] == shot and t0 <= merged[-1][1]:
        merged[-1][1] = max(merged[-1][1], t1)
    else:
        merged.append([t0, t1, shot])

lookup = dict(rows)
for t0, t1, shot in merged:
    print(f"shot starting {shot:6.2f}s: {t0:6.2f}-{t1:6.2f}s  luma {lookup[t0]:.0f} -> {lookup[t1]:.0f}")
if not merged:
    print("no in-shot luma change above threshold")
