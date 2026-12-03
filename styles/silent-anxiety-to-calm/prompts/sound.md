# Sound design and end cue

Nothing has been generated for this style yet. The timeline is the reference's, as [measured] on the real file; the prompts are written for ElevenLabs Sound Effects and Music (or any model like them) and have not been tested.

The first breakdown described the sound from a vision model. Its timeline had the cuts on a 60 BPM tick, notification sounds in sync with their banners, a riser starting at 28.5 s, a hard cut to silence after Enter and a 60 BPM major-key outro. The measurement refuted all five. Below is what the file does.

## Timeline (51 s master)

Times are seconds in the reference; % is the share of the duration, for scaling. "On the cut" means the attack is within ±60 ms of the cut.

| Time | % | Picture | Sound |
|---|---|---|---|
| 0–15.5 | 0–31 | setup and early loop | room tone, overall about −18 dBFS RMS; irregular small sounds in 0–3 s; the clock tick from 2.0 s, steady once a second (60.06 BPM) from 4.0 s; typing on the typing shots |
| 13.50–13.95 | 27 | eye shot (cut at 13.472) | the work notification, a four-note knock around 1 kHz; it starts 30 ms into the eye shot and ends as the banner cuts in |
| 14.014 | 28 | banner cut | no new sound: the banner answers the sound |
| 15.5–18.3 | 31–36 | kettle, drink, medium shots | the level drops to about −33; a sound 50 ms after the kettle LED switches on (15.68), +5.7 dB |
| **18.3** | **36** | middle of the loop | **the riser starts**: one continuous rise from −33 to −3 dBFS over 13 s, with a high sustained tone in it; ticks and typing continue on top |
| 23.45–24.19 | 46–48 | blank page, then the eye glancing left | the ringtone, starting inside the blank-page shot |
| 24.191 | 48 | call banner cut | the ringtone stops on this frame (full band −13 → −21 dBFS, above 2 kHz −40 → −70) |
| 29.0 | 57 | collapse | the last tick on the steady grid |
| 31.30–31.42 | 62 | eye, then the sweep cut at 31.406 | the riser's peak, about −3 dBFS |
| 31.46–31.50 | 62 | sweep | **the riser is cut 50–90 ms after the cut** (−3 → −20 → −38 dBFS); a dip of about 150 ms |
| 31.66, 31.72–31.80 | 62–63 | the glass lands, the clock goes over | impacts at −8 / −9 dBFS |
| 32.407 | 64 | cut to the still | one impact on the cut (+20 ms, +10.9 dB) |
| 32.50–33.0 | 64–65 | still | the work notification again, the same sound |
| 32.5–38 | 64–75 | still, keyboard, launcher | low floor, about −37 dBFS |
| 33.75, 34.75, 35.75 | 66–70 | still | three last ticks, about 0.25 s ahead of the old grid; no tick after 36 s |
| 36.11, 36.26 | 71 | keyboard macro; launcher cut at 36.286 | two key presses for the shortcut, the second on the cut |
| 36.54 … 37.26 | 72–73 | launcher | five keystrokes, one per typed letter (36.54, 36.75, 36.95, 37.13, 37.26) |
| **38.10** | **75** | **cut to black at 38.121** | **the Enter click on the cut** (−20 ms, +13.6 dB) |
| 38.1–39.4 | 75–78 | the beam shot, near black | **about 1.3 s of very low room tone**, −35 to −44 dBFS, 15–25 dB under the film's median. Not silence |
| 39.40 | 78 | the beam rising | singing bowl, peak about −11 dBFS, long decay |
| 42.3–43.2 | 83–85 | the beam at full | the quietest second of the film, −50 to −53 dBFS |
| **43.25** | **85** | **cut to the calm face** | **the first chord on the cut** (+42 ms, +26.4 dB) |
| **44.84** | **88** | **cut to the typewriter** | **the second chord on the cut** (−40 ms) |
| 45.21, 45.98 | 89–91 | typewriter | more chord onsets, irregular: free time; about −6 dBFS at 46.0, the loudest point after the product |
| 46.65 | 92 | the URL appears | no sound |
| 49.09 | 97 | cut to the logo | a short logo sound on the cut (+10 to +54 ms, +13.6 dB) |
| last 1.6 s | 97–100 | logo | fade to about −50 dBFS |

Nowhere in the film is there 0.25 s or more below −54.7 dBFS. Keep a floor under every quiet moment.

Target: −14.6 LUFS integrated, loudness range at least 15 LU (the reference is 17.9). Do not compress the riser and the quiet into one level. True peak at or below −1 dBTP on your master [inferred: the reference decodes to +0.5 dBTP on YouTube, so its master sat at 0 dBFS].

## Effects

One prompt per layer. Place each by its **attack**, after trimming the pre-roll, never by its peak.

| Layer | Length | Prompt | Placement |
|---|---|---|---|
| room tone | 30 s, loop | Quiet attic room at night: soft broadband room tone, faint distant traffic, a very low hum, no voices, no music, even and continuous. | Under the whole film. Ride it down to −35 to −44 dBFS after Enter, never to zero |
| tick | 1 s | A single dry mechanical tick of a small brass alarm clock, close up, no reverb, one tick only. | Once a second from 2–4 s to the start of the collapse; three more in the still, shifted about 0.25 s earlier; none after the shortcut. Not on the cuts |
| typing | 4 s | Close-mic laptop keyboard typing, a short burst of soft keystrokes, then a pause, then a few more. | On the typing shots, matched to the fingers |
| work notification | 1 s | A short four-note wooden knock notification chime around 1 kHz, bright, dry, close, one time. | Starts in the eye shot about 0.5 s before the banner, ends as the banner cuts in. Again once in the still |
| kettle | 3 s | An electric kettle switch clicking on, then a faint rising hiss of water starting to heat. | Click on the LED frame |
| drink | 2 s | Soft fizz of bubbles in a glass, close up. | On the drink shot |
| ringtone | 2 s | A soft electronic phone ringtone, two short rising tones, repeated twice, clean, from a laptop speaker. | Starts in the shot before the eye glance; stops dead on the banner's first frame |
| riser | 14 s | A slow continuous tension riser over thirteen seconds: a high thin sustained tone and a low swelling drone, getting steadily louder and denser, no hits, no beat, no melody, ending at full intensity with no tail. | Starts at about 36 %; climbs through the loop and collapse; cut it 50–90 ms after the cut to the final action, then leave a dip of about 150 ms |
| glass | 2 s | A drinking glass falling over on a wooden desk, a short knock, liquid splashing on paper. | On the frame the glass lands |
| clock knocked over | 2 s | A small brass alarm clock knocked over on a wooden desk, a metallic clatter. | On the frame it falls |
| impact | 2 s | A short dull thud of a hand on a wooden desk, close, one hit. | On the cut to the still |
| keystrokes | 3 s | Single crisp laptop key presses, close up, each one separate, about a quarter second apart. | Cut into single keys: two for the shortcut (the second on the launcher cut), one per typed letter on the frame the letter appears, the Enter click on the cut to black |
| singing bowl | 8 s | One soft strike of a small singing bowl, pure tone, long natural ring and slow decay, close, dry room. | About 1.3 s after the Enter click |
| logo sound | 2 s | A short soft glassy tone, one note, gentle attack, quick natural decay. | On the logo cut |

The reference used the real notification sounds of real apps [observed]. If you use real third-party sounds, check that you may; otherwise make a sound of the same shape (a short knock, a two-tone ring) that reads as "a notification" without being one.

## End cue

There is no music before the trigger. The cue starts after the bowl and carries the sign-off, about 8 s.

Its two chords must land on two cuts, and music models place their own chords. So generate the cue as material, then cut it:

1. Generate the cue below. Measure its onsets (`audio_measure.py` in `tools/measure/cuts-density/`) and pick the two clearest chord attacks.
2. Put the first chord's attack on the cut to the calm close-up and the second on the cut to the sign-off object, by cutting and moving the cue. If the gap between them in the cue is wrong, generate single chords and place each one.
3. Keep the second before the first chord as the quietest moment of the film.

**Prompt (music model, instrumental, about 10 s):**

> Minimal ambient cue in free time, no tempo, no pulse, no drums. Very soft. Opens with near silence, then a single warm felt-piano chord with a soft analog pad under it, a long pause, a second chord, then two or three more sparse chords at irregular intervals, no melody runs. Intimate, calm, unhurried, a little unresolved. Ends with a natural piano decay. No guitar, no strings section, no choir, no vocals, no percussion, no risers.

Banned styles (`negative_styles` or the prompt's "no" list): vocals, choir, humming, guitar, drums, beat, EDM, cinematic trailer, epic, uplifting pop.

Don't write a BPM or a key into the prompt. The reference's outro has no measurable tempo, and its chroma (D#, D, C#, A#, then C#, C, G#, D#) does not settle major or minor.

## Voiceover

None. This is what makes the form work. If a client insists, the style is the wrong choice; don't add "one short line" before the URL (the first breakdown suggested one; that suggestion is withdrawn).
