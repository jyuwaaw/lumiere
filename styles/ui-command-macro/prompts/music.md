# Score prompt

For a music model that accepts sections (ElevenLabs Music or similar). If the tool insists on a tempo, write 60 BPM, free time; never write to a grid.

Status: written from the analysis of the reference film; **not yet run**. Add a note on how each take turned out.

## The full cue (as in the analysis)

```text
Instrumental, 55 seconds, beatless ambient score for a minimalist software launch film. No drums, no percussion, no arpeggios, no melody hook, no vocals, no risers with white noise. Warm, slowly evolving analog synth pad and soft low drone, intimate, confident, very restrained, lots of air.
Sections:
0:00–0:03 pad fades in from silence, soft Eb/G colour.
0:03.5 one deep sub-bass boom (30–50 Hz), swelling for ~1.3 s, decaying fully by 0:05.5.
0:05.5–0:22 steady drone centred on C, almost static dynamics.
0:22–0:40 gentle harmonic lift to an Eb-major / Bb colour, slightly brighter upper partials, still no rhythm; get quieter in the low end at 0:40.
0:40.6 second deep sub-bass boom exactly on the downbeat of the section, decaying by 0:42.4.
0:45 soft low swell and resolution back to C with F/G colour, the most open chord of the piece.
0:50–0:55 long fade to silence.
Mix: dark, wide, quiet; target around -24 LUFS integrated (the original sits at -29 LUFS), true peak below -3 dBTP.
```

## Recommended: the pad without booms

Music models place events where they like, and the two booms must land on given frames. Generate the pad on its own and the booms as effects (`sfx.md`), placed by the timeline's event list.

```text
Instrumental, 55 seconds, beatless ambient pad for a minimalist software launch film. No drums, no percussion, no booms or impacts, no arpeggios, no melody hook, no vocals, no risers, no white noise. Warm, slowly evolving analog synth pad and soft low drone, intimate, confident, very restrained, lots of air.
Sections:
0:00–0:03 fades in from silence, soft Eb/G colour.
0:03–0:22 steady drone centred on C, almost static dynamics.
0:22–0:40 gentle harmonic lift to an Eb-major / Bb colour, slightly brighter upper partials, still no rhythm; the low end thins out from 0:39 to 0:40.6.
0:40.6–0:45 back to C, low end returns.
0:45 soft low swell, the most open chord of the piece, C with F/G colour.
0:50–0:55 long fade to silence.
```

After generating: measure where the sections really change (`tools/measure/cuts-density/audio_measure.py` gives harmony change points) and edit the pad to the film, not the film to the prompt. Thin the low end yourself before each boom if the take does not.

Mix target for the whole film: about −24 LUFS integrated, true peak at or below −3 dBTP, loudness range around 11 LU.

## Not part of this style: voice

The reference has no voiceover and this style should not have one. If one placement must have a voice, the analysis suggested:

```text
Calm, low-mid voice, close-mic, dry, unhurried (120–135 words per minute), understated and confident, no hype, no upward sales inflection, sentences end down. One short line per act, never over typing or reveals, never more than 25 words in total.
```
