# Lessons (reverse-engineering the reference, 2026-12)

**English** | [中文](LESSONS.zh.md)

Nothing has been made in this style yet. These lessons come from analysing the reference twice: first from YouTube storyboard thumbnails and a vision model, because the download was blocked, then from the real file. The second pass refuted a good part of the first. Lessons 13–17 are what the analysis predicts for making a film; they have not been tested.

Each entry: problem → cause → what to do from the start next time.

## Getting the film

1. **The download was blocked on one machine and worked on another**
   - On the first machine, yt-dlp failed with "Sign in to confirm you're not a bot" for six player clients; the watch page said login required; the stream URLs from a metadata service were bound to that service's IP and returned 403 here; the public mirrors were down or blocked too. On a second machine the same yt-dlp version, with no cookies and no JS runtime, downloaded every format at once.
   - Cause [inferred]: the first machine's egress IP was flagged, not the tool.
   - Next time: when a download is blocked, try another machine first. Don't build an analysis on thumbnails while the file is one machine away, and don't spend an hour on workarounds.

2. **The whole first breakdown rested on 240×180 thumbnails at 1 frame per second**
   - Cause: without the file, the only picture source was the storyboard sprites (240×180 at 1 fps, and 48×27 at about 2 fps); every sound statement came from a vision model.
   - Next time: if you must work from storyboards, label the result a draft, give its precision (here ±0.25 s), and list what it cannot say (cut-to-sound sync, loudness, tempo, shots under 0.4 s). Measure before anyone builds a template on it.

## Reading it

3. **Never trust a vision model's account of timing, sync, fades or silence.** On this film it got all of these wrong:

   | It said | The file |
   |---|---|
   | the notification sound is in sync with the banner | the sound plays about 0.5 s before, over an eye shot |
   | the ringtone is in sync with the call banner and runs into the next shot | it starts in the shot before and stops on the banner's first frame |
   | after Enter, a hard cut to silence for about 1.5 s | about 1.3 s of very low room tone (−35 to −44 dBFS); the film has no true silence anywhere |
   | the sounds layer up from 28.5 s to a peak on the slam | one riser from 18.3 s, 13 s long, cut 50–90 ms after the sweep cut; the impacts come after a dip |
   | the URL fades in | it appears whole in one frame |
   | the outro is about 60 BPM, major key | no measurable tempo; major or minor can't be told |
   | the piano enters at 40 s (or 44 s) | the first chord is at 43.25 s, on a cut |
   | a pulse of about 120 BPM at 19–24 s | only the 60 BPM tick |
   | the film is 16:9 | 4:3 (1920×1440) |
   | the ticks start at 0 s (or at 4 s) | 2.0 s, steady from 4.0 s |

   It also read small UI text wrongly ("Untitled — Notes").
   - Cause: a model watching a whole film describes what such films usually do, and says it with the same confidence as what it heard.
   - Next time: use the model only for what a measurement can't name (is this onset a bell or a click?), and only on a short isolated clip. Everything about time, level, sync, fades and silence comes from measuring.

4. **Storyboard timing is ±0.25 s, and fast shots fall through it**
   - The thumbnails gave 37 shots, mean 1.37 s, a collapse of 8 shots at 0.51 s. The file has 39 shots, mean 1.30 s, and a collapse of 10 shots at 0.41 s; the two missing shots were 0.29 s and 0.17 s long. Cut times were off by 0.12 s on average and up to 0.26 s.
   - Absolute brightness from compressed thumbnails was wrong too (the beam's max luma read 241, it is 212), though the curve's shape was right.
   - Next time: from thumbnails, report shot counts as "at least", and use them for content and order only.

5. **A "1-second grid" was found in data that couldn't show one**
   - Cause: the first breakdown reported 8 of 9 loop shots as "1.0 ± 0.05 s" from ±0.25 s data, and, with a 1-per-second tick from the vision model, inferred that the cuts follow the tick. Measured: 1 of the 9 is within ±0.05 s; 3 of 34 cuts are within one frame of a tick, and chance gives 2.9.
   - Next time: don't state anything finer than the data's precision. Compare every "cut on X" claim with the chance baseline; with dense sound design (166 onsets here), random cuts already land within 50 ms of an onset 9.7 times out of 38.

6. **The cut detector found three cuts that weren't**
   - A light switching on inside the shot (the kettle LED), the launcher's text changing, the URL appearing in one frame.
   - Next time: always do the second pass: look at the before/after frames of every candidate (`verify_cuts.py`), delete the false ones from `cuts.txt`, then rerun the rest.

7. **Measure the master, not the platform's copy, and say which you measured**
   - The YouTube decode peaks at +0.5 dBTP; that is the transcode, not a clipping master. The metadata said 24 fps; the file is 23.976.
   - Next time: for a reference, record the format you measured (here VP9/H.264 and Opus/AAC from YouTube). For your own film, measure your own export.

## Turning it into rules

8. **Some rules failed on the reference itself**
   - The first template said: loop shots on a 1 s grid; an eye close-up in every three shots; the still before the product is the second-longest shot. Measured: loop shots run 0.50–1.88 s; three shots in a row (notification, kettle, drink) have no face; the still is the fourth-longest (after the beam 5.13 s, the typewriter 4.21 s and the opening 3.88 s). Even our first corrected spec said loop shots must be 0.5–1.4 s, which four of the reference's own loop shots break.
   - Next time: run the spec checker on the reference's measurement before using the spec. A rule the reference breaks is wrong.

9. **"Silent" was the wrong word for the quiet parts**
   - Cause: the vision model said "silence", and the repo's own checklist says silent beats should be truly silent. In this style there is no true silence; the drop after Enter is a floor 15–25 dB under the median.
   - Next time: measure the floor in dBFS and write the number. Don't apply the "truly silent" checklist item to this style.

10. **The collapse action was misread**
    - From thumbnails it looked like a hand slamming the desk. Frame by frame, the glass is already falling in the first frame and a hand sweeps across, knocking the clock over.
    - Next time: describe physical actions from consecutive full-rate frames, because the impact sounds go on those frames.

11. **The notification's timing is the grammar, not a detail**
    - The sound comes first, the eye reacts, then the banner. This reaction shot is likely why the eye close-ups don't feel repetitive [inferred]. The first breakdown, trusting "in sync", would have cut the reaction out.
    - Next time: before writing the template, look at a spectrogram of every key event (the notifications, the collapse, Enter, the outro) next to the cut list.

12. **Measured, observed and inferred got mixed**
    - Cause: the first breakdown marked what it had seen and what the model said, but its template and prompts dropped the marks, so guesses became rules.
    - Next time: keep the marks all the way into the prompts and the spec; a rule built on an inference says so.

## Reproducing (expected from the analysis; not yet tested)

13. **A still-light shot needs first- and last-frame control**
    - The beam shot is 5.13 s in a near-black room, a person who must match every other shot, one light rising over 3.5 s, and no other change. Image-to-video models tend to drift exposure, move the camera, switch on other lights and change the face over that length.
    - Next time: make the first (near black) and last (beam lit) frames as stills from one seed and composition, generate with both, and check the max-luma curve against the reference (31 → 55 → 121 → 178 → 205 → 212). If it drifts, do the ramp in code between the two stills inside the shot.

14. **Restraint is the hardest rule to keep**
    - Even the first breakdown, after saying "no voiceover is what makes this work", offered an optional voiceover line. Writers and models both want to add a caption, a line, a second feature on screen, a confirmation state after Enter.
    - Next time: write the restraint into the system prompt as hard rules (no voiceover, no caption, one feature, product under 2 s) and check them in `spec.json` (`vo_words: 0`, `subtitles: 0`, `product_ui_appearances: 1`). If the brief needs more, pick another style.

15. **One face across about twenty GEN shots in low light**
    - Consistency, dark exposure and shallow focus together are where generators fail most. About eight of the shots are the same eye.
    - Next time: one fixed character text in every prompt; three or four approved style frames before batch work; generate the eye setup a few times and cut every eye shot from those takes.

16. **Text and timing go in code**
    - Every letter on screen has to be exact, and the typed letters, banners and URL have to land on exact frames.
    - Next time: render all UI in HTML/GSAP frame by frame. GSAP's `fromTo` renders immediately by default, so a seek to 0 shows text that should appear later: start hidden in CSS and show it with `tl.set` at its time.

17. **Music models place their own chords**
    - The chords must land on two cuts in free time.
    - Next time: generate the cue as material, measure its onsets, and move each chord onto its cut, or generate single chords and place them.

## What to do from the start next time

1. Get the real file. If one machine is blocked, use another.
2. Run `tools/measure/cuts-density/` on it, check the cuts by hand, run it again (`template/README.md`).
3. Write the shot list from the measured cuts, then add content from frames. Mark each claim measured, observed or inferred.
4. Look at a spectrogram of every key event before writing a sound rule.
5. Ask a vision model only narrow questions about short clips, and check every answer against a measurement.
6. Write the spec, then run it on the reference. Fix every rule the reference fails.
7. Only then write the prompts, with the corrections in them.
8. When you make a film, measure your own cut with the same scripts and compare it with the same spec.
