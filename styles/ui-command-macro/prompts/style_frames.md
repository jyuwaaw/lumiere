# Style-frame and animatic prompts

**For look development only.** These go to an image model (style frames) or a video model (animatics) so that people can agree on the look before anything is built. **Nothing generated from them goes into the film**: every frame of the film is rendered in code, because the UI text must be readable and consistent and every reveal must land on its frame. Any text these models draw will be wrong; judge only light, angle, focus and palette.

Status: written from the analysis of the reference film; **not yet run**. Add a note under each prompt on how it turned out.

Suggested use: 3–4 style frames (the general look, the input close-up, the streaming list, the diagram), pick and freeze them with their model, version and seed, then build in code to match.

## Style frames (image model, 2:1)

### A · General look (shot 1, and the base for every UI shot)

> Cinematic macro shot of a dark-mode productivity app interface rendered as a flat plane lying in 3D space, seen from a steep top-down oblique angle (plane tilted about 50 degrees away from camera and rotated about 25 degrees counter-clockwise), extremely shallow depth of field with a thin band of sharp focus across the centre and everything else melting into soft blur, near-black background #050607, charcoal UI panels #121417, crisp white and light-grey sans-serif interface text, tiny saturated status icons in yellow, green and orange as the only colour in the frame, subtle vignette, no cursor, no hands, no people, no device bezel, no reflections, 2:1 aspect ratio, 4K, quiet, premium, minimal.

### B · Input box (shots 2 and 4)

> Extreme close-up of a dark rounded chat input box at the bottom-right corner of a dark-mode app, placeholder text "Ask …" in grey, a small pill button with a paper-plane icon, tilted 3D plane, razor-thin focus on the input line, near-black surroundings, no cursor, no hands, 2:1, 4K.

### C · Streaming list (shots 3 and 5)

> Dark-mode app side panel listing issue rows (ID, coloured status icon, short title, round avatar), the lower rows dissolving into scattered glowing pixel particles that are coalescing into text, tilted oblique view, shallow depth of field, near-black background, monochrome greys with tiny yellow/green/orange status icons, 2:1, 4K.

### D · Diagram (shot 6)

> Engineering sequence diagram drawn in thin grey lines on a near-black document, four rounded node cards labelled in monospace, arrows with monospace step labels, viewed from an almost isometric steep oblique angle, very shallow depth of field so only one arrow and its label are sharp, 2:1, 4K, minimal.

### E · Wide shot (shot 7)

> Wide shot of an entire dark-mode desktop app window (left sidebar, central long-form document, floating AI chat panel on the right) floating in a black void, gentle oblique perspective, soft vignette, focus on the document centre, 2:1, 4K, calm and expansive.

### F · Reply close-up (shot 8)

> Large-type close-up of an AI chat reply inside a dark-mode app: one short sentence in white, a document link card with an icon and two grey lines, a follow-up question below, tilted oblique angle, brightest shot of the film but still low-key, shallow depth of field, 2:1, 4K.

### G · Tagline card (shot 9)

> Pure black frame, single centred line of white medium-weight sans-serif text, the brand word sharp with a faint lavender-blue glow, the rest of the line slightly dimmer grey, generous negative space, 2:1, 4K.

For G, a code render is quicker and exact; use the prompt only if you want to explore glow colour and weight.

## Animatics (video model, motion reference only; the text will be mush)

### Streaming reveal

> A slow 3-second push-in across a dark-mode app interface lying as a tilted plane in 3D space, tilt-shift shallow focus, rows of interface text materialising from scattered pixel particles one line after another, near-black palette with tiny yellow and green status dots, no cursor, no hands, no camera shake, smooth and quiet, 2:1.

### Diagram draw-on

> Thin grey lines drawing themselves between rectangular cards on a near-black surface, viewed from a steep isometric angle, focus plane sliding along the newest line, very slow lateral drift, minimal, quiet, 2:1.

Use an animatic to agree on speed and feel (how fast the particles fly, how slow the drift is), then measure nothing from it: the timings come from the storyboard and the dataset.
