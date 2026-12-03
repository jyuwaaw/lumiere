# Silent anxiety-to-calm (silent-anxiety-to-calm)

**English** | [中文](STYLE.zh.md)

Reference: "Raycast Focus: Enter Flow State", YouTube channel Raycast, 51 s, published 2025-01-16, <https://www.youtube.com/watch?v=ykaj0pS4A1A>. Linked only; nothing from it is in this repo.
Made with it: not yet (reverse-engineered from the reference film).

A live-action emotional reversal with no voiceover and no subtitles. One person, at night, fails to do one thing. Distractions get worse and the cutting gets faster until she breaks. Then a still beat, one keystroke, the product on screen once for under two seconds, and the whole world goes dark except for one beam of light on her. It suits a product that sells a state (focus, quiet, control) whose effect can be shown as one image.

Every number below is marked:

- **[measured]**: measured on the real file (1920×1440, 23.976 fps) with the scripts in `tools/measure/cuts-density/` at the repo root, cuts checked by hand.
- **[observed]**: seen on frames, not measured.
- **[inferred]**: our reading of why. Treat it as a guess.

Where the first breakdown (made from 1 fps YouTube storyboard thumbnails and a vision model, before the file could be downloaded) and the measurement disagree, this page follows the measurement. `LESSONS.md` lists what changed.

## Keywords

- **Form**: seven acts in 51 s; 4:3; hard cuts only; locked-off camera, all movement comes from the subject; no voiceover, no subtitles, no slogan.
- **Texture**: a dark attic study at night; amber practical lamps against cold white screen light; film grain and halation; extreme close-ups of one eye; real, recognisable third-party notifications; a blank document and a blinking cursor; a brass alarm clock; at the end, an analogue object (a typewriter).
- **Story**:
  1. Late at night, one person stands alone at a desk, tired.
  2. She tries to write. The page stays blank. Eye, cursor, clock, eye.
  3. Distractions get worse, each one real: a work message asking for the very text she can't write, then ones she makes herself (the kettle, a drink), then a personal call, then its consequence (a missed call).
  4. Everything flashes back at once and she sweeps the desk; a glass and the clock go over.
  5. She sits still. One keystroke.
  6. The launcher opens; she types one word; the one command rises to the top; Enter.
  7. The room goes black. One beam of light fades up on her, small in the frame. Her face, calm.
  8. A typewriter on a desk, the URL in one line, the logo on black.
- **The soul**: **the pain and the demo are the same thing.** The image of the product's effect (every light out but one) removes exactly the distractions the film spent 36 seconds piling up. The product is on screen for 1.8 s and shows one command; the rest is feeling. If you need a voiceover, a caption or a second feature to make it understood, this is the wrong style.

## Mood

Whose point of view? Hers, from inside the night. The audience should feel the pressure in their own body, then the drop into quiet.

| Section | Time (s) | Feeling | Sound (no music until the transformation) |
|---|---|---|---|
| Setup | 0–6.3 | alone, late, tired | room tone, a clock ticking once a second |
| Problem loop | 6.3–28.3 | stuck, interrupted, rising pressure | ticks, typing, notification sounds that arrive before their banners; from 18.3 s a riser that climbs for 13 s |
| Collapse | 28.3–32.4 | overload, then a break | the riser at its loudest, cut off just after the sweep cut, a short dip, then impacts |
| Still and summons | 32.4–36.3 | numb, then decided | low floor, a repeat of the work notification, three last ticks, two key presses |
| Product | 36.3–38.1 | one small action | one click per typed letter, Enter on the cut |
| Transformation | 38.1–44.9 | quiet, then calm | about 1.3 s of very low room tone, a singing bowl, the quietest second of the film, then the first chord |
| Sign-off | 44.9–50.8 | settled | sparse chords in free time, a short sound on the logo, fade |

## Act structure

[measured] 38 hard cuts, 39 shots. Mean shot 1.30 s, median 1.00 s, shortest 0.166 s (4 frames), longest 5.131 s. No dissolves.

| Act | Time (s) | Length (s) | Share | Shots | Mean / median shot (s) |
|---|---|---|---|---|---|
| 1 Setup | 0–6.256 | 6.26 | 12.3 % | 2 | 3.13 |
| 2 Problem loop | 6.256–28.278 | 22.02 | 43.4 % | 20 | 1.10 / 1.04 |
| 3 Collapse | 28.278–32.407 | 4.13 | 8.1 % | 10 | 0.41 / 0.40 |
| 4 Still and summons | 32.407–36.286 | 3.88 | 7.6 % | 2 | 1.94 |
| 5 Product | 36.286–38.121 | 1.84 | 3.6 % | 1 | 1.84 |
| 6 Transformation | 38.121–44.878 | 6.76 | 13.3 % | 2 | 3.38 |
| 7 Sign-off | 44.878–50.759 | 5.88 | 11.6 % | 2 | 2.94 |

Key moments [measured]: riser starts 18.3 s (36 %), collapse 28.3 s (56 %), still 32.4 s (64 %), **product UI first frame 36.286 s (71.5 %)**, cut to black 38.1 s (75 %), URL 46.65 s (92 %), logo 49.09 s (97 %).

Before the product: 34 shots, mean 1.07 s. From the product on: 5 shots, mean 2.90 s. Cuts per 5 s: 1, 3, 4, 5, 5, 7, 7, 3, 2, 1.

For another length, scale the acts by share and keep the shot lengths: add or drop shots [inferred].

## Shot grammar

Full shot list with times and prompts: `prompts/shots.md`.

| Time (s) | Shot |
|---|---|
| 0–6.26 | A wide shot of the dark study, her alone at the desk (3.88 s), then a close-up rubbing her neck (2.38 s) |
| 6.26–28.28 | The loop: blank document, clock, eye, cursor, typing hands, eye, work notification, kettle, drink, two medium shots, hands, blank page, eye, blank page, eye glancing away, call banner, cursor, eye, missed-call banner |
| 28.28–32.41 | Two extreme macros of the screen (0.50, 0.54 s), six flashes of the earlier motifs at 0.17–0.50 s (clock, a notification, the eye, the clock face), an eye (0.38 s), then the sweep (1.00 s) |
| 32.41–36.29 | Medium profile, completely still (3.50 s); keyboard macro, a shortcut pressed (0.38 s) |
| 36.29–38.12 | The launcher: one word typed, the command rises to the top row, Enter = cut to black |
| 38.12–44.88 | The beam: room near black, one beam fades up on her (5.13 s, the longest shot); her face, calm, lit from above, no screen (1.63 s) |
| 44.88–50.76 | A typewriter on a dark desk, nobody at it; the URL appears in one frame (4.21 s); the logo on black (1.67 s) |

Rules:

- **Hard cuts only, camera locked off** [measured cuts, observed camera]. Light changes happen inside a shot (the kettle LED, the beam), never as a transition.
- **The loop is irregular** [measured]. Loop shots run 0.50–1.88 s, median 1.04 s. There is no 1-second grid: of nine consecutive shots at 19.6–28.3 s only one is within ±0.05 s of 1.0 s. The cuts do not follow the clock tick either: 3 of 34 cuts land within one frame of a tick, and chance gives 2.9.
- **Three-beat cycle** [observed]: the task (blank page, cursor) → her eye → time (clock) or a distraction. An eye or face close-up comes about every fourth shot (5 eye shots among the 20 loop shots).
- **Brightness strobe** [measured]: the screen shots are the brightest frames of the film (mean luma 131–165 of 255) and alternate with the eye shots at 36–48.
- **Distractions escalate** [observed]: work (a message asking for the copy she is failing to write; the text of the notification tells the audience what the task is) → herself (kettle, drink) → personal (a call) → consequence (missed call). They are real third-party UIs, readable at a glance.
- **A notification is heard before it is seen** [measured]: the sound starts about 0.5 s before the banner, over a short eye shot that reacts to it; a ringtone stops on the banner's first frame.
- **Collapse** [measured]: 10 shots, mean 0.41 s, three of them 4 frames long. Each earlier motif comes back once, with an extreme macro (the cursor at subpixel level) [observed]. It ends on one body action: a hand sweeps the desk, a glass already falling in the first frame lands, the brass clock is knocked over [observed]. It is a sweep, not a slam.
- **The still** [measured]: 3.50 s without movement right before the product. It is the fourth-longest shot, not the second.
- **The product once** [measured]: 1.84 s at 71.5 %. One word typed, one key sound per letter; after the first letter the command is already in the list and it reaches the top row by the third. Other features pass by as result rows [observed]. No confirmation screen: Enter is a cut to black.
- **The transformation is the longest shot** [measured]: 5.13 s. It opens already near black (max luma 31 at 38.5 s) and the beam rises over about 3.5 s (55 → 121 → 178 → 205 at 39–42 s), then holds about 1 s (212 at 43 s). Mean luma stays at 7–11.
- **The calm is darker than the pain** [measured]: after the product, shot luma is 37 (launcher), 7 (beam), 25, 25, 1 (logo).
- **Sign-off** [observed]: an analogue object that means "one thing at a time" [inferred], nobody at it; one line of white lowercase serif text, centred, about a third of the frame wide; then a small icon-only logo, centred on black, about 5 % of the frame wide. The URL appears whole in one frame, no fade [measured].

## Look recipe

- **Format** [measured]: 4:3, 1920×1440, 23.976 fps (24000/1001). Render at 24000/1001, not 24.
- **Two light worlds** [measured mean colours]: room shots amber, red > green > blue (e.g. #322922); screen shots cold white with a green-cyan cast (e.g. #8d9794). Shadows crushed.
- **Grain and halation** on the practical lamps [observed on frames; not measured].
- **One brand colour in the set before the product** [observed]: red hair, red desktop wallpaper at the edge of the screen shots, red cursor, a red chair, the typewriter's red ribbon, then the red launcher window. It shows about 30 s before the product.
- **UI three ways** [observed]:
  1. angled macro on a real screen, shallow focus, for notifications;
  2. flat, full-frame, no perspective, for the blank document, cursor and launcher;
  3. extreme macro down to the RGB subpixels.
  No arrows, highlight boxes or motion-graphics UI.
- **Text on screen**: UI text only, plus one URL at the end. No title card, no caption [observed].
- **Character**: one person, never speaks, no second person on screen; the others exist only as names in UI text [observed]. Write one fixed description and repeat it in every prompt (`prompts/shots.md`).

## Sound recipe

All from the measurement of the real file. Full timeline and prompts: `prompts/sound.md`.

- **No melodic music for the first 77 %** [measured]: before the singing bowl at 39.4 s there is no sustained harmony line, only sound design and one high sustained tone inside the riser.
- **The tick is a separate layer** [measured]: a clock at 60.06 BPM (period 0.999 s), steady 4.0–29.0 s (2.0 and 3.0 s also on the grid). It returns three times in the still (33.75, 34.75, 35.75 s) about 0.25 s ahead of the old phase, and stops after 36 s. Cuts do not follow it. It is there to press on the audience [inferred].
- **Level curve** [measured, RMS]:

| Time (s) | Level (dBFS) | What |
|---|---|---|
| 0–15.5 | about −18 | room tone and ticks |
| 15.5–18.3 | drops to about −33 | kettle and drink |
| 18.3–31.4 | climbs from −33 to −3 | one continuous 13 s riser; 50 ms peak at 31.30–31.42 |
| 32.5–38 | about −37 | the still and the product |
| 38.1–39.4 | −35 to −44 | low room tone after Enter, not silence |
| 39.4 | −11 peak | singing bowl, then decay |
| 42.3–43.2 | −50 to −53 | the quietest second of the film |
| 43.25 on | chords | the first lands on a cut |
| about 46.0 | −6 | the loudest point after the product |
| last 1.6 s | fade to −50 | |

- **No true silence anywhere** [measured]: no stretch of 0.25 s or longer below −54.7 dBFS.
- **Notifications lead** [measured]: the work notification (a four-note knock around 1 kHz) plays 13.50–13.95 s, starting 30 ms into the eye shot and ending as the banner cuts in at 14.01. The same sound comes again at 32.50–33.0 s in the still. The ringtone runs 23.45–24.19 s, from inside the previous shot, and stops on the banner's first frame (24.191): full band −13 → −21 dBFS, above 2 kHz −40 → −70.
- **The collapse** [measured]: cut to the sweep at 31.406; the riser is cut 50–90 ms later (−3 → −20 → −38 dBFS); a dip of about 150 ms; then the glass lands (about 31.66) and the clock goes over (31.72–31.80), at −8 / −9 dBFS. One more impact on the cut to the still (32.407, +20 ms, +10.9 dB). The impacts do not end the riser; the cut does.
- **One key, one sound** [measured]: two key presses for the shortcut (36.11, 36.26 s; the second on the launcher's first frame), then five keystrokes for five letters (36.54, 36.75, 36.95, 37.13, 37.26 s), then the Enter click on the cut to black (38.10 s, −20 ms, +13.6 dB).
- **After Enter, a low floor, then the bowl** [measured]: about 1.3 s of very low room tone (15–25 dB under the film's median level of −19.7 dBFS), then a singing bowl at 39.40 s.
- **Chords on cuts, free time** [measured]: the first chord lands on the cut to the calm face (43.25 s, +42 ms, +26.4 dB), right after the quietest second; the second lands on the cut to the typewriter (44.84 s, −40 ms). Later onsets (45.21, 45.98 s) are irregular. There is no measurable tempo after the product, and the key can't be read from the chroma (it is not measurably major).
- **The URL has no sound** [measured]: the nearest onset is a chord 0.7 s earlier. **The logo has one** (49.1 s, +10 to +54 ms, +13.6 dB).
- **Loudness** [measured]: −14.6 LUFS integrated, LRA 17.9 LU, true peak +0.5 dBTP on the YouTube decode (the master peaks near 0 dBFS). Keep the range wide; don't compress it flat. For your own master, keep true peak at or below −1 dBTP [inferred].

## Pipeline

Nothing has been made in this style yet. This is the plan the analysis supports.

1. **Brief**: product, the one pain, three features (the first is the main one), length, the brand colour, URL. Write one sentence "pain X → in the picture, Y is removed". If you can't, the product doesn't fit this style.
2. **Storyboard**: `prompts/storyboard_system.md`, three versions, each with a `spec.json`.
3. **Check by script**, not by eye: compare each `spec.json` with the spec below; take the version with the fewest violations; rewrite a failing shot rather than fudging numbers.
4. **Freeze anchors**: the character text, the style suffix, three or four style frames approved by a person, the full fictional UI text (names, messages, the URL). Record model, seed and version.
5. **Produce by method**:
   - **GEN** (image, then image-to-video): every shot of the person, the room and objects. Generate longer than the cut and trim. The beam shot needs first- and last-frame control (`LESSONS.md`).
   - **CODE** (HTML/GSAP rendered frame by frame, with alpha): every piece of text on screen, every notification and banner, the blank document and cursor, the launcher and its typing, the subpixel macro, the URL and the logo. A generator never writes a letter.
   - **MIX**: a GEN plate with a CODE layer on it. The angled notification macros are CODE UI given a 2.5D tilt, depth-of-field blur and grain; the typewriter shot is a GEN plate with the CODE URL.
   - Rebuilt third-party UI belongs to its owner; check you may show it before you publish.
6. **Sound**: build the timeline in `prompts/sound.md`. Place every accent by its attack on the cut or event frame.
7. **Assemble** at 24000/1001 with ffmpeg; put the master mix in last with `-c:v copy`.
8. **Measure your own cut** with the same scripts that measured the reference (`template/README.md`) and compare it with the spec. Pick a cover and fix it as the first frame before publishing.

### Spec (machine-checkable)

For a 51 s master. Ranges are what a cut in this style should hit; the reference's own measurement passes every line.

```json
{
  "B_silent_reversal": {
    "master_s": 50.76, "fps": "24000/1001", "aspect": "4:3",
    "shots": [36, 42], "mean_shot_s": [1.1, 1.5], "transitions": "hard_cut_only",
    "problem_loop_share_pct": [40, 46], "problem_loop_shot_s": [0.5, 1.9], "problem_loop_median_s": [0.9, 1.1],
    "cuts_on_tick": false,
    "collapse_shots": [8, 12], "collapse_median_s": [0.3, 0.5], "collapse_min_frames": 4,
    "still_shot_before_product_min_s": 3,
    "product_ui_first_pct": [70, 75], "product_ui_max_s": 2.0, "product_ui_appearances": 1,
    "longest_shot": "transformation", "longest_shot_min_s": 5,
    "post_product_mean_s": [2.5, 3.5], "resolution_brightness_lt_problem": true,
    "sfx_leads_notification_banner_s": 0.5, "ring_stops_on_banner_cut": true,
    "riser_start_pct": [33, 39], "riser_cut_after_collapse_cut_ms": [50, 90], "riser_dip_ms": 150,
    "accent_on_cut_tolerance_ms": 60,
    "trigger_click_on_cut": true, "low_floor_after_trigger_s": 1.3, "low_floor_dbfs": [-44, -35],
    "true_silence": false,
    "melodic_music_before_pct": 70, "music_tempo": "free", "chords_on_cuts": true,
    "quiet_before_first_chord_s": 1.0,
    "url_appears": "one_frame", "brand_text": "url_only", "logo_last_s_max": 2,
    "vo_words": 0, "subtitles": 0,
    "lufs": -14.6, "lra_lu_min": 15
  }
}
```

| Key | Reference [measured] |
|---|---|
| shots, mean | 39, 1.302 s |
| problem loop share, shot range, median | 43.4 %, 0.50–1.88 s, 1.04 s |
| cuts on tick (±1 frame) | 3/34, chance 2.9 |
| collapse shots, median, shortest | 10, 0.40 s, 4 frames |
| still before product | 3.50 s |
| product first, length | 71.5 %, 1.84 s |
| longest shot | transformation, 5.13 s |
| mean shot after product | 2.90 s |
| notification sound lead | about 0.5 s |
| riser start, cut after collapse cut, dip | 36.0 %, 50–90 ms, about 150 ms |
| Enter click to cut, low floor | −20 ms, 1.30 s at −35 to −44 dBFS |
| chords to cuts | +42 ms, −40 ms |
| logo | last 1.67 s |
| loudness | −14.6 LUFS, LRA 17.9 LU |

## Cost reference

Rough counts for one 51 s film; nothing has been spent yet.

- Style frames: 3–4 stills, approved before anything else.
- GEN: about 22 distinct shots (most collapse shots can be cut from loop clips). One still each, then image-to-video at 2–3 takes: about 25 stills and 50–70 clips. The beam shot alone: 2–3 segments, 3–4 takes each.
- CODE: about 10 renders (blank document, cursor, three banners, subpixel macro, launcher typing, URL, logo, menu bar).
- Sound: 15–20 effects, one riser, one bowl, an end cue or separate pad and chord takes (3–5 takes).
- Measuring: two passes of `tools/measure` on the reference, then two per cut of your own (the second after hand-checking the cuts).
