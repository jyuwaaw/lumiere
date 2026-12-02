"""Comb-filter BPM scan on a music stem within a time window.

Usage: python -I bpm_comb.py <wav> <t0> <t1>
Scans 70-180 BPM in 0.5 BPM steps; for each tempo it finds the best phase of a beat grid
over the onset envelope of <wav> between t0 and t1 (seconds) and prints the 12 best
(score, bpm, first-beat-time). Run it on the music stem, not on the full mix.
"""
import sys

import librosa
import numpy as np

path, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
y, sr = librosa.load(path, sr=22050, mono=True, offset=t0, duration=t1 - t0)
hop = 128
env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
env = (env - env.mean()) / (env.std() + 1e-9)
fps = sr / hop
res = []
for bpm in np.arange(70, 180.01, 0.5):
    period = 60.0 / bpm * fps
    best = (-1e9, 0)
    for ph in np.arange(0, period, 1.0):
        idx = np.round(np.arange(ph, len(env), period)).astype(int)
        idx = idx[idx < len(env)]
        # tolerate +-1 frame
        v = np.mean(np.maximum.reduce([env[np.clip(idx + d, 0, len(env) - 1)] for d in (-1, 0, 1)]))
        if v > best[0]:
            best = (v, ph)
    res.append((round(float(best[0]), 3), float(bpm), round(float(t0 + best[1] / fps), 3)))
res.sort(reverse=True)
print(f"window {t0}-{t1}s top candidates (score in std units, bpm, first-beat-time):")
for r in res[:12]:
    print(r)
# Reading the score: the onset envelope is z-scored, so the score is how many standard
# deviations the onsets on that grid stand above average. A real groove gives one clear
# winner (plus its x2 / x0.5 relatives) well above ~1.5; a flat list of scores around 1
# means there is no stable beat grid.
