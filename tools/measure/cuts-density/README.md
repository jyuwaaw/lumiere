# Film measuring tools: cuts and density (cuts-density)

**English** | [中文](README.zh.md)

Measuring scripts written while breaking down Introducing Linear Agent, since turned into general tools. They have two uses:

1. Measure a reference film: the real cuts, shot lengths, loudness, whether there is a beat, whether cuts line up with the sound, information density, brightness and colour.
2. **Acceptance of a finished film**: run the same measurements on a film we made ourselves and check it, item by item, against the template's hard constraints (shot length, when the logo appears, loudness, whether cuts land on the beat, and so on).

Every number is measured, and every threshold is written into the output, so a reviewer can disagree with a threshold.

- Validated on two films:
  - Introducing Linear Agent (60 fps, dark UI, no voiceover): found 9 cuts, matching a frame-by-frame check by hand.
  - Raycast Focus (23.976 fps, fast-cut live action): 41 candidates detected; a check by hand removed 3 false positives, leaving 38 cuts.

## Requirements

- `ffmpeg` / `ffprobe` (tested with 7.1.5)
- Python 3.11+, with numpy, scipy, librosa, matplotlib, pillow and soundfile (tested with numpy 2.5.5, scipy 1.18.1, librosa 1.0.1, matplotlib 3.11.2, pillow 13.0.0, Python 3.13)
- The DejaVu fonts (shipped with Debian in `/usr/share/fonts/truetype/dejavu/`), for the text on the contact sheets

```bash
uv venv .venv && uv pip install --python .venv/bin/python numpy scipy librosa soundfile pillow matplotlib
export PY=$PWD/.venv/bin/python
```

Media files are untrusted input, so every script runs under `python -I`; `run_all.sh` already does this. Keep media and output directories out of the scripts directory.

## Recommended workflow (two passes)

```bash
# Pass 1: run everything automatically
PY=$PY bash run_all.sh master.mp4 out/            # audio is taken from the video by default; a separate audio track can be the 3rd argument

# Check the cuts by hand: look at out/verify_cuts*.jpg; each row is "frame before the cut | first frame after the cut | +3 frames"
# Delete false positives from out/cuts.txt (and add any missed cuts by hand), one time in seconds per line

# Pass 2: reuse the edited cuts.txt and recompute audio alignment, density, contact sheets and the summary
SKIP_CUTS=1 EVENTS=events.txt LABELS=labels.txt PY=$PY bash run_all.sh master.mp4 out/
```

- `events.txt` (optional): one "seconds description" per line, for example `36.286 first frame of the product window`. Used to check whether a visual event has a sound on it.
- `labels.txt` (optional): one shot description per line, written onto the contact sheet.
- The final summary is in `out/measured_auto.md`.

## Each script: input, output, usage

### `cuts.py`: hard-cut detection

```bash
$PY -I cuts.py VIDEO OUTDIR [--ratio 4] [--min-diff 0.6] [--window 31] [--isolation 2] [--size 192x96] [--merge 0.1]
```

- **Input**: a video file in any container, treated as constant frame rate.
- **Output**:
  - `cuts.txt`: one cut per line, in seconds, at the time of the first frame of the new shot.
  - `shots.json`: the shot list; stats (number of shots, average shot length, median, shortest, longest); diff / ratio / isolation for every candidate; and the rejected "multi-frame changes".
  - `diff.npy`: [time, difference, luma] for every frame.
- **How it works**: the per-frame grey-level difference divided by the median over the surrounding 31 frames must be > 4, **and** it must be an isolated single-frame spike (more than 2× the larger of its two neighbours). A large change over several consecutive frames (UI flying in, a whip pan, bubbles floating up) is recorded as a burst, not a cut.
- **Why not `ffmpeg select='gt(scene,0.3)'`**: on a dark-UI film the scene score of a real cut is only 0.07–0.2. A threshold of 0.3 finds no cuts at all on the Linear film.
- **Known false positives** (seen on Raycast): a light in the frame suddenly coming on, text appearing within one frame, a launcher's result list refreshing in one frame. That is why every run must go through `verify_cuts.py`.
- **Not detected**: dissolves, fades and wipes. Check those on the contact sheet.

### `verify_cuts.py`: cut verification sheet

```bash
$PY -I verify_cuts.py VIDEO OUTDIR/shots.json OUT.jpg [--extra 13.9,24.0] [--per-page 24]
```

- **Output**: one row per candidate: the frame before the cut, the first frame after it, and +3 frames, labelled with diff / ratio / isolation. More than one page is split automatically into `_p2`, `_p3`.
- `--extra` adds any time points you like (for example the rejected bursts), to confirm they really are not cuts.

### `audio_measure.py`: loudness, beat, onsets, silences, harmony, cut-to-sound alignment

```bash
$PY -I audio_measure.py AUDIO OUTDIR [--cuts cuts.txt] [--events events.txt]
```

- **Input**: any audio or video ffmpeg can read; it is decoded with ffmpeg internally. librosa / soundfile cannot read webm or mp4, so do not feed those to librosa directly.
- **Output**: `audio.json` and `audio_analysis.png` (spectrogram + onsets + per-band onsets + RMS; red lines are cuts).
- What the output contains:
  - `loudness`: integrated loudness (LUFS), LRA and true peak (dBTP) from ffmpeg's ebur128. Note: opus/aac downloaded from YouTube can decode with a true peak > 0; that comes from the encoding and does not mean the master clips.
  - `tempo`:
    - `librosa_beat_track_bpm`: **it always returns a number**, even for a film with no beat. On the Linear film it reports 140 BPM, which is actually locked onto the typing sounds. **Never quote it on its own.**
    - `pulse_ac_peak_*`: the autocorrelation peak of the onset envelope, in two bands: the percussive component and < 150 Hz.
    - `windows_5s`: periodicity in each 5-second window.
    - `verdict`: the rule is that a 5 s window "has a pulse" if its autocorrelation peak at the global tempo (allowing ±6% and double/half time) is ≥ 0.3; **sustained beat** if ≥ 50% of windows have a pulse; **local pulse only** if fewer than half do, in which case look at which windows they are (typing or a clock ticking are the usual causes); **no beat** if none do.
  - `grid`: if there is a pulse, a periodic grid (beat or pendulum) is fitted over the pulsed span, and each cut in that span gets its offset from the grid, together with **the value expected by chance**.
  - `onsets`: three kinds of onset times: the percussive component, < 150 Hz (boom / drum) and > 2 kHz (click / typing / tick).
  - `rms_db_per_s`, `band_db_per_s`: level per second and energy in five bands.
  - `silences`: stretches below max(−60 dBFS, median level − 35 dB) lasting ≥ 0.25 s. Only true silence shows up here; tell "quiet" and "silent" apart.
  - `harmony`: chroma means, the 4 strongest pitch classes in each segment (segmented by the cuts), and harmonic change points. The chroma of an ambient pad is only an estimate.
  - `cut_alignment` and `cut_alignment_chance`: for each cut, the offset (ms) to the nearest onset and the nearest beat, and the level jump across ±100 ms around the cut; plus the **chance expectation**: with the same number of onsets, how many randomly placed cuts would also "line up". **Only alignment clearly above the chance expectation counts as deliberate cutting on the sound.** The denser the sound effects, the higher the chance expectation: on the Raycast film, about 9.7 of 38 random cuts would land within ±50 ms of an onset.
  - `event_alignment`: the nearest onset and level jump for each event in `--events`.

### `density.py`: information density, brightness, colour

```bash
$PY -I density.py VIDEO OUTDIR [--cuts cuts.txt] [--fps 4]
```

- **Output**: `density.json`:
  - Per second: the share of strong-edge pixels (Sobel > 60; it measures how dense the text and lines are, **not legibility**) and mean luma (0–255).
  - Per shot: the mean and maximum share of strong-edge pixels, mean and maximum luma (0–255), and mean RGB (as a hex colour).
- The terminal shows per-second sparklines of density and brightness, and a per-shot table.

### `sheets.py`: contact sheets

```bash
$PY -I sheets.py VIDEO cuts.txt OUTDIR [--labels labels.txt] [--step 1] [--cols 6]
```

- **Output**:
  - `contact_sheet_shots.jpg`: one row per shot, with the first / middle / last frame; more than 25 shots are split automatically into `_p2`…
  - `contact_sheet_1fps.jpg`: one frame per second, labelled with the shot number; `--step 0.5` writes `contact_sheet_0.5s.jpg` instead.
- Works with any aspect ratio (2:1, 4:3, 9:16).

### `summarize.py`: summary as Markdown

```bash
$PY -I summarize.py OUTDIR > OUTDIR/measured_auto.md
```

- Reads `shots.json`, `audio.json`, `density.json` and `cuts.txt`. **`cuts.txt` is the source of truth**: if it was edited by hand, the stats are recomputed from `cuts.txt`, and the cuts removed and added are listed.
- It prints only measured values and the rules behind each verdict, with no narrative interpretation.

### `run_all.sh`: run everything in one go

```bash
PY=$PY bash run_all.sh VIDEO OUTDIR [AUDIO]
SKIP_CUTS=1 EVENTS=events.txt LABELS=labels.txt PY=$PY bash run_all.sh VIDEO OUTDIR [AUDIO]
```

Runs cuts → verify_cuts → audio_measure → density → sheets → summarize, in that order. `SKIP_CUTS=1` skips the first two steps and reuses the existing `cuts.txt`.

## Reference readings (to calibrate your own judgement)

| Metric | Introducing Linear Agent | Raycast Focus |
|---|---|---|
| Frame size / frame rate | 3840×1920 (2:1) / 60 | 1920×1440 (4:3) / 23.976 |
| Shots / average shot length / median | 10 / 5.49 s / 5.32 s | 39 / 1.30 s / 1.00 s |
| Shortest / longest shot | 3.05 / 8.20 s | 0.17 / 5.13 s |
| Integrated loudness / true peak / LRA | −28.9 LUFS / −5.3 dBTP / 11.3 LU | −14.6 LUFS / +0.5 dBTP (opus) / 17.9 LU |
| Beat verdict | local pulse only (typing at 5–10 s); the music has no beat | local pulse only (a 60 BPM clock tick at 4–29 s); the music has no beat |
| Cuts within ±50 ms of an onset (measured / chance) | 0/9 (≈1.8) | 14/38 (≈9.7) |
| Cuts within ±1 frame of the grid (measured / chance) | the grid appears only at 5–9.5 s, with no cuts in it | 3/18 (≈1.5) |

## Example acceptance checklist: hard constraint → which number to read

- "Each shot ≤ X s / average shot length Y s": the stats in the first section of `measured_auto.md` and the shot table.
- "The logo appears only in the last N s": put the logo's first frame in `events.txt`, then look at the time of the last cut.
- "Cuts land on the beat": the measured value and chance expectation in `grid`; when the music has a beat, also the beat offsets in `cut_alignment`.
- "There is a sound accent when the product appears": put that frame in `events.txt` and read the onset offset (≤ 50 ms) and level jump (≥ 6 dB) in `event_alignment`.
- "Loudness": `loudness`. Measure **the master file we exported ourselves**, not the version a platform has transcoded.
- "X s of silence / a fade-out at the end": `silences` and `rms_db_per_s`.

## Known limitations

- Constant frame rate is assumed. Convert variable-frame-rate screen recordings to constant frame rate first with `ffmpeg -i in.mp4 -fps_mode cfr out.mp4` (`-vsync` is deprecated in ffmpeg 7), then measure.
- Only hard cuts are detected. Dissolves, fades and whip pans need a human looking at the contact sheet.
- `density.py` measures "how dense the edges are", not "can it be read". Extreme macro shots (an LCD's subpixels, say) get very high values; Raycast shots 23 and 24 are like that.
- The harmony analysis is chroma statistics. It can point to "which notes it sounds like", but it cannot conclude "major / minor".
- The audio analysis looks only at the signal and **does not listen**: it cannot tell whether an onset is a piano, a bell or a notification sound. For that kind of conclusion, look at the spectrogram shapes in `audio_analysis.png` (harmonics are horizontal lines, clicks are vertical lines), or have a person listen.
