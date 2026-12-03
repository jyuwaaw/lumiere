# UI command macro (ui-command-macro)

**English** | [中文](STYLE.zh.md)

Reference: "Introducing Linear Agent", channel Linear, 55 s, published 2026-03-24, https://www.youtube.com/watch?v=mRql2VJ99gM (linked only; no frames, audio or contact sheets from it are in this repo).
Made with it: not yet (reverse-engineered from the reference film).

A software launch film shot entirely inside the product UI, with no voiceover and no subtitles. The UI is treated like an object in product macro photography: a tilted plane in 3D, a very thin band of focus, near-black, colour only from status icons. One user asks the product's agent two things, and the film shows what it finds and what it makes. It suits a product that is itself an agent or a chat, whose value is what it produces, shown to people who already know the interface.

How sure each number is:

- **(measured)**: computed from the 3840×1920 60 fps master with ffmpeg, librosa and the scripts in [`tools/measure/cuts-density/`](../../tools/measure/cuts-density/).
- **(observed)**: seen directly in frames or on the spectrogram.
- **(inferred)**: our judgement, not direct evidence.
- Anything marked **recommended** is our choice for a new film, not a property of the reference.

## Keywords

- **Form**: 2:1 frame; 10 shots, all hard cuts: 8 UI shots of 3–8.5 s each, then a 4-word tagline card and a logo on black. No voiceover, no subtitles, no title cards, no cursor, no hands, no people, no device frame.
- **Texture**: a dark desktop app rendered as a flat plane lying in 3D space, seen from a steep oblique angle, with very shallow depth of field and a vignette. Grey UI on near-black; the only colour is the yellow, green and orange of status icons. Body text in an Inter-like sans; diagram labels and field names in a monospace.
- **Story**:
  1. Shot 1: a corner of the app and a blank document with a generic title. Nobody has written it yet.
  2. The agent's entry button appears, opens into an input box, and prompt 1 is typed: a "find" request.
  3. The answer streams in: one sentence with a number, then a list of real-looking issues.
  4. Prompt 2 is typed: a "make" request that only makes sense after answer 1.
  5. Hard cut back to the blank document from shot 1. It gets a new title and fills with an overview, a table, a sequence diagram.
  6. One wide shot shows the whole app with the finished document and the chat beside it.
  7. Closest, brightest shot: the agent says what it made, refers back to answer 1, and hands control back.
  8. Tagline card ("<Brand>. <three-word promise>."), then the logo.
- **The soul**: **almost every shot starts nearly empty and fills within the shot, and the cut empties it again.** The film breathes empty → full → cut → empty, not by cutting fast. The pain is never said: it is the blank document and the evidence the agent finds. The feature is never named or listed; the agent's output is the only proof. If a shot needs a caption to make sense, the scenario is wrong.

## Mood

Whose point of view? The user at their own desk, who is never seen; they speak only through the two prompts. The audience should feel "it knows my workspace, and it does the work", with calm confidence, not hype.

| Act | Time (s) | Length | Share | Feeling | Music direction |
|---|---|---|---|---|---|
| 0 Setup | 0.00–3.05 | 3.05 s | 5.6 % | quiet, familiar, a small open question (a blank doc) | pad fades in from silence; no effects |
| 1 Ask → find | 3.05–17.10 | 14.05 s | 25.6 % | "it's here", then curiosity paid off | first sub-bass boom as the entry appears; steady drone, C centre (inferred); soft key clicks |
| 2 Command → make | 17.10–40.62 | 23.52 s | 42.9 % | competence, quiet awe at the depth | harmony lifts to an Eb/Bb colour (inferred), still no rhythm; the low end thins out before 40.6 s |
| 3 Report back | 40.62–45.10 | 4.48 s | 8.2 % | satisfaction; control handed back | second sub-bass boom exactly on the cut |
| 4 Brand | 45.10–54.85 | 9.75 s | 17.8 % | calm, settled | soft low swell on the tagline, back to C (inferred), 4.5 s fade |

Act times and shares are measured from the cuts. The harmonic centres come from chroma averages over an ambient pad and are only an estimate.

**Information density** (measured: share of strong-edge pixels, Sobel > 60, per second) is a sawtooth: almost every shot starts near zero and climbs. Shot 5 goes from 0.8 % to 10.5 %, shot 6 from 0.7 % to 7.8 %. Over the whole film it runs low (0–11 s), high (12–21 s), dips and rises again (22–44 s, the longest plateau), then near zero for the last 10 s.

Density is not readability. The wide shot (7) is the densest but its text is only texture; the reply close-up (8) has medium density but the largest, brightest type. **Put the line that must be read in the most readable shot.**

## Shot grammar (54.85 s, reference)

Cut times measured to the frame: 3.050 / 11.250 / 17.100 / 21.950 / 29.733 / 35.067 / 40.617 / 45.100 / 50.400 s. Mean UI shot 5.64 s; mean of all 10 shots 5.49 s, median 5.32 s.

| # | Time (s) | Picture (observed) | Camera (observed; angles inferred) | Reveal | Sound (measured) | Job |
|---|---|---|---|---|---|---|
| 1 | 0.00–3.05 | Top-left corner of the app: window buttons, sidebar, breadcrumb, a blank doc titled "Project spec" | steep oblique, plane receding up and right; sidebar out of focus; very slow drift | title goes from dark and soft to bright and sharp (0–1.5 s) | pad fades in, −40 → −33 dBFS RMS; no effects | setup; the blank artifact is the hook |
| 2 | 3.05–11.25 | Bottom-right corner: a pill button "Ask Linear" appears (3.6 s), opens into an input box (4.9–6.0 s), prompt 1 typed (6.8–10.1 s), sent (10.5 s) | close-up, same oblique; almost still, slight upward drift | button appears, box expands, typing at about 11 chars/s | **sub boom at 3.55 s** (< 100 Hz −36 → −19 dB, −10 dB at 4.8 s, gone by 5.5 s); key clicks 7.5–10.2 s; send at 10.54 s | the feature's entrance and the first task |
| 3 | 11.25–17.10 | Chat panel: user bubble, a one-line answer with a number, then ten issue rows (ID, status icon, title, avatar) | panel's top-left nearest the lens; slow push-in, tilting down with the list | rows coalesce from scattered pixels, one after another | one very quiet UI tick at 11.70 s, then only the pad | first payoff: it found the problem in your own data |
| 4 | 17.10–21.95 | End of the list, "Show 3 more issues", input box; prompt 2 typed (17.6–20.2 s), sent (20.6 s); bubble flies up with motion blur | close-up at the bottom, nearly still | typing at about 20 chars/s, **twice as fast as prompt 1** | key clicks 17.8–20.3 s, send at 20.55 s | second task: from "find" to "make"; faster typing lifts the pace |
| 5 | 21.95–29.73 | **The same doc as shot 1**: title deleted (22.5 s), new title typed (23–24 s), then an overview paragraph and an "At a glance" table | close on the title, pulling back and tilting down as content grows | particles plus blur-to-sharp; table rules draw on | no effects | payoff of shot 1: the agent writes the doc |
| 6 | 29.73–35.07 | A sequence diagram in the doc: four node cards top and bottom, seven message lines with monospace labels | **steepest angle of the film**, near isometric; slow diagonal track; focus follows the line being drawn | lines draw on, labels type in | no effects, pad only | proof of depth; the most "engineer" shot |
| 7 | 35.07–40.62 | **The only wide shot**: whole app window; the doc scrolls through data model, metrics, instrumentation, risks; the chat panel floats on the right with both rounds | **flattest angle**, almost frontal; slight downward move; vignette | document scrolls | a harmonic change at 38.3 s; low end at its quietest (−40 dB) at 40.4 s | the whole product, not a demo fragment |
| 8 | 40.62–45.10 | Biggest close-up: prompt 2 bubble; reply "I created the PRD around the issues you surfaced." (41.5 s); a doc card (42 s); "What can I help with next?" (43.4 s) | **biggest jump in scale**: from the widest to the closest; brightest shot (mean 22/255 vs 10–18 elsewhere) | three parts appear about 0.8–1.4 s apart | **second sub boom at 40.60 s, on the cut**, until 42.4 s; quiet UI ticks at 41.5 and 43.4 s | report back, callback to round 1, control handed back |
| 9 | 45.10–50.40 | Black. "Linear." then "At your command." | static centred card | brand word blur → sharp (45.17–45.67 s), faint lavender-blue glow (45.8–46.7 s); promise wiped in left to right with a soft edge (47.2–48.0 s) while the line slides left to stay centred | low swell at 45.15 s (−45 → −30 dB, gone by 46.2 s) | the tagline echoes "you command, it does" |
| 10 | 50.40–54.85 | Black, centred logo | static | none | no effects; music fades −41 → below −64 dB | signature; no URL, no call to action |

What the reference does not show: the product name in its own title ("Linear Agent") never appears in the film. The UI label ("Ask Linear") and the tagline carry the brand. The call to action is only in the video description.

### Fill-in script

Variables: `{BRAND}`, `{ENTRY}` (the entry's UI label), `{WORLD}` (the fictional customer's domain), `{BLANK}` (title of the blank artifact), `{Q1}` (4–6 words, a "find" verb), `{EVIDENCE}` (8–10 items, 4–7 words each), `{A1}` (one sentence with one number, the same topic words as `{Q1}`), `{Q2}` (8–11 words, a "make" verb, depends on `{A1}`), `{TITLE}`, `{SECTIONS}` (3–5), `{DEPTH}` (a sequence, architecture or flow diagram), `{A2}` (must refer back to `{A1}`), `{FOLLOWUP}`, `{PROMISE}` (2–3 words).

| # | 55 s | Share | Picture | Rule |
|---|---|---|---|---|
| 1 | 3.0 s | 5.6 % | corner of the product, `{BLANK}` | silent start, pad fades in; only `{BLANK}` is in focus |
| 2 | 8.2 s | 15.0 % | `{ENTRY}` appears → expands → `{Q1}` typed → sent | first sub boom as the entry appears; about 11 chars/s; send sound ends the shot |
| 3 | 5.9 s | 10.7 % | `{A1}` + `{EVIDENCE}` coalesce row by row | status colours are the only colour; `{A1}` repeats `{Q1}`'s topic words |
| 4 | 4.9 s | 8.8 % | end of list + `{Q2}` typed → sent, bubble flies up | about 20 chars/s |
| 5 | 7.8 s | 14.2 % | the same frame as shot 1: `{BLANK}` deleted → `{TITLE}` typed → sections grow | must be shot 1's layout (setup/payoff); pull back as it fills |
| 6 | 5.3 s | 9.7 % | `{DEPTH}` draws on | steepest angle, thinnest focus, monospace labels, no effects |
| 7 | 5.6 s | 10.1 % | the only wide shot: whole window, artifact scrolling, `{ENTRY}` panel beside it | flattest angle; quietest low end at its end |
| 8 | 4.5 s | 8.2 % | close-up: `{A2}` + artifact card + `{FOLLOWUP}` | second sub boom on the cut; largest, brightest type |
| 9 | 5.3 s | 9.7 % | black: `{BRAND}.` blur → sharp, then `{PROMISE}.` | low swell |
| 10 | 4.5 s | 8.1 % | black: logo | still; music fades out |

Other lengths: for 45 s, cut shot 2 to 6 s, shot 5 to 6 s, shot 6 to 4 s. For 30 s, drop shot 6, cut shot 7 to 3 s, and merge 9 and 10 into one card (tagline 2.5 s, then the logo). For 75–90 s, add a third round that builds on round 2 ("split the plan into issues and assign them"), never an unrelated feature.

An invented example dataset (a fictional ferry-booking app) is in [`template/README.md`](template/README.md#example-dataset-invented).

## Look recipe

- **Master**: 3840×1920 (2:1), 60 fps (measured). Social cuts at 9:16 or 1:1 are made separately; compose the master for 2:1.
- **Camera**: the UI is one flat plane under a CSS `perspective` (or a WebGL camera). Angles below are estimated from frames (inferred), and are the starting values we recommend:

  | Shot type | Plane transform | Move within the shot |
  |---|---|---|
  | establishing (1) | `rotateX(≈50°) rotateZ(≈−25°)` | very slow push-in or drift |
  | input close-ups (2, 4) | same tilt, scale 1.8–2.2× | almost still, slight upward drift |
  | streaming content (3, 5) | same tilt | slow push-in, tilting down with the newest row; shot 5 pulls back as it fills |
  | diagram (6) | steepest: `rotateX(≈60°)`, near isometric | slow diagonal track along the newest line |
  | wide (7) | flattest: `rotateX(≈15°)`, little or no Z rotation | document scrolls; camera drifts down slightly |
  | reply close-up (8) | scale 2.5–3×, brightness +20 % | slight drift |

- **Depth of field**: a thin band of sharp focus across the plane; the rest melts into blur. The focus band follows the newest content (the line being drawn, the row arriving). Build it from 3–5 copies of the plane with increasing `blur()`, each masked to its depth band, or with a depth-aware blur in WebGL (see `template/`).
- **Palette** (measured):
  - background `#000000` / `#080808` / `#101418`, slightly cold;
  - mean brightness of UI shots 10–22 out of 255; the cards 1–3;
  - status colours only: yellow ≈ `#D0B000`, green ≈ `#10A040`, orange-red ≈ `#D05050` / `#D06040`;
  - one non-functional colour in the whole film: the faint lavender-blue glow on the brand word (we suggest about `#8B8CFF` at 30 % fading to 0);
  - a vignette on every UI shot (observed).
- **Reveal techniques** (observed), the only ways content enters a shot:
  1. **Scattered-pixel particles coalescing into text**: the signature effect. Lists, paragraphs and table cells all arrive this way, row by row.
  2. **Blur to sharp**: a line arrives soft and focuses (we use 8 px → 0 over about 0.6 s).
  3. **Line draw-on**: table rules, diagram arrows.
  4. **Typing**: even speed, no human jitter (inferred: this is one sign the UI was rebuilt, not recorded). Prompt 1 about 11 chars/s, prompt 2 about 20 chars/s (from frame times).
  - The sent bubble flies up with a short directional motion blur (about 3 frames).
- **Tagline card**: brand word from heavy blur to sharp in 0.5 s, then a faint glow that fades; the promise wiped in left to right with a soft edge while the whole line slides to stay centred. "Brand." pure white and a little heavier; the promise starts grey and turns white.
- **Logo**: static, centred, on black. No URL.
- **Type**: Inter (or the product's own UI face) for the UI; JetBrains Mono for diagram labels and field names; the tagline in the same sans.
- **Never**: cursor, hands, people, device bezel, reflections, lens flares, colour grading that tints the UI, any colour that is not a status.

## Sound recipe

- **Music**: a beatless ambient pad and low drone (measured: no stable period in onsets or in the < 150 Hz band; only sustained harmonic lines on the spectrogram). No drums, no melody, no vocals. Do not cut to a beat grid; there is none.
- **Accents only on reveals** (measured), two or three in the film:
  - 3.55 s, a sub-bass boom (30–60 Hz) 0.5 s after the cut, on the entry appearing;
  - 40.60 s, a sub-bass boom on the same frame as the cut into the reply close-up;
  - 45.15 s, a low swell under the brand word.
  - The other six cuts are silent. No whooshes.
- **Room before a boom**: the low end is at its quietest (−40 dB) at 40.4 s, just before the second boom (measured). Thin the pad's low end for about a second before each boom.
- **Effects**: three kinds only: soft keyboard clicks (not every character: the reference has about 14 clicks for 36 characters), a soft send "tock", and barely audible UI ticks (panel opens, reply parts appear).
- **Harmony** (inferred from chroma): C centre for the Q&A (3–22 s), an Eb/Bb colour for the making (22–40 s), back to C for the report and the brand.
- **Ending**: 4.5 s fade under the logo.
- **Loudness**: the reference is −28.9 LUFS integrated, −5.3 dBTP true peak, 11.3 LU range (measured). That is very quiet, and YouTube does not turn quiet videos up. **Recommended: about −24 LUFS, true peak at or below −3 dBTP, keep the range around 11 LU.**
- **No voiceover.** The reference has none (transcription returned only `[music]`). A placement that must have a voice is out of this style; `prompts/music.md` has a note if you must.

## Pipeline

Everything in the film is **code**. Image models are used only for style frames, video models only for animatics; neither ever goes into the film, because every frame carries UI text that must be readable and consistent, typing and booms must land on the frame, and the camera is just a plane moving in 3D.

1. **Brief**: product, entry label, one pain, three capabilities, duration, audience. If the audience does not already know the interface, choose another style (see `LESSONS.md`).
2. **Storyboard**: `prompts/storyboard_system.md`, three versions, each with a `spec.json`. Check each against the spec below with a script, not by asking a model; keep the version with the fewest violations.
3. **Dataset**: write every string in the film into one file before animating: prompts, answers, IDs, statuses, table rows, diagram labels, field names. Check that the answer repeats the question's topic words and that the counts add up.
4. **Style frames**: 3–4 stills from an image model (`prompts/style_frames.md`) to agree on the look; optionally one or two animatic clips. Freeze the look.
5. **Build**: the UI in HTML/CSS with 3D transforms and GSAP (or Three.js / WebGL), driven by one timeline that is a pure function of time. Particles on canvas, diagrams in SVG. See `template/README.md` and `template/particles.html`.
6. **Render**: headless Chrome, seek the timeline to each frame and screenshot (1920×960 viewport at device scale 2 gives 3840×1920), several workers in parallel. Export the event list (key clicks, sends, ticks, booms) from the same timeline.
7. **Sound**: the pad (`prompts/music.md`) and effects (`prompts/sfx.md`), placed by the event list; mix to about −24 LUFS.
8. **Encode and measure**: encode, then run `tools/measure/cuts-density/run_all.sh` on your own master and compare with `spec.json`. Put the result in the delivery notes.

### Spec (machine-checkable)

Recommended targets for a 55 s master. When changing length, scale the act lengths and keep the shot-length range; add or drop shots instead of stretching them.

```json
{
  "style": "ui-command-macro",
  "master": { "aspect": "2:1", "size": [3840, 1920], "fps": 60, "duration_s": 55 },
  "shots": 10,
  "ui_shots": 8,
  "card_shots": 2,
  "ui_shot_s": [3.0, 8.5],
  "ui_mean_shot_s": [5.0, 6.0],
  "transitions": "hard_cut_only",
  "vo_words": 0,
  "subtitles": 0,
  "title_cards": 0,
  "entry_first_s_max": 4.0,
  "brand_text_pct_min": 80,
  "logo_last_pct_max": 8.5,
  "wide_shot_count": 1,
  "wide_shot_pct": [65, 74],
  "after_wide": "closest_and_brightest_ui_shot",
  "prompt_rounds": 2,
  "prompt1_words": [4, 6],
  "prompt2_words": [8, 11],
  "typing_cps": { "prompt1": 11, "prompt2": 20 },
  "answer1_repeats_prompt1_topic": true,
  "final_reply_refers_to_answer1": true,
  "blank_artifact_payoff": true,
  "ui_shots_filling_within_shot_min": 6,
  "ui_mean_luma_0_255": [10, 22],
  "non_status_colours_max": 1,
  "cursor_hands_people_bezel": false,
  "tagline_words": 4,
  "sound_accents": [2, 3],
  "accent_on": ["entry_appears", "cut_into_reply_closeup", "tagline"],
  "silent_cuts_min": 6,
  "beat_grid": false,
  "lufs": -24,
  "true_peak_dbtp_max": -3
}
```

What checks each field:

- `shots`, `ui_shot_s`, `ui_mean_shot_s`, `wide_shot_pct`, `logo_last_pct_max`: `cuts.py` → `cuts.txt` (verify every cut by eye with `verify_cuts.py`). `wide_shot_pct` is the wide shot's midpoint: the reference's wide shot spans 63.9–74.1 % with its midpoint at 69 %.
- `ui_shots_filling_within_shot_min`, `ui_mean_luma_0_255`, "closest and brightest": `density.py` per second and per shot. A shot "fills" when its edge density over its first 0.5 s is at most a third of its peak.
- `lufs`, `true_peak_dbtp_max`, `beat_grid` (verdict must not be "sustained beat"), `sound_accents` and `silent_cuts_min`: `audio_measure.py` with an `events.txt` holding the entry frame, the reply cut and the tagline frame.
- The copy fields (`prompt1_words`, `answer1_repeats_prompt1_topic`, `final_reply_refers_to_answer1`, `tagline_words`): a few lines of script over the dataset file.
- `ui_shots_filling_within_shot_min` and `non_status_colours_max` are our own additions, derived from the measured sawtooth and palette; the rest restate the measured reference.

## Cost reference

Rough estimates; nothing has been made in this style yet.

- **Generation**: 3–4 style frames, 0–2 animatic clips, 2–3 takes of a 55 s pad, about five effects. At the rates seen in the other two styles (a full score about 2,600 credits; two keyframes, two clips and five effects about 1,100), expect roughly 3k–6k credits.
- **Engineering is the real cost**: rebuilding the UI as a shootable object, the particle reveal, the layered depth of field and readable 4K text. Expect most of the time to go there, not into prompts.
- **Render**: 55 s × 60 fps = 3,300 frames at 3840×1920. The screen-life style rendered 5,125 4K frames in about 30 minutes with 6 processes on 8 cores; expect the same order here, more with several blur layers and many particles.
