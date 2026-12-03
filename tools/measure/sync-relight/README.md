# Film measuring scripts (the set used for the Revolut breakdown)

**English** | [中文](README.zh.md)

These scripts were first written to break down Revolut Business's 30 s ad (the style is in `styles/cinematic-night-to-dawn/`). They now serve as the "acceptance of a finished film" step in the workflow: run the same measurements on a film we made ourselves, then compare its numbers with the reference film's.

The scripts only measure; they never change the film. Every number is reproducible: Demucs always runs with `--shifts 0`, so the same input gives byte-identical output every time.

## Files

| File | What it does |
|---|---|
| `measure_film.sh` | Runs the whole set of measurements in one go (use this for acceptance) |
| `scene_cuts.py` | Finds hard cuts and soft seams from ffmpeg's scene score; writes `cuts.json` |
| `cut_sync.py` | Checks how cuts line up with music onsets and voiceover words |
| `audio_analysis.py` | Measures beat, onsets, per-band energy, spectral centroid (how bright the timbre is) and key |
| `bpm_comb.py` | Scans BPM with a comb filter, to tell whether there is a stable beat grid |
| `contact_sheet.sh` | Per-shot contact sheet (first, middle and last frame of every shot) |
| `relights.py` | Finds lighting changes inside a shot (time-lapse, day/night) from `luma.csv`; brightness jumps across a hard cut do not count |
| `revolut_reference.json` | Revolut's hand-verified cuts, labelled events, and the reference values for each measurement |

## Dependencies (versions as tested on 2026-12-02)

| Dependency | Version | Used for |
|---|---|---|
| ffmpeg / ffprobe | 7.1.5 (Debian 13 apt) | extracting audio, scene score, ebur128 loudness, signalstats brightness, tiling |
| Python | 3.13.5 | every `.py` |
| librosa | 1.0.1 (numpy 2.5.5, scipy 1.18.1, numba 0.68.1, soundfile 0.14.0, soxr 1.2.0) | `audio_analysis.py`, `bpm_comb.py`, `cut_sync.py` |
| demucs | 4.1.0 (torch 2.15.0+cpu, torchaudio 2.11.1+cpu), model `htdemucs` | separating voiceover from music, then drums / bass / other |
| DejaVu fonts | `fonts-dejavu-core` | labels on the contact sheet |
| yt-dlp (optional) | 2026.11.23 | only for downloading when you break down someone else's film |

`scene_cuts.py`, `relights.py` and `contact_sheet.sh` need only ffmpeg and the system `python3`; nothing else to install.

Installation (the scripts can live in any directory; create both venvs in the scripts directory and `measure_film.sh` finds them on its own):

```bash
sudo apt-get install -y ffmpeg fonts-dejavu-core
cd <scripts directory>
uv venv .venv        && uv pip install --python .venv/bin/python "librosa==1.0.1" soundfile numpy
uv venv .venv_demucs && uv pip install --python .venv_demucs/bin/python --index-url https://download.pytorch.org/whl/cpu torch torchaudio \
                     && uv pip install --python .venv_demucs/bin/python "demucs==4.1.0" soundfile
chmod +x measure_film.sh contact_sheet.sh
```

The first Demucs run downloads the `htdemucs` weights from the Hugging Face Hub (84 MB, cached in `~/.cache/huggingface`; without `HF_TOKEN` set it prints a one-line warning, which does no harm). After that, separating a 30 s film takes about 7 s on CPU.

## Acceptance: one command

```bash
./measure_film.sh <film.mp4> <words.json> <output directory>
```

**Input**
- `film.mp4`: the finished film, with its audio track.
- `words.json`: word-level timecodes of the voiceover, in the form `[{"start": 5.12, "end": 5.36, "text": "That's"}, ...]`. See "Getting words.json" below for where it comes from.

**Optional environment variables**
- `LIBROSA_PY`, `DEMUCS_PY`: paths to the two Python interpreters; default to `.venv` and `.venv_demucs` in the scripts directory.
- `HARD`, `SOFT`: scene-score thresholds, default 0.2 / 0.08.

**What ends up in the output directory**

| File | Contents |
|---|---|
| `summary.txt` | One-page summary: number of shots, average shot length, shortest/longest, voiceover word count and wpm, when the first word starts, the share of cuts on an onset, loudness, in-shot relight candidates, the top 3 of the BPM scan |
| `cuts.json` / `cuts.txt` | Hard cuts, soft seams, start, end and length of every shot, stats |
| `cut_sync.json` / `cut_sync.txt` | For each cut: the nearby music onset (offset and percentile), the low-frequency hit, the word being spoken; and the comparison with a random baseline |
| `loudness.txt` | Integrated LUFS, LRA and True Peak for the full mix, the music stem and the vocal stem |
| `analysis_{mix,music,drums,bass,other}.json` | `audio_analysis.py` results for the full mix and each stem |
| `bpm_scan.txt` | BPM candidates for the music stem |
| `luma.csv` | Mean brightness (YAVG) per frame |
| `relights.txt` | In-shot brightness changes found by `relights.py` |
| `contact_sheet_shots.png` | Per-shot contact sheet |
| `audio.wav`, `sep2/`, `sep4/` | The extracted audio, and Demucs's 2-stem and 4-stem separations |

One run on the original Revolut film takes about 45 s (CPU); the numbers it produces are in `benchmarks` in `revolut_reference.json`.

## Running the scripts one by one

### `scene_cuts.py`
```bash
python3 -I scene_cuts.py film.mp4 cuts.json [--hard 0.2] [--soft 0.08] [--merge 0.2]
```
- Writes `cuts.json`; its contents are in the table above.
- `--merge` merges peaks closer together than this value into one.
- **The thresholds are only a starting point; always check the result by hand against a frame sheet**:
  - A whip pan or a white flash can be mistaken for a hard cut.
  - A slow dissolve or an in-shot relight scores below the soft threshold; look for those with `relights.py`.
  - On Revolut: hard cuts 15/15 all correct; the soft seams caught the 4 seams in the orbit shot (8.08 / 8.56 / 9.20 / 9.92 s), plus one false positive at 0.64 s caused by someone walking through the foreground; the daybreak relight at 25.7–26.3 s is gradual, and the scene score does not catch it.

### `cut_sync.py`
```bash
.venv/bin/python -I cut_sync.py sep2/htdemucs/audio/no_vocals.wav words.json --cuts cuts.json [--json out.json] [--tol 0.12]
```
- The first argument must be **the music stem with the vocals removed**; on the full mix, the consonants of the voiceover are taken for onsets.
- `--cuts` takes the output of `scene_cuts.py`, or a hand-written JSON (`{"cuts": [...], "soft": [{"t": .., "label": ".."}]}`), such as `revolut_reference.json`.
- How to read it: if `on_strong_onset` is clearly above `expected_by_chance`, the film is cut to the beat; if the two are about the same, it is not. In that case look at the `vo` column for each cut, to judge whether the cuts land on voiceover words.

### `audio_analysis.py`
```bash
.venv/bin/python -I audio_analysis.py <wav> <out.json>
```
- Runs HPSS (harmonic/percussive separation) first, then computes: the beat tracker's tempo and beat times, tempogram candidates, the dynamic tempo every 2 s, strong onsets (≥ 90th percentile), low-frequency (30–150 Hz) hits, high-frequency (> 6 kHz) hits, RMS every 0.5 s (mix, harmonic, percussive, low band), the spectral centroid of the harmonic part every 0.5 s, and key candidates (Krumhansl templates).
- On music without a stable groove the beat tracker and the tempogram give numbers that contradict each other; **take the BPM from `bpm_comb.py`**.

### `bpm_comb.py`
```bash
.venv/bin/python -I bpm_comb.py <music_stem.wav> <t0> <t1>
```
- Steps through 70–180 BPM in 0.5 BPM increments, finds the best phase for each tempo, scores it by "the mean z-score of the onset envelope", and prints the top 12.
- With a stable groove, one candidate (and its ×2 / ×0.5) leads clearly, with a score well above about 1.5. If the top scores all sit around 1 and the BPMs are scattered, there is no beat grid (which is the case for Revolut).

### `relights.py`
```bash
python3 -I relights.py out/luma.csv out/cuts.json [--window 0.6] [--delta 15] [--guard 0.12]
```
- Inside each shot (leaving out `--guard` seconds on either side of every hard cut), finds where mean brightness changes by more than `--delta` (0–255 scale) within `--window` seconds, and merges overlapping hits into one span.
- On Revolut it finds 3:
  - 7.68–10.36 s: orbit time-lapse, day turning to deep night;
  - 25.48–26.28 s: brightness 46→73, daybreak;
  - 0.44–1.00 s: caused by the camera pushing toward something bright; not a relight, a false positive.
- Camera moves change brightness too, so **check every hit against the contact sheet**.

### `contact_sheet.sh`
```bash
bash contact_sheet.sh film.mp4 cuts.json out.png /tmp/cs_tmp
```
Takes the first, middle and last frame of each shot, 2 shots per row, with the shot number and time marked on each frame.

## Commands outside the scripts that acceptance often needs

```bash
# Loudness of a time window, e.g. how many LU the music drops in the feature section compared with the cold open
ffmpeg -hide_banner -nostats -ss 15 -t 6 -i out/sep2/htdemucs/audio/no_vocals.wav -af ebur128 -f null - 2>&1 | grep -A1 "Integrated loudness"

# Mean colour of a region in one frame, e.g. a brand-colour card
ffmpeg -v error -ss 20.6 -i film.mp4 -frames:v 1 -vf "crop=300:200:520:160,scale=1:1:flags=area" -f rawvideo -pix_fmt rgb24 - | od -An -tu1
```

## Getting words.json

- **Recommended**: `media__transcribe` with `timestamps: true`. Save the `structuredContent.segments` array from the response, unchanged, as `words.json`.
  - A local file must be uploaded first: get an upload URL from `drive__create_upload`, PUT the file there with curl carrying all the headers it returned, then pass the `drv_…` handle to `media__transcribe`.
  - Note: numbers get split, so "3.51" becomes two segments, "3" and "51", and the word count comes out one or two higher than the words as written.
- **Alternative**: the VTT of YouTube's automatic captions has word-level time tags; on Revolut they were within ±0.1 s of transcribe.

## Reference values to read results against (Revolut, 30 s)

The full numbers are in `benchmarks` in `revolut_reference.json`; these are the ones acceptance uses most:

| Metric | Revolut | Hard constraint it maps to (the reference measurements in styles/cinematic-night-to-dawn/STYLE.md) |
|---|---|---|
| Shots / average shot length / shortest / longest | 16 / 1.875 s / 0.52 s / 3.76 s | 16±2 shots, average 1.6–2.0 s, shortest no less than 0.5 s |
| First voiceover word | 5.12 s (17 %) | No voiceover in the first 5 s |
| Voiceover pace | `summary.txt` shows 129 wpm (transcribe splits "3.51" into two words); the report gives 126 wpm counting written words and 136 wpm counting spoken words | 125–135 wpm |
| Cuts on a strong onset | 7/15, random baseline 7.1 | Cut to the words, not to the beat |
| Full-mix loudness / LRA / true peak | −15.1 LUFS / 1.8 LU / −0.6 dBTP | — |
| Music: cold open 0–5 s vs feature section 15–21 s | −17.2 vs −26.5 LUFS (ducked 9.3 LU) | Music in the feature section about 9 LU below the cold open |
| In-shot relights (`relights.txt`) | 7.68–10.36 s orbit time-lapse (night falls at the end, 91→53); 25.48–26.28 s brightness 46→73 | Relights land on key words (check against `words.json`) |

Narrative metrics, such as when the product UI first appears or what share of the runtime the feature section takes, cannot be measured; a person has to judge them from the contact sheet.

## Known pitfalls

- **Demucs is not deterministic by default**: the default `shifts=1` applies a random shift, so the same input gives different output every time; `--shifts 0` gives byte-identical output. `measure_film.sh` already uses `--shifts 0`. The Revolut breakdown report used the default setting, so the report says "6/15 vs 7.4" where this tool gives "7/15 vs 7.1"; the conclusion is the same.
- **Do not use the BPM from `media__understand` as is**: it called Revolut's music "≈100 BPM 4/4", and the measurement shows no stable beat. Take the BPM from `bpm_comb.py`.
- **Handling downloaded films**: put each in its own empty directory; always run Python with `-I`; keep the scripts in another directory, and do not run them from the directory the film is in.
- **On a 25 fps film the precision is 0.04 s**: on films at other frame rates the scene-score times follow the frame rate automatically, and the 0.02 s offset `contact_sheet.sh` adds when grabbing each frame needs no change.
