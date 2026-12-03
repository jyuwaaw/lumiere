"""Compare picture cuts with music-stem onsets and VO word timings.

Usage:
  python -I cut_sync.py <music_stem.wav> <words.json> --cuts <cuts.json> [--json out.json]

<music_stem.wav>  music + SFX without voice (Demucs `no_vocals.wav`)
<words.json>      list of {"start": s, "end": s, "text": "..."}: the `segments` array of
                  media__transcribe with timestamps=true
<cuts.json>       output of scene_cuts.py, or any JSON with
                  "cuts": [t, ...] and optional "soft": [{"t": s, "label": "..."}, ...]

For every hard cut it reports the nearest music onset within +-120 ms (offset and
percentile of onset strength), the low-band (30-150 Hz) flux peak within +-80 ms, and
which VO word is being spoken at the cut. It then compares the number of cuts that land on
a strong (>=90th percentile) onset against random times, so a beat-synced edit shows up
as clearly above chance.
"""
import argparse
import json

import librosa
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("music")
ap.add_argument("words")
ap.add_argument("--cuts", required=True)
ap.add_argument("--json", help="write the results here as JSON")
ap.add_argument("--tol", type=float, default=0.12, help="onset search window for cuts (s)")
a = ap.parse_args()

cj = json.load(open(a.cuts))
CUTS = [float(t) for t in cj["cuts"]]
SOFT = [(s.get("label", "soft"), float(s["t"])) for s in cj.get("soft", [])]

y, sr = librosa.load(a.music, sr=22050, mono=True)
hop = 128
env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
times = librosa.times_like(env, sr=sr, hop_length=hop)
on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop, units="frames")
on_t = times[on]
on_s = env[on]


def pct(v):
    return float((env < v).mean() * 100)


S = np.abs(librosa.stft(y, n_fft=2048, hop_length=hop))
freqs = librosa.fft_frequencies(sr=sr, n_fft=2048)
low = librosa.amplitude_to_db(S[(freqs >= 30) & (freqs <= 150)].sum(axis=0), ref=np.max)
lowflux = np.maximum(0, np.diff(low, prepend=low[0]))

words = json.load(open(a.words))


def nearest_onset(t, tol):
    if len(on_t) == 0:
        return None, None
    d = np.abs(on_t - t)
    i = int(np.argmin(d))
    if d[i] <= tol:
        return round(float(on_t[i] - t), 3), round(pct(on_s[i]), 1)
    return None, None


def word_at(t):
    for w in words:
        if w["start"] - 0.06 <= t <= w["end"] + 0.06:
            return w["text"]
    prev = [w for w in words if w["end"] < t]
    nxt = [w for w in words if w["start"] > t]
    p = prev[-1] if prev else None
    n = nxt[0] if nxt else None
    ps = f"after '{p['text']}' +{t - p['end']:.2f}s" if p else "before VO starts"
    ns = f"before '{n['text']}' -{n['start'] - t:.2f}s" if n else "after VO ends"
    return f"(gap: {ps}, {ns})"


out = {"cuts": [], "soft": []}
print("cut_t | onset_offset_s | onset_pctile | lowband_flux_max(+-80ms) | VO at cut")
hits = 0
for c in CUTS:
    off, p = nearest_onset(c, a.tol)
    m = (times >= c - 0.08) & (times <= c + 0.08)
    lf = float(lowflux[m].max()) if m.any() else 0.0
    if p is not None and p >= 90:
        hits += 1
    vo = word_at(c)
    out["cuts"].append({"t": c, "onset_offset": off, "onset_pctile": p, "lowband_flux": round(lf, 1), "vo": vo})
    print(f"{c:6.2f} | {off} | {p} | {lf:.1f} | {vo}")

rng = np.random.default_rng(0)
dur = len(y) / sr
rand = rng.uniform(1, max(1.5, dur - 1), 2000)
base = sum(1 for r in rand if (lambda o: o[1] is not None and o[1] >= 90)(nearest_onset(r, a.tol)))
expected = base / len(rand) * len(CUTS)
print(f"cuts with a >=90th-percentile music onset within +-{int(a.tol * 1000)}ms: {hits}/{len(CUTS)}")
print(f"baseline (random times): {expected:.1f}/{len(CUTS)} expected by chance")
out["summary"] = {"cuts": len(CUTS), "on_strong_onset": hits, "expected_by_chance": round(expected, 2)}

if SOFT:
    print()
for label, v in SOFT:
    off, p = nearest_onset(v, 0.2)
    vo = word_at(v)
    out["soft"].append({"label": label, "t": v, "onset_offset": off, "onset_pctile": p, "vo": vo})
    print(f"soft {label:28s} {v:6.2f} onset_off={off} pct={p} VO={vo}")

order = np.argsort(on_s)[::-1][:18]
strongest = sorted([(round(float(on_t[i]), 2), round(pct(on_s[i]), 1)) for i in order])
out["strongest_music_onsets"] = strongest
print("\nstrongest music-stem onsets:", strongest)

if a.json:
    json.dump(out, open(a.json, "w"), indent=1, ensure_ascii=False)
