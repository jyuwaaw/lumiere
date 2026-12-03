"""Detect hard cuts and soft seams from ffmpeg scene scores.

Usage:
  python3 -I scene_cuts.py <video> <out_cuts.json> [--hard 0.2] [--soft 0.08] [--merge 0.2]

Needs only ffmpeg/ffprobe on PATH and the Python standard library.

Output JSON:
  {
    "video": ..., "fps": 25.0, "duration": 30.0,
    "thresholds": {"hard": 0.2, "soft": 0.08},
    "cuts":  [3.16, 4.32, ...],                 # hard cuts (first frame of the new shot)
    "soft":  [{"t": 8.08, "score": 0.092, "label": "soft seam"}, ...],
    "shots": [{"n": 1, "start": 0.0, "end": 3.16, "dur": 3.16}, ...],
    "stats": {"shots": 16, "asl": 1.875, "median": 1.7, "min": 0.52, "max": 3.76}
  }

The thresholds are a starting point. Always check the cut list against a frame sheet:
a whip pan or a flash can score above the hard threshold, and a slow cross-dissolve
or an in-shot relight can stay below the soft one.
"""
import argparse
import json
import re
import statistics
import subprocess
import sys


def probe(video):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=r_frame_rate:format=duration", "-of", "json", video],
        check=True, capture_output=True, text=True).stdout
    d = json.loads(out)
    num, den = d["streams"][0]["r_frame_rate"].split("/")
    return float(num) / float(den), float(d["format"]["duration"])


def scene_scores(video):
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-v", "error", "-i", video, "-an", "-vf",
         "select='gte(scene,0)',metadata=print:key=lavfi.scene_score:file=-", "-f", "null", "-"],
        check=True, capture_output=True, text=True)
    rows, t = [], None
    for line in proc.stdout.splitlines():
        m = re.search(r"pts_time:([\d.]+)", line)
        if m:
            t = float(m.group(1))
        m = re.search(r"scene_score=([\d.]+)", line)
        if m and t is not None:
            rows.append((t, float(m.group(1))))
    return rows


def merge_peaks(rows, lo, hi, gap):
    """Keep local peaks with lo <= score < hi, merging peaks closer than `gap` seconds."""
    picked = []
    for t, s in rows:
        if t < 0.1 or not (lo <= s < hi):
            continue
        if picked and t - picked[-1][0] < gap:
            if s > picked[-1][1]:
                picked[-1] = (t, s)
            continue
        picked.append((t, s))
    return picked


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("out")
    ap.add_argument("--hard", type=float, default=0.2, help="scene score for a hard cut")
    ap.add_argument("--soft", type=float, default=0.08, help="scene score for a soft seam candidate")
    ap.add_argument("--merge", type=float, default=0.2, help="merge peaks closer than this (s)")
    a = ap.parse_args()

    fps, dur = probe(a.video)
    rows = scene_scores(a.video)
    hard = merge_peaks(rows, a.hard, 9.0, a.merge)
    soft = merge_peaks(rows, a.soft, a.hard, a.merge)
    cuts = [round(t, 3) for t, _ in hard]
    bounds = [0.0] + cuts + [round(dur, 3)]
    shots = [{"n": i + 1, "start": bounds[i], "end": bounds[i + 1],
              "dur": round(bounds[i + 1] - bounds[i], 3)} for i in range(len(bounds) - 1)]
    durs = [s["dur"] for s in shots]
    res = {
        "video": a.video, "fps": fps, "duration": dur,
        "thresholds": {"hard": a.hard, "soft": a.soft},
        "cuts": cuts,
        "soft": [{"t": round(t, 3), "score": round(s, 3), "label": "soft seam"} for t, s in soft],
        "shots": shots,
        "stats": {"shots": len(shots), "asl": round(statistics.mean(durs), 3),
                  "median": round(statistics.median(durs), 3),
                  "min": min(durs), "max": max(durs)},
    }
    json.dump(res, open(a.out, "w"), indent=1)
    print(json.dumps(res["stats"]))
    print("cuts:", cuts)
    print("soft:", [(x["t"], x["score"]) for x in res["soft"]])


if __name__ == "__main__":
    sys.exit(main())
