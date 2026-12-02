# Template: how to run it

A cleaned, generic version of the pipeline from an internal 16.8 s product short. It holds code only: no keyframes, clips, voice or music. Every string on screen is a placeholder. It ran end to end on synthetic inputs (test-pattern clips, a grey-screen plate, sine tones); with real assets you will change the things listed under "What to change".

## Requirements

- ffmpeg with libx264.
- Python 3 with numpy and Pillow (`fit_screen.py`, `compose_screen.py`); `assemble.py` and `cs_mcp.py` need only the standard library.
- Node 18+ with `gsap` and `puppeteer-core` installed next to `scenes.html`: `npm i gsap puppeteer-core`.
- Chrome or Chromium. Set `CHROME_PATH` if it is not `/usr/bin/chromium`.
- The fonts Inter and JetBrains Mono installed on the machine (SIL OFL; not bundled).
- For generation through CoreSpeed: `CORESPEED_API_KEY` (or `CS_TASK_TOKEN` inside a session) in the environment. Rebuilding a film calls no model.

## Files

| File | What it does |
|---|---|
| `scenes.html` | The CODE layers, one GSAP timeline per scene: `wordmark` (cold open), `screen` (a terminal on the laptop screen, with the plate's glass reflection), `panel` (a floating dark panel: Plan A's bar fills blue → amber → red, then the highlight moves to Plan B), `endcard` (the tagline typed in two halves, then the wordmark) |
| `render.mjs` | Renders one scene to numbered PNGs by seeking the timeline frame by frame, with alpha and at 4K if asked |
| `fit_screen.py` | Finds the four screen corners in a plate frame by segmenting the screen colour and line-fitting the clean edge segments |
| `compose_screen.py` | Composites the screen UI onto the 4K plate frame by frame, with a skin matte that keeps typing fingers in front |
| `assemble.py` | Builds the film from `edl.json`: segments at 25 fps, push-ins, grain, the concat filter, the voice and music mix with synthesised accents, loudness, a master and a delivery encode |
| `edl.example.json` | Every field `assemble.py` reads, for a 9.6 s, six-shot example |
| `cs_mcp.py` | A small client for the CoreSpeed MCP endpoint: generation, transcription, Drive downloads |

## End to end

Folder layout (paths in the EDL are relative to the EDL file):

```
edl.json
gen/      clips from image-to-video, and the 4K screen plate
audio/    voice lines (one file per line) and the music cue
ui/       rendered CODE frames, one folder per scene
build/    output
```

1. **Keyframes and clips.** Generate the keyframes, then the clips (`prompts/shots.md`), with `cs_mcp.py` or any tool. Download every output at once; generated links expire.
   ```bash
   python3 cs_mcp.py call media__generate '{"model": "...", "prompt": "...", ...}'
   python3 cs_mcp.py get '<url from the result>' gen/s01.mp4
   ```
2. **Fit the screen.** Take the first and the last frame of the 4K plate at 1920×1080 and fit both:
   ```bash
   ffmpeg -i gen/plate4k.mp4 -vf scale=1920:1080 -frames:v 1 first.png
   ffmpeg -sseof -0.1 -i gen/plate4k.mp4 -vf scale=1920:1080 -frames:v 1 last.png
   python3 fit_screen.py first.png 1290 690        # a point inside the screen
   python3 fit_screen.py last.png 1290 690
   ```
   If the two quads differ by more than a pixel, the screen drifts: regenerate the plate locked off, or track it. Open `first-quad.png` and check the magenta outline; if a hand or a highlight bent an edge, move that edge's `--left/--right/--top/--bottom` fractions to a clean stretch.
3. **Render the CODE layers.** Each scene for the length of its shot (or longer; the assembly trims and holds the last frame):
   ```bash
   node render.mjs wordmark 1.8 ui/wordmark --alpha
   node render.mjs screen 1.6 ui/screen --alpha --scale 2 --query "quad=1027.1,470.9;1597.5,482.2;1553.3,918.3;979.2,851.0&plate=first.png"
   node render.mjs panel 2.2 ui/panel --alpha
   node render.mjs endcard 2.4 ui/endcard --alpha
   ```
   The `screen` scene must be rendered at `--scale 2` for a 4K plate. `plate=` points to a 1920×1080 still of the plate (relative to `scenes.html`): its glass reflection is screened back over the UI.
4. **Voice.** One TTS call per line (MP3), one transcription per line with word timestamps. Put each line in `edl.json` under `vo`: the file, its source in/out (`src`), `tempo`, and `at`, the time in the film, chosen so the cuts land on words.
5. **Music.** Measure the cue's RMS curve, find its big hit, and set `music.at` so it lands on the answer cut. `duck` is the stretch where it drops from `gain` to `duck_gain`.
6. **Assemble.**
   ```bash
   python3 assemble.py edl.json      # build/film_master.mp4 and build/film_delivery.mp4
   ```
7. **Accept.** Measure `build/film_master.mp4` with `tools/measure/sync-relight/measure_film.sh` at the repo root (it needs the film's `words.json`; see its README), and compare every number with the spec in `STYLE.md` and with the reference's numbers in `revolut_reference.json`.

## edl.json fields

| Field | Meaning |
|---|---|
| `fps`, `total` | output frame rate and length in seconds |
| `grain` | strength of the temporal noise added to every segment (5 in our short) |
| `screen.quad` | screen corners in 1920×1080 coordinates, from `fit_screen.py` |
| `screen.zone` | `x0,y0,x1,y1` in 1920×1080 coordinates: where fingers may overlap the screen; the skin matte is limited to it |
| `shots[].in/out` | the shot's place in the film |
| `shots[].src`, `ss` | the clip and the in-point inside it |
| `shots[].ui` | a folder of rendered frames laid over the shot |
| `shots[].plate_4k` | the source is the 4K screen plate: compose the UI per frame with the finger matte |
| `shots[].zoom` | `[from, to, centre_x, centre_y]`: a push-in, centre in source pixels (4K pixels for the plate) |
| `shots[].speed_src_end` | play `ss`..`speed_src_end` of the clip in the shot's length (the dawn relight) |
| `vo[]` | `file`, `src` [in, out], `tempo`, `at` |
| `music` | `file`, `at`, `gain`, `duck` [from, to], `duck_gain`, `fade_out` |
| `sfx[]` | `kind` (`impact`, `ping`, `click`) and `at`; a negative `at` counts from the end |
| `loudness` | `loudnorm` targets; −15 LUFS, −1 dBTP, LRA 7 by default |

## What to change

| Where | Change |
|---|---|
| `scenes.html`, `:root` | the design tokens: your product's colours. Keep meters in the product's own colours and thresholds (`WARN`, `FULL`) |
| `scenes.html`, each scene | every string: the terminal lines, the panel labels ("Plans", "Plan A", "Used"), the tagline, the clock in the menu bar. Draw your product's real UI here, sized for its place in the frame; don't paste a screenshot |
| `scenes.html`, `panel(...)` call | the panel's position and scale, to sit in the clean negative space of your hero plate |
| `scenes.html`, `QUAD` default | your plate's corners (or pass `quad=` on every render) |
| `wordmark.svg` | add your own next to `scenes.html`; without it the scenes show a "WORDMARK" placeholder |
| `compose_screen.py` flags | `--zone` for where your lead's hands are; `--skin-rb`/`--skin-r` if the matte catches the desk or misses the fingers |
| `assemble.py`, `SFX` | the synthesised accents, or replace them with your own sound files |
| `edl.json` | everything: your shots, in-points, lines, cue and accent times |

## Notes

- Clips arrive at 24 fps and at least 3 s long; `assemble.py` converts every segment to the EDL's frame rate and trims it.
- The master keeps a high-quality picture (CRF 16) and gets large because of the grain; the delivery file is CRF 20, max 18 Mb/s.
- Run Python with `-I` on any downloaded media, and keep downloads in their own folder, away from these scripts.
