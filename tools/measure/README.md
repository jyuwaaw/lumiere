# Measuring tools

**English** | [中文](README.zh.md)

Scripts that measure a film instead of describing it. They have two uses:

1. **Measure a reference film**: the real cuts, shot lengths, loudness, whether there is a beat, whether cuts land on the sound, density, brightness and colour. Those numbers become the spec a style is held to.
2. **Accept your own render**: run the same measurements on the film you made and check it, item by item, against the style's spec. This is the acceptance step before publishing.

The scripts only measure; they never change the film. Thresholds are printed with the results, so a reviewer can disagree with them.

## Which folder to use

| Folder | Use it for |
|---|---|
| [`cuts-density/`](cuts-density/README.md) | Cut detection by frame difference, which works on dark UI where ffmpeg's `scene>0.3` finds nothing; cut verification sheets to remove false positives by hand; loudness; beat/pulse verdict (sustained, local only, none); cut↔sound sync with a chance baseline; information density, brightness and colour per second and per shot; contact sheets; a Markdown summary. Built on screen-recording and UI films. |
| [`sync-relight/`](sync-relight/README.md) | One-command acceptance (`measure_film.sh`): Demucs splits voice from music and music into stems; cut↔music-onset and cut↔voiceover-word sync against a random baseline; BPM comb scan to tell a real beat grid from none; loudness per stem; in-shot relight detection (time-lapse, day/night); per-shot contact sheets. Built on live-action ads with a voiceover. Its cut detector is ffmpeg's scene score, which misses cuts on dark UI; there, find the cuts with `cuts-density` and give them to `cut_sync.py` as `{"cuts": [...]}` (`shots.json` is a different format). |

Each folder's README gives every command, flag and output, the readings from the films it was validated on, and its known limitations.

## Installing

- Both need `ffmpeg` / `ffprobe` (tested with 7.1.5) and the DejaVu fonts (`fonts-dejavu-core` on Debian) for the labels on contact sheets.
- `cuts-density`: one Python 3.11+ venv with numpy, scipy, librosa, soundfile, pillow and matplotlib; pass its interpreter as `PY`.
- `sync-relight`: two venvs in the scripts directory, `.venv` (librosa) and `.venv_demucs` (CPU torch and demucs). `scene_cuts.py`, `relights.py` and `contact_sheet.sh` need only ffmpeg and the system `python3`. The first Demucs run downloads the `htdemucs` weights (84 MB).

## Media files are untrusted input

A film you downloaded is data from outside, and so is anything that came with it. Python imports modules from the script's directory and the current directory, so a planted `json.py` in either one runs on `import json`.

- Every script runs under `python -I` (isolated mode); `run_all.sh` and `measure_film.sh` already do this. Do the same when you call a script by hand.
- Keep media and output directories outside the scripts directory. Put each downloaded film in its own new, empty directory, and pass paths as arguments instead of running the scripts from there.

## Styles that use these tools

- [cinematic-night-to-dawn](../../styles/cinematic-night-to-dawn/): `sync-relight` (measured on the Revolut Business ad)
- [silent-anxiety-to-calm](../../styles/silent-anxiety-to-calm/): `cuts-density` (measured on Raycast Focus)
- [ui-command-macro](../../styles/ui-command-macro/): `cuts-density` (measured on Introducing Linear Agent)
