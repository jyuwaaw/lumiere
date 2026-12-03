# Template: measure a reference or your own cut

There is no render template yet. This folder only says how to measure, with the scripts in `tools/measure/cuts-density/` at the repo root (its README has every flag and output). They are what produced every [measured] number in `STYLE.md`.

## Requirements

- ffmpeg and ffprobe
- Python 3.11+ with numpy, scipy, librosa, soundfile, pillow, matplotlib
- DejaVu fonts (for the labels on the contact sheets)
- yt-dlp, only to download a reference

```bash
LUMIERE=/path/to/lumiere                       # the repo root
uv venv ~/.venvs/measure
uv pip install --python ~/.venvs/measure/bin/python numpy scipy librosa soundfile pillow matplotlib
export PY=~/.venvs/measure/bin/python
```

A downloaded film is untrusted input. Put it in its own empty folder outside the repo, and keep the output folder outside `tools/measure/`. `run_all.sh` runs every script with `python -I`.

## Measure the reference

```bash
mkdir -p ~/ref/raycast && cd ~/ref/raycast
yt-dlp -f 137 -o video.mp4  "https://www.youtube.com/watch?v=ykaj0pS4A1A"   # H.264 1440×1080, 23.976 fps
yt-dlp -f 251 -o audio.webm "https://www.youtube.com/watch?v=ykaj0pS4A1A"   # Opus 48 kHz

# pass 1: everything, automatically
PY=$PY bash $LUMIERE/tools/measure/cuts-density/run_all.sh video.mp4 out/ audio.webm
```

If yt-dlp asks you to sign in, try another machine (`LESSONS.md`, lesson 1).

Check the cuts by hand: open `out/verify_cuts*.jpg` (each row is the last frame before, the first frame after, and three frames after). Delete the false cuts from `out/cuts.txt`. On this film the detector finds 41 candidates; delete these three, which are changes inside a shot:

```
15.682   the kettle LED switches on
37.120   the launcher's text changes
46.672   the URL appears
```

Then write `events.txt` (one "seconds label" per line):

```
14.014 notification banner (cut in)
15.682 kettle LED on
24.191 call banner (cut in)
27.569 missed-call banner (cut in)
31.406 sweep (cut in)
35.911 keyboard macro (cut in)
36.286 product UI first frame
38.121 cut to black after Enter
46.672 URL appears
49.091 logo (cut in)
```

```bash
# pass 2: reuse the checked cuts.txt
SKIP_CUTS=1 EVENTS=events.txt PY=$PY bash $LUMIERE/tools/measure/cuts-density/run_all.sh video.mp4 out/ audio.webm
```

`out/measured_auto.md` should then read: 38 cuts, 39 shots, mean 1.302 s, median 1.001 s; −14.6 LUFS, LRA 17.9 LU; "local pulse only" at 60.1 BPM; no silences. If it does, your setup matches ours.

## Measure your own cut

Measure your exported master, not a platform's copy.

```bash
mkdir -p ~/cuts/v1 && cd ~/cuts/v1
PY=$PY bash $LUMIERE/tools/measure/cuts-density/run_all.sh master.mp4 out/
# check out/verify_cuts*.jpg, fix out/cuts.txt, write events.txt with your film's times
SKIP_CUTS=1 EVENTS=events.txt PY=$PY bash $LUMIERE/tools/measure/cuts-density/run_all.sh master.mp4 out/
```

Then compare `out/measured_auto.md` with the spec in `STYLE.md`:

| Spec key | Where to look |
|---|---|
| `shots`, `mean_shot_s`, loop and collapse shot lengths, `longest_shot`, `post_product_mean_s` | the shot table (split it by your act times) |
| `product_ui_first_pct`, `logo_last_s_max` | the events table, against the duration |
| `cuts_on_tick` | "periodic grid": cuts on the grid against chance |
| `sfx_leads_notification_banner_s`, `ring_stops_on_banner_cut` | `audio_analysis.png` around each banner event |
| `riser_start_pct`, `riser_cut_after_collapse_cut_ms` | "RMS dBFS per second", and `audio_analysis.png` at the collapse cut |
| `trigger_click_on_cut`, `chords_on_cuts`, the logo sound | "Cuts vs sound": offset within ±60 ms and a level jump |
| `low_floor_dbfs`, `true_silence: false` | "RMS dBFS per second" after the Enter cut; "silences" must be none |
| `resolution_brightness_lt_problem` | the luma column: shots after the product darker than the loop's screen shots |
| `lufs`, `lra_lu_min` | "loudness" |

The scripts only measure. Whether the eye reacts to the sound, whether the beam reads as calm, whether the film works: a person watches and listens on headphones.
