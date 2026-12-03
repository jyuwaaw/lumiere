# Score prompts

One cue for the whole film. The score is sound design with a faint pulse, not a groove: the cuts follow the voice and the accents, so the music only has to put its big hit on the answer cut and get out of the way under the features.

## The 30 s cue (written from the reference's measured energy curve)

For a model that takes a plain prompt with a length. The timeline is the reference's measured shape: an impact on frame 1, the loudest stretch in the cold open, a dip under the features about 9 LU below it, a swell at dawn, the score gone after 27 s, a click at the end.

```text
30-second cinematic tech-commercial score, hybrid electronic sound design rather than a pop groove.
Dark-but-hopeful minor key, warm analog pads, sub-bass swells, a soft pulsing synth around
110-120 BPM that is felt more than heard, no four-on-the-floor kick, no vocals, no guitar.
Timeline:
0.0s  deep sub impact on the first frame, office ambience under an airy pad;
1.7-2.5s  passing whoosh / air hits as people cross the camera;
4.3s  low bass hit (cut to the message), short tension swell;
5-11s  sparse, introspective; slow riser from 8s, peaking at 10.5s;
12s  brief suck-out / breath;
14.2s  confident accent hit, a warm pulse opens up;
15-21s  stay low and steady under the voiceover (about 9 LU below the intro), small lift at 21s;
25.7-26.2s  bright swell as night turns to morning;
27s  music drops away to a soft pad tail;
29.6s  single clean click / soft sting, ring out.
Master around -15 LUFS integrated, very narrow dynamic range.
```

Not generated as a whole. Expect the model to place these events late or not at all (below); the timeline is a request, the measurement decides.

The key (C# minor) was estimated with low confidence and the BPM could not be measured; "110–120 BPM, felt more than heard" is the honest version of both.

## What our short did: a composition plan, measured

For the 16.8 s short we used a music model that takes a **composition plan** (sections with their own lengths and styles), so the sections could follow the edit: a short intro over the cold open, a tense stretch over the trigger and the problem, a hit on the answer, a steady low bed under the feature, a lift at dawn, a tail under the end card. The exact plan JSON was not kept; this is its shape:

```json
{
  "sections": [
    {"name": "Cold open", "duration_ms": 1800,
     "positive_styles": ["cinematic sound design", "deep sub impact", "airy pad", "night"],
     "negative_styles": ["vocals", "guitar", "four-on-the-floor", "EDM", "pop"]},
    {"name": "Problem", "duration_ms": 5300,
     "positive_styles": ["tense", "sparse", "ticking synth pulse", "slow riser"]},
    {"name": "Answer", "duration_ms": 2000,
     "positive_styles": ["one big warm hit", "release", "pulse opens up"]},
    {"name": "Feature", "duration_ms": 4300,
     "positive_styles": ["low steady pad", "soft pulse", "confident", "leaves room for voice"]},
    {"name": "Dawn and end", "duration_ms": 3400,
     "positive_styles": ["bright swell", "settling", "soft pad tail", "fade out"]}
  ]
}
```

(Every section carries the same `negative_styles`.)

### Outcome

| Take | Length | What the RMS curve showed (per 0.25 s) | Used |
|---|---|---|---|
| First cue (v1; its request was not kept) | 15.0 s | loud from the start, then a steady decay: under −35 dB by 7 s, under −50 dB by about 8 s, silent from 13 s. Half the film would have had no score | no |
| Plan, seed 21 | 16.2 s | 0.5 s of silence, then the cue; its big hit (−10 dB, the loudest point) at 8.5 s | no |
| Plan, seed 42 | 16.2 s | 0.75–1 s of silence, then the cue; its big hit at 9.0 s | **yes**: placed at +0.03 s, the hit lands on the answer cut at 9.04 s |

Lessons from it:
- Measure the RMS curve of every take before listening or placing it. A take that dies halfway is easy to miss in a quick listen.
- Generated sections land later than the plan says. Find the real hit in the curve, and pick the take whose hit falls on the answer cut; move the cue by a few hundredths of a second, never the picture.
- In the mix the cue sits at gain 0.55 and drops to 0.30 under the feature (about −5 dB), fades out over the last 0.9 s, and the whole mix is normalised to −15 LUFS (`template/assemble.py`).
