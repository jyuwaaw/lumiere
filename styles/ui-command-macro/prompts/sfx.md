# Sound-effect prompts

Generate each effect on its own, then place it by hand or by the timeline's event list on the frame it belongs to. Align every effect by its **attack**, not its peak, and trim any pre-roll first.

Status: the first three are from the analysis of the reference film; the boom and the swell are added here because we recommend generating them apart from the pad (see `music.md`). **None has been run yet.**

| Effect | Prompt | Placement and level |
|---|---|---|
| Typing | soft, muted, low-profile laptop keystrokes, close-mic, dry, no room, each keystroke very short and gentle | On the character times of the typing (about 11 chars/s for prompt 1, 20 for prompt 2). Not every character: the reference has about 14 clicks for 36 characters. Cut single keystrokes from the file and vary them |
| Send | a single soft muted "tock" with a tiny high glassy click on top, 120 ms | On the frame the input clears and the bubble leaves (10.54 s and 20.55 s in the reference) |
| UI tick | barely audible glassy interface tick, 60 ms | Panel opens, each reply part appears. Below −20 dB relative to the pad; felt, not heard |
| Sub boom (added) | a single deep sub-bass boom, 30–50 Hz, soft attack, swelling for about one second then decaying smoothly, no click, no mid or high frequencies, no reverb tail | Twice: as the entry appears (0.5 s after the cut into shot 2) and on the cut into the reply close-up. Thin the pad's low end for about a second before each |
| Low swell (added) | a soft low swell, 40–80 Hz, slow rise over half a second and a one-second decay, warm, no hit | Under the brand word on the tagline card, starting with its blur-to-sharp |

Measured in the reference, for calibration: the first boom took the < 100 Hz band from −36 to −19 dB at onset and to −10 dB at its top 1.3 s later, gone after about 2 s; the second lasted about 1.8 s; the swell went from −45 to −30 dB and was gone after about 1 s.

Check every effect on a spectrum before placing it: no high-frequency click on the boom, no jump of more than 6 dB in the ticks.
