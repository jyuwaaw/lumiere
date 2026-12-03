# Voiceover prompts

No product lines here: the short's script is about an unreleased feature. This file holds the direction, the line shapes and the method.

## Voice direction (from the reference, measured and *model*-described)

The reference's narrator was described by a media model as a man in his thirties to early forties, contemporary London English with a light RP polish, low-mid register *(model)*. Measured: 126 wpm overall by written words (136 by spoken words), the first word at 5.12 s (17 % of the runtime), the question at about 90 wpm with pauses of 0.40, 0.56 and 0.64 s, the feature lines at about 140–160 wpm, the tagline in two halves with a 0.24 s gap.

```text
Voice: <match the lead: same gender, similar age>, contemporary English, low-mid register,
warm, close-mic'd, dry (no room), commercially compressed.
Attitude: intimate, confident, conversational: a trusted peer, not an announcer.
Understated, never salesy.
Pacing: overall about 130 wpm. The hook slow, with deliberate pauses; the feature lines brisk
(about 150 wpm), each crisp, with the stress on its number; the tagline in two even halves.
The answer line casual and reassuring, almost a smile in the voice.
```

Our short first used a male London narrator, as in the reference. The lead is a woman, and review asked for a female narrator; that is the version we kept. Match the narrator to the lead from the start.

## Line shapes (fill with your own words)

| Line | Shape | Timing rule |
|---|---|---|
| Trigger | ≤ 9 words; names the moment, not the product | starts after the first 15 % (our 16.8 s short started at 12 %) |
| Question | ≤ 6 words, 2–3 pauses of 0.4–0.6 s | night falls on its last word |
| Answer | product name + a casual short reply | the product's UI appears within 0.5 s of the name; the cut lands on the last word, with an accent |
| Feature | ≤ 8 words, parallel form, exactly one number | the hero shot cuts in 0–0.1 s before the first word; the number moves on screen while it is said |
| Last feature | as above | dawn comes on its last word |
| Tagline | two even halves of about three words, or one short line | typed on screen in time with the voice |

Read every line once only to check that it does not suggest using any product against its terms.

## Method

1. **One TTS call per line**, MP3 output. (A request for raw PCM hung; MP3 worked.) Generate two or three takes of a line only where the read matters (the answer, the tagline).
2. **Transcribe each line** with word timestamps (`media__transcribe`, `timestamps: true`). Numbers can split into two words ("3.51" → "3", "51"), so word counts run slightly high.
3. **Place each line** in `edl.json` (`"vo"`: file, source in/out, tempo, time in the film) so the cuts land on words. Change a line's tempo only a little (our largest was ×1.12, on the fastest line).
4. **Check the brand name**: listen to it in each take and measure its pitch against the line's median and its length. A brand name said high or slow sounds like an ad read; take it from another take, or re-generate that line.
5. **Measure the result**: `tools/measure/sync-relight/measure_film.sh` reports the first word's time and the wpm of the final film.
