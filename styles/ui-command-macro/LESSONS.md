# Lessons (analysis of "Introducing Linear Agent", 2026-12-02)

**English** | [中文](LESSONS.zh.md)

Each entry: problem → cause → what to do from the start next time.

Nothing has been made in this style yet. The first two sections happened while measuring the reference film. The entries marked **(expected)** are about reproducing it: they come from the analysis and from building the screen-life style in code, and have not been tested on a film in this style. Replace them with real lessons after the first film.

## Analysing the reference

1. **`ffmpeg select='gt(scene,0.3)'` found no cuts at all**
   - At 0.15 it found one (45.1 s, the cut to the black tagline card). The film has nine.
   - Cause: on a near-black UI, a hard cut between two dark shots scores only 0.07–0.2.
   - Next time: per-frame differencing. Grey frames at 192×96, the difference to the previous frame divided by the median over the surrounding 31 frames, a cut when the ratio is above 4 **and** the frame is an isolated spike (at least twice its neighbours). This is `tools/measure/cuts-density/cuts.py`; it found all nine cuts at 60 fps.
2. **A spike at 20.65–20.72 s looked like a cut**
   - Cause: the sent message bubble flies up over a few frames, which differences like a cut.
   - Next time: count only isolated single-frame spikes as cuts and keep multi-frame bursts apart, then look at every candidate in `verify_cuts.py`'s sheet (frame before, first frame after, +3 frames).
3. **A vision model described "a soft rhythmic synth pulse" in the middle of the film**
   - Measurement does not support it: no periodic onsets, no stable period in the < 150 Hz band, only sustained harmonic lines on the spectrogram. The same model also misread an issue ID by one digit.
   - Cause: media models fill in plausible detail, especially about rhythm, sync and small UI text.
   - Next time: measure first and use the model only to cross-check. Ask it narrow questions about short clips (camera moves, reveal types), never "describe the music".
4. **The beat tracker reported 140 BPM on a film with no beat**
   - Cause: `librosa.beat.beat_track` always returns a tempo. Here it locked onto the typing clicks at 7.5–10.6 s and 17.8–20.6 s.
   - Next time: never quote the beat tracker alone. Use the windowed verdict in `audio_measure.py` (pulse in 5 s windows; "sustained beat" only if at least half of them have one). Here: local pulse only, from typing.
5. **The sound accents looked like they were on the cuts**
   - Cause: two of three accents are near a cut, but one lands 0.5 s after it, on the entry appearing.
   - Next time: put the reveal frames in an `events.txt` and compare the sound with both the cuts and the events. Here the accents follow reveals, and six of nine cuts have no sound at all. A sub boom swells rather than strikes, so read it in the < 100 Hz band level, not in the onset list: the onset detector put 0 of 9 cuts within 50 ms of an onset (chance would give about 1.8), even though the second boom starts on the cut frame.
6. **The densest shot was not the most readable one**
   - Cause: edge density counts text and lines, not legibility. The wide shot is densest, but its text is only texture.
   - Next time: read density and brightness together with a 100 % crop of each shot. The line the viewer must read goes in the largest, brightest shot, as the reference does with its reply close-up.
7. **The −29 LUFS reading looked like a measuring mistake**
   - Cause: it is real. The master is mixed very quietly; a downloaded Opus or AAC track can also show a true peak above 0 dB from the codec, which is not clipping in the master.
   - Next time: trust the integrated loudness of the download, ignore its true peak, and measure your own film from your own master file, never from a platform transcode. For a new film, aim at about −24 LUFS.

## Story and copy

8. **The reference's question and answer do not match**
   - Prompt 1 asks for "issues with loading performance"; the answer says it "found 13 bug issues matching syncing errors".
   - Cause (inferred): the copy and the dataset were written or edited separately.
   - Next time: answer 1 repeats the topic words of prompt 1 literally, and a script checks it before anything is animated. The same check for the final reply: it must name what answer 1 found.
9. **The data is the hardest writing, and the easiest place to slip**
   - Cause: the answer's number, the rows shown, "Show N more", the document's title, its tables, the diagram labels and the field names all have to agree, and each is written in a different shot.
   - Next time: invent the whole fictional workspace in one file before animating (IDs, statuses, owners, domain words, every row and label), and have every shot read its strings from that file. Check by script that the number in answer 1 equals the rows shown plus "Show N more". Invent the domain; never use a real company's data.
10. **A slow, silent opening only works for people who know the interface** (inferred)
    - Cause: the first three seconds have no title, no words and no sound hit, only a dark tilted UI and a blank document. The reference's channel audience already uses the product, so it can afford that.
    - Next time: decide the audience in the brief. For a cold audience or paid placement, pick another style; don't speed up this one until it stops being itself.
11. **The film never names its feature, and that is the point**
    - The product name in the video title never appears in the film; the UI label and the tagline carry the brand, and the capabilities are only shown.
    - Next time: resist adding a feature card or a label. If the storyboard needs one, the scenario does not show the capability clearly enough; rewrite the scenario.

## Picture (expected)

12. **The particle text reveal will be the hardest effect** (expected)
    - Cause: thousands of particles per line at 3840×1920 and 60 fps, which must end on pixel-exact, readable text, and must be a pure function of time so any frame can be rendered alone.
    - Next time: sample each line's pixels from an offscreen canvas, give each particle a seeded random start, and compute its position from time only. Use the particles for the motion and hand off to the real text in the last 0.2–0.3 s. `template/particles.html` is a minimal working version.
13. **Readable 4K text on a tilted plane** (expected)
    - Cause: the browser rasterises a 3D-transformed layer at one scale, so the near edge of a steep plane can look soft; `will-change: transform` can freeze a low raster scale; a `filter` on an element with `transform-style: preserve-3d` flattens its children; a canvas inside the plane is only as sharp as its own bitmap.
    - Next time: render at device scale 2; don't set `will-change` on the plane; put each blur on its own flat layer; draw canvases at twice their CSS size. Before the full render, check a 100 % crop of the nearest and smallest text in every shot.
14. **Seeking a GSAP timeline to 0 can show text that should come later** (seen in other code-built films)
    - Cause: `fromTo` renders its start values immediately (`immediateRender`), and callbacks are suppressed when seeking.
    - Next time: set the initial state in CSS (opacity 0), reveal with `tl.set` at the right time, and derive typed text and particles from time directly, not from `onUpdate`. Render a still at the first frame of every shot and look for anything early.
15. **Near-black gradients band** (expected)
    - Cause: vignettes and blurred UI on a background of 0–20 out of 255 use only a few code values; 8-bit JPEG frames and H.264 make steps visible.
    - Next time: save frames as PNG, add a very light grain or dither, encode the master at high quality, and look at the darkest shot on a calibrated screen before delivery.
16. **Generated video cannot carry this film** (expected)
    - Cause: video and image models cannot write consistent, readable UI text, and cannot place a reveal on a given frame.
    - Next time: image models for 3–4 style frames, video models for an animatic at most. Every frame of the film is code.

## Sound (expected)

17. **Music models place events where they like**
    - Cause: on earlier projects, generated sections did not match the durations asked for.
    - Next time: generate the pad without booms; generate each boom as its own effect and put its attack on the reveal frame. Measure the pad after generation and edit to it, not to the prompt's timings.
18. **The film's sound is three events; each must land**
    - Next time: thin the pad's low end for about a second before each boom, as the reference does before 40.6 s, so the boom has room. Leave the other cuts silent.

## Tools and engineering

19. **The YouTube download was refused on one machine and worked on another**
    - Cause (inferred): the outgoing IP was rate-limited.
    - Next time: try another machine; don't work around the block. Take the best master available (here VP9 2160p60) for measuring frames, and a 1080p H.264 copy for quick analysis.

## What to do from the start next time

1. Fill the brief, including the audience. If the viewers don't know the interface, choose another style.
2. Write three storyboards with `prompts/storyboard_system.md`, each with a `spec.json`, and check them against the spec in `STYLE.md` with a script.
3. Write the whole dataset in one file, then check by script that question and answer use the same topic words, the counts add up and the final reply refers back.
4. Agree the look on 3–4 style frames, then build in code only: the plane, the depth of field, the four reveals, one timeline that is a function of time.
5. Prove the hardest part first: one line of particle text on the tilted plane, rendered at 3840×1920, read at 100 %.
6. Export the event list from the timeline and place the effects and the two or three booms from it.
7. Measure your own master with `tools/measure/cuts-density/` and compare it with the spec; a person watches it and listens on headphones before it ships.
