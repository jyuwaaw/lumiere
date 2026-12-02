# Lessons (an internal 16.8 s product short, unreleased, 2026-12)

**English** | [中文](LESSONS.zh.md)

Each entry: problem → cause → what to do from the start next time. **[review]** marks problems a person caught in review.

## Analysing the reference

1. **A media model's description of the reference was wrong about timing**
   - Cause: asked about the whole film, the model said the score was "≈100 BPM 4/4" and described sync, silences and fades that the measurement did not show. It also misread small UI text and numbers.
   - Next time: measure the reference yourself (cuts frame by frame, onsets, loudness, luma, word timings) and use the model only to cross-check. Here the measurement showed no stable beat at all, and that the cuts follow words and sound accents.
2. **"Cut on the beat" looked true until it was compared with chance**
   - Cause: a busy score has many onsets, so some cuts always land near one. 6–7 of 15 cuts sat on strong onsets, and random cut times would give 7.1–7.4.
   - Next time: always report alignment next to its random baseline. Only a count clearly above chance means the editor cut on the music.
3. **Two runs of the same analysis gave different numbers**
   - Cause: Demucs shifts the input at random by default, so the separated stems change from run to run.
   - Next time: run it with `--shifts 0`; the stems are then identical byte for byte. The scripts in `/tools/measure/` already do.
4. **The scene-score detector missed the relights and flagged false cuts**
   - Cause: a slow change of light inside a shot scores below any cut threshold; a lamp switching on, or text appearing in one frame, scores like a cut.
   - Next time: find relights from the per-frame luma curve inside each shot, and check every cut candidate on frame strips by eye.

## Picture

5. **Shots of the same person did not match, and a prop swap copied the whole frame**
   - Cause: generating each shot from its own text prompt drifts the face, the clothes and the room. When we swapped one prop across all keyframes with a full-frame reference image, the edit model copied that image's composition into every shot.
   - Next time: make the keyframes first, with one image model; freeze a character anchor and a space anchor; derive every other shot by editing with both anchors named ("image 1 for the woman, image 2 for the desk and light"). To swap a prop, give the edit model a **cropped close-up of the new prop only**.
6. **An eyeballed screen insert slid off the laptop once pushed in**
   - Cause: corners placed by eye were 5–14 px off; invisible at full frame, obvious at a 2× push-in.
   - Next time: generate a locked-off 4K plate with the screen a plain dark grey. Check that the screen does not drift (ours moved 0 px over 6 s). Fit the corners by segmenting the screen colour and line-fitting only the clean edge segments that hands and reflections do not touch (`template/fit_screen.py`). Keep typing fingers in front of the new screen with a per-frame skin matte limited to where fingers can reach (`template/compose_screen.py`). Screen the plate's own glass reflection back over the UI at brightness 0.85 and contrast 2.6: it keeps the highlight and does not lift the blacks.
7. **Clips could not be as short as the shots, and came at the wrong frame rate**
   - Cause: the image-to-video model has a 3 s minimum and returns 24 fps; the film is 25 fps and some shots need 0.5 s.
   - Next time: generate 3–6 s, longer than the shot, trim in the edit list, and convert to 25 fps in the assembly (`fps=25`). Pick each in-point by looking at the clip; ours were 0.2–1.6 s into the clips.
8. **The person twitched during the night-to-dawn shot**
   - Cause: we asked her to close the laptop while the light changed; first/last-frame interpolation could not hold a hand action across the whole change.
   - Next time: make the dawn keyframe by editing the night keyframe (same framing, lamp off, dawn in the windows), interpolate between the two, and keep the person to posture and expression. "The laptop stays open and completely still; nobody touches it" worked.
9. **[review] The desk looked fake**
   - Cause: the first keyframes had a clean showroom desk.
   - Next time: dress it lived-in from the start: papers, a notebook and pen, a mug, a plant, a cable.
10. **[review] The big dome lamp felt dated**
    - Next time: use a slim linear light bar over the desk. It reads current and still gives the warm practical light the night needs.
11. **[review] The closing shot of strangers walking around meant nothing**
    - Cause: we copied the reference's "team around the lead" without a team in our story.
    - Next time: end on the lead. Bring in other people only if the story has introduced them.
12. **[review] The tagline in voiceover alone did not land**
    - Next time: type the tagline on screen in the end card, timed to the voice, and let the wordmark settle after it.

## Product UI

13. **A pasted screenshot of the product read at the wrong scale and did not move**
    - Cause: a full-window screenshot shrunk into a floating card makes the text tiny, the layout reads as a picture, and a still image cannot show a state change.
    - Next time: redraw the product's own UI in its design language (its colour tokens, type, and its meter thresholds and colours), at a size and aspect that fit the place in the frame where it sits, and animate the state change itself: a bar filling blue → amber → red, a highlight moving to the next row (`template/scenes.html`).
14. **Copy can promise the wrong thing**
    - Cause: a line that sounds smart in a script can suggest using a product, or a third party's product, against its terms.
    - Next time: read every voice line and every string on screen once only for this, before generating the voice. Ask whoever owns the product's terms if in doubt.
15. **Text in generated images is never right**
    - Next time: ask every image and video prompt for "No text, no logos, nothing readable on any screen", and draw every word and number in code.

## Sound

16. **Voice takes did not fit the cuts, and the narrator did not fit the lead**
    - Cause: one take of the whole script fixes the gaps between lines. Our first narrator was a man; the lead is a woman, and review asked for a female voice.
    - Next time: one TTS call per line; transcribe each line for word timings; place each line so the cuts land on words; change a line's tempo by a few percent at most. Match the narrator to the lead. Listen to the brand name in each take and measure its pitch and length: a brand name said too high or too long sounds like an ad read.
17. **A music take faded to silence halfway**
    - Cause: the first generated cue decayed to silence after about 7 s (below −50 dB by 8 s) in a 15 s request.
    - Next time: measure the RMS curve of every take (per 0.25 s) before using it.
18. **The score's sections landed later than the plan said**
    - Cause: a composition plan's section lengths are a request, not a guarantee; both later takes started with 0.5–1 s of silence, and their big hits came at 8.5 s and 9.0 s.
    - Next time: find each take's real hit from its RMS curve and pick the take whose hit falls on the answer cut (ours: the one at 9.0 s, placed so it lands on the cut at 9.04 s). Shift the cue rather than the picture.

## Tools and engineering

19. **The mix came out shorter than the film**
    - Cause: `adelay` only shifts timestamps; `amix` then treated the leading gap as missing and the result was short.
    - Next time: follow every `adelay` with `aresample=async=1:first_pts=0`.
20. **The film dropped frames at the joins**
    - Cause: the concat demuxer with `-c copy` dropped frames between segments.
    - Next time: join segments with the `concat` filter and re-encode once.
21. **The master was huge**
    - Cause: film grain is noise, and noise inflates the bitrate of a high-quality encode.
    - Next time: keep the high-quality master, and make a separate delivery encode (`-crf 20 -maxrate 18M -bufsize 36M`).
22. **The headless renderer hung**
    - Cause: a `page.evaluate` that returned the GSAP timeline hung while Puppeteer tried to serialise it.
    - Next time: return `true` from every evaluate (`window.seek` does).
23. **Local files did not load in the page**
    - Cause: `fetch()` of a `file://` URL is blocked by default.
    - Next time: launch Chrome with `--allow-file-access-from-files`.
24. **Late text showed up early**
    - Cause: GSAP's `fromTo` renders its start state at once (`immediateRender`), so seeking to 0 showed elements meant to appear later.
    - Next time: set the initial opacity in CSS or with `tl.set` at 0, and pass `immediateRender: false` to any `fromTo` that starts later.
25. **A TTS request hung**
    - Cause: the request for raw PCM output never returned.
    - Next time: ask for MP3 and decode it in the mix.
