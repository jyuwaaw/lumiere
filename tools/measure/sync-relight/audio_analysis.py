"""Beat / onset / energy analysis for a film's audio.

Usage: python -I audio_analysis.py <audio.wav> <out.json>
"""
import json
import sys

import librosa
import numpy as np

path, out_path = sys.argv[1], sys.argv[2]
y, sr = librosa.load(path, sr=22050, mono=True)
dur = len(y) / sr
hop = 256

# Harmonic / percussive split so the VO (mostly harmonic) disturbs beat tracking less
y_h, y_p = librosa.effects.hpss(y, margin=2.0)

onset_env = librosa.onset.onset_strength(y=y_p, sr=sr, hop_length=hop)
tempo_global, beats = librosa.beat.beat_track(onset_envelope=onset_env, sr=sr, hop_length=hop, units="time")
# tempogram-based candidates
tg = librosa.feature.tempogram(onset_envelope=onset_env, sr=sr, hop_length=hop)
ac_global = np.mean(tg, axis=1)
bpms = librosa.tempo_frequencies(tg.shape[0], hop_length=hop, sr=sr)
cand = sorted(
    [(float(bpms[i]), float(ac_global[i])) for i in range(1, len(bpms)) if 60 <= bpms[i] <= 200],
    key=lambda x: -x[1],
)[:8]

# Dynamic tempo per window
dyn = librosa.feature.tempo(onset_envelope=onset_env, sr=sr, hop_length=hop, aggregate=None)
times = librosa.times_like(onset_env, sr=sr, hop_length=hop)
dyn_samples = {f"{t:.0f}": float(dyn[np.argmin(np.abs(times - t))]) for t in range(0, int(dur) + 1, 2)}

# Onsets on percussive part (strong ones)
onsets = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr, hop_length=hop, units="time", backtrack=False)
strengths = [float(onset_env[np.argmin(np.abs(times - t))]) for t in onsets]
thr = float(np.percentile(onset_env, 90))
strong = [(round(float(t), 3), round(s, 2)) for t, s in zip(onsets, strengths) if s >= thr]

# Low band (sub/kick) energy envelope from STFT 30-150 Hz
S = np.abs(librosa.stft(y, n_fft=2048, hop_length=hop))
freqs = librosa.fft_frequencies(sr=sr, n_fft=2048)
low = S[(freqs >= 30) & (freqs <= 150)].sum(axis=0)
low_db = librosa.amplitude_to_db(low, ref=np.max)
low_flux = np.maximum(0, np.diff(low_db, prepend=low_db[0]))
low_peaks = librosa.util.peak_pick(low_flux, pre_max=8, post_max=8, pre_avg=20, post_avg=20, delta=4.0, wait=20)
low_hits = [(round(float(times[i]), 3), round(float(low_flux[i]), 1)) for i in low_peaks]

# High band (>6 kHz) flux = whooshes / clicks / hats
high = S[freqs >= 6000].sum(axis=0)
high_db = librosa.amplitude_to_db(high, ref=np.max)
high_flux = np.maximum(0, np.diff(high_db, prepend=high_db[0]))
high_peaks = librosa.util.peak_pick(high_flux, pre_max=8, post_max=8, pre_avg=20, post_avg=20, delta=6.0, wait=20)
high_hits = [(round(float(times[i]), 3), round(float(high_flux[i]), 1)) for i in high_peaks]

# RMS per 0.5 s of full mix, harmonic, percussive, and low band
def env(sig):
    r = librosa.feature.rms(y=sig, frame_length=2048, hop_length=hop)[0]
    t = librosa.times_like(r, sr=sr, hop_length=hop)
    out = []
    for a in np.arange(0, dur, 0.5):
        m = (t >= a) & (t < a + 0.5)
        out.append(round(float(20 * np.log10(np.mean(r[m]) + 1e-9)), 1))
    return out

low_env = []
for a in np.arange(0, dur, 0.5):
    m = (times >= a) & (times < a + 0.5)
    low_env.append(round(float(np.mean(low_db[m])), 1))

# spectral centroid per 0.5 s (brightness)
cent = librosa.feature.spectral_centroid(y=y_h, sr=sr, hop_length=hop)[0]
cent_env = []
for a in np.arange(0, dur, 0.5):
    m = (times >= a) & (times < a + 0.5)
    cent_env.append(int(np.mean(cent[m[: len(cent)]])))

# Chroma -> rough key estimate on harmonic part
chroma = librosa.feature.chroma_cqt(y=y_h, sr=sr)
prof = chroma.mean(axis=1)
names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
major = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
minor = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
scores = []
for i in range(12):
    scores.append((float(np.corrcoef(np.roll(major, i), prof)[0, 1]), names[i] + " major"))
    scores.append((float(np.corrcoef(np.roll(minor, i), prof)[0, 1]), names[i] + " minor"))
scores.sort(reverse=True)

res = {
    "duration": dur,
    "beat_track_tempo": float(np.atleast_1d(tempo_global)[0]),
    "beats": [round(float(b), 3) for b in beats],
    "tempogram_candidates": cand,
    "dynamic_tempo_every_2s": dyn_samples,
    "strong_percussive_onsets": strong,
    "low_band_hits": low_hits,
    "high_band_hits": high_hits,
    "rms_db_full_per_0.5s": env(y),
    "rms_db_harm_per_0.5s": env(y_h),
    "rms_db_perc_per_0.5s": env(y_p),
    "low_band_db_per_0.5s": low_env,
    "centroid_harm_per_0.5s": cent_env,
    "key_candidates": scores[:4],
    "chroma_profile": {n: round(float(v), 3) for n, v in zip(names, prof)},
}
json.dump(res, open(out_path, "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ("beats",)}, indent=None)[:6000])
print("beats:", res["beats"])
