# Shot prompts

Nothing has been generated in this style yet. These prompts are written from the measured shot list of the reference and have not been tested. When you use one, add a **Result:** line under it, as the other styles do.

Times and lengths are the reference's [measured] cuts (23.976 fps). Contents are [observed] on frames unless marked. For another length, keep the shot lengths and add or drop loop shots.

Method:

- **GEN**: generated (a still, then image-to-video from it). People, the room, objects. Generate 5–6 s and trim; most cuts use under 1.5 s of a clip.
- **CODE**: rendered in HTML/GSAP frame by frame, with alpha. Every letter on screen, every notification, the blank document and cursor, the launcher, the URL, the logo.
- **MIX**: a GEN plate with a CODE layer composited on it.

## Anchors

**Style suffix** (on every GEN still and clip prompt):

> 4:3 aspect ratio. A frame from a 35mm feature film shot at night: fine film grain, soft halation around the practical lamps, crushed blacks, warm amber practical lamps against cold white-cyan screen light, shallow depth of field, realistic skin, locked-off camera. No text, no letters, no numbers, no logos, no readable screen content: any screen shows only a blank white glow.

"35mm" is our choice [inferred]; the grain and halation are [observed], not measured.

**Motion suffix** (on every clip prompt, after the motion):

> Locked-off camera, no camera movement, no zoom. Movement comes only from the subject. Subtle and realistic. No text appears.

**Character** `[CHARACTER]`, written once and repeated word for word in every prompt. This is an example; write your own, and don't describe the reference's actor:

> a woman in her early 30s with straight black shoulder-length hair tucked behind one ear, a small mole under her left eye, a {BRAND_COLOUR} knitted cardigan over a grey t-shirt

**Room** `[ROOM]`:

> an attic study at night under a sloped timber ceiling, a long wooden desk with an open laptop, three small warm desk lamps, a {BRAND_COLOUR} armchair out of focus in the background, most of the room in deep shadow

`{BRAND_COLOUR}` is the one brand colour. It lives in the set and on screen (wallpaper edge, cursor, chair, the final object) well before the product appears [observed].

**Fictional UI text**: write all of it once before rendering anything: the document's file name, the workspace and channel, the colleague's name and message, the caller's name, the URL. Invent the names. The work message should ask for the very thing she can't write; it is how the audience learns the task [observed].

## Act 1 · Setup (0–6.256)

### 01 · 0.000–3.879 · 3.88 s · GEN

Wide establishing shot: [ROOM]. [CHARACTER] stands alone at the desk, facing the open laptop, seen small in the frame. Almost all of the frame is dark; the lamps make three small pools of warm light.

Motion: She barely moves; a slow breath, a small shift of weight. + motion suffix.

Target [measured]: mean luma about 11 of 255. Darker than you think.

### 02 · 3.879–6.256 · 2.38 s · GEN

Close-up, 85mm: [CHARACTER] rubs the back of her neck with one hand, heavy eyelids, cool laptop glow on her face, warm lamp bokeh behind her.

Motion: She rubs her neck slowly and lets her head drop a little. + motion suffix.

## Act 2 · Problem loop (6.256–28.278)

Shot lengths here are irregular (0.50–1.88 s, median 1.04 s). Do not put them on a grid and do not cut on the tick.

### 03 · 6.256–8.133 · 1.88 s · CODE

A blank document window filling the frame, flat, no perspective; a thin strip of `{BRAND_COLOUR}` desktop wallpaper at the left edge; your file name in the title bar; an empty page. Target [measured]: mean luma about 148, cold white (#8d9794).

### 04 · 8.133–9.968 · 1.84 s · GEN

Close-up of a vintage brass alarm clock on the desk under a warm desk lamp, a thin red second hand, shallow depth of field.

Motion: The second hand ticks forward once a second. + motion suffix.

### 05 · 9.968–10.719 · 0.75 s · GEN

Extreme close-up of half of the face of [CHARACTER], one eye in sharp focus, lit only by cold white screen glow, a small rectangular reflection of the screen in the pupil, the rest falling into darkness.

Motion: Tiny eye movements, reading nothing, then one slow tired blink. + motion suffix.

This setup is the eye shot. Generate it three or four times with different eye motions (still, blink, look up, glance left, eyes closing) and cut shots 08, 16, 18, 21, 28 and 31 from those takes.

### 06 · 10.719–12.095 · 1.38 s · CODE

A `{BRAND_COLOUR}` text cursor blinking on a white page, close and flat. Blink at the system rate.

### 07 · 12.095–13.472 · 1.38 s · GEN

Over-the-shoulder close-up of the hands of [CHARACTER] typing on a laptop keyboard, the screen blown out to pure white, a warm lamp behind.

Motion: The fingers type a short burst, stop, type again. + motion suffix.

### 08 · 13.472–14.014 · 0.54 s · GEN (from the 05 takes)

The eye, close. The notification sound starts 30 ms into this shot; the eye reacts to it.

Motion: The eye flicks up toward the top of the screen. + motion suffix.

### 09 · 14.014–15.474 · 1.46 s · MIX

A work notification slides in on the menu bar: the colleague's message asking whether the copy is done. Render the menu bar and banner in CODE, then tilt it in 2.5D as an angled macro of a real screen: shallow focus falling off across the banner, slight motion blur as it slides in, grain on top. Mean luma about 18 [measured]: mostly dark around the banner.

The sound has already played; it ends as this shot cuts in.

### 10 · 15.474–16.058 · 0.58 s · GEN

Close-up of a matte black electric kettle on the desk, backlit by a warm lamp.

Motion: The kettle's small indicator LED switches on. + motion suffix.

The LED switches on inside the shot (at 15.68 s in the reference). It is a light change, not a cut.

### 11 · 16.058–16.683 · 0.63 s · GEN

Macro of amber liquid in a clear glass, backlit by a warm lamp.

Motion: Small bubbles rise through the liquid. + motion suffix.

[observed] amber liquid in a glass; the bubbles come from the vision model's description and are not verified.

### 12 · 16.683–18.268 · 1.59 s · GEN

Medium profile shot: [CHARACTER] types at the laptop. [ROOM] behind her: a pendant lamp and the {BRAND_COLOUR} armchair out of focus.

Motion: She types, stops, frowns at the screen. + motion suffix.

### 13 · 18.268–19.603 · 1.34 s · GEN

Frontal medium shot: [CHARACTER] at the laptop, cold screen light on her face, the room dark behind her.

Motion: She stares at the screen, lips pressed together, types two keys and stops. + motion suffix.

### 14 · 19.603–20.604 · 1.00 s · GEN (from the 07 takes)

The typing hands again.

### 15 · 20.604–22.022 · 1.42 s · CODE

The blank document again.

### 16 · 22.022–22.940 · 0.92 s · GEN (from the 05 takes)

The eye, still.

### 17 · 22.940–23.690 · 0.75 s · CODE

The blank document. The ringtone starts inside this shot (23.45 s in the reference).

### 18 · 23.690–24.191 · 0.50 s · GEN (from the 05 takes)

Motion: The eye glances to the left, pulled away. The ringtone keeps going.

### 19 · 24.191–25.275 · 1.08 s · MIX

An incoming audio call banner (the caller's invented name, accept and decline buttons), angled macro as in 09. The ringtone stops on this shot's first frame.

### 20 · 25.275–26.652 · 1.38 s · CODE

The cursor on white. The brightest shot of the film [measured]: mean luma about 165.

### 21 · 26.652–27.569 · 0.92 s · GEN

Extreme macro of one eye of [CHARACTER], so close the lashes and the iris texture fill the frame, cold screen light.

Motion: The pupil holds, a tiny tremor, no blink. + motion suffix.

### 22 · 27.569–28.278 · 0.71 s · MIX

A missed-call notification slides in, angled macro as in 09, with motion blur. The consequence: she didn't take the call and still didn't write.

## Act 3 · Collapse (28.278–32.407)

Ten shots, mean 0.41 s, three of them exactly 4 frames [measured]. Almost everything is cut from the loop's takes; only 32 is new. Contents marked "unverified" were not checked on frames; any earlier motif works there.

| # | Time | Length | Method | Content |
|---|---|---|---|---|
| 23 | 28.278–28.779 | 0.50 s | CODE | extreme macro of the screen at subpixel level [inferred from its edge density, which equals 24's] |
| 24 | 28.779–29.321 | 0.54 s | CODE | the cursor at subpixel level, RGB stripes visible [observed] |
| 25 | 29.321–29.821 | 0.50 s | GEN (04 or 05) | unverified; its mean colour matches the clock shot |
| 26 | 29.821–30.239 | 0.42 s | GEN (04) | clock face macro, red second hand [observed] |
| 27 | 30.239–30.405 | 0.17 s | MIX (09, 19 or 22) | a notification [observed at 48×27 px only] |
| 28 | 30.405–30.697 | 0.29 s | GEN (05) | face and eye close-up [measured shot, checked on frames] |
| 29 | 30.697–30.864 | 0.17 s | GEN | unverified; amber, like the clock |
| 30 | 30.864–31.031 | 0.17 s | GEN (04) | clock face [checked on frames] |
| 31 | 31.031–31.406 | 0.38 s | GEN (05) | the eye |
| 32 | 31.406–32.407 | 1.00 s | GEN | the sweep, below |

**23, 24 · CODE**: render the cursor and page, multiply by an RGB subpixel mask (vertical R, G, B stripes with dark gaps), add lens blur at the edges and grain. Or shoot a real screen with a macro lens.

### 32 · 31.406–32.407 · 1.00 s · GEN

Top-down close-up of the desk: printed pages, two pens, a glass of amber liquid already tipping over at the first frame, a brass alarm clock. A hand of [CHARACTER] sweeps hard across the desk from right to left.

Motion: The glass falls and spills over the pages; the sweeping hand knocks the brass clock over. Motion blur on the hand. + motion suffix.

It is a sweep, not a slam [observed]: the glass is already falling in the first frame and lands about 0.25 s in; the clock goes over about 0.3–0.4 s in. Put the impact sounds on those frames.

## Act 4 · Still and summons (32.407–36.286)

### 33 · 32.407–35.911 · 3.50 s · GEN

Medium profile shot: [CHARACTER] sits completely still at the laptop, hands off the keyboard, [ROOM] dark behind her, the {BRAND_COLOUR} armchair out of focus.

Motion: She does not move. One slow breath out, nothing else. + motion suffix.

Check the clip for drift: no blinking lights, no camera creep, no hair moving on its own.

### 34 · 35.911–36.286 · 0.38 s · GEN

Macro of a laptop keyboard in cold screen light. A finger of [CHARACTER] holds one modifier key and presses one more key.

Motion: Two presses, short and decided. + motion suffix.

The second key sound is on the cut to 35.

## Act 5 · Product (36.286–38.121)

### 35 · 36.286–38.121 · 1.84 s · CODE

The product's real UI, flat, full frame, on `{BRAND_COLOUR}`. It opens empty with its placeholder. One word is typed, one letter at a time (five letters at 36.54, 36.75, 36.95, 37.13, 37.26 s in the reference). After the first letter the main command is already in the list (fourth row in the reference); by the third letter it is on the top row and selected. The other rows are real commands, two of them your features 2 and 3, passing by [observed]. Hold on the full word. No confirmation, no "done" state: Enter is the cut to black.

This is the only time the product appears.

## Act 6 · Transformation (38.121–44.878)

### 36 · 38.121–43.252 · 5.13 s · GEN with first and last frame (the longest shot)

Target light curve, max luma per 0.5 s [measured]: 31 at 38.5 s, 55 at 39.0, 121 at 40.0, 178 at 41.0, 205 at 42.0, 212 at 43.0. Mean luma 7–11 all through. The light rises over about 3.5 s and holds for the last second.

First-frame still:

> [ROOM], every lamp off, almost pitch black; the laptop is closed or dark. [CHARACTER] sits at the desk in the centre of the frame, small, barely visible. A faint haze in the air. + style suffix.

Last-frame still (same seed and composition):

> The same frame: the room is still pitch black, but a single hard beam of cold white light falls from high on the upper left through the haze onto [CHARACTER] at the desk, small in the centre of the frame. Nothing else is lit. Volumetric light. + style suffix.

Motion (first and last frame):

> The single beam of light fades up slowly from nothing to full over three and a half seconds, then holds. Nothing else changes: no other light comes on, she stays still. + motion suffix.

If the model drifts (camera moves, the room lights up, her face changes), make the stills only and do the ramp in CODE: crossfade the dark still to the lit still inside the one shot along the curve above. That is a light change inside the shot, not a dissolve between shots.

### 37 · 43.252–44.878 · 1.63 s · GEN

Close-up of [CHARACTER], a single soft light from directly above, pure black background, no screen glow. She looks down at her work, calm, brow relaxed.

Motion: Steady breathing, a small slow blink. + motion suffix.

Mean luma about 25 [measured]. The first chord lands on this cut.

## Act 7 · Sign-off (44.878–50.759)

### 38 · 44.878–49.091 · 4.21 s · MIX

Plate (GEN):

> A black vintage typewriter with a {BRAND_COLOUR} ribbon on a wooden desk, a blank sheet in the carriage, a single overhead light, black background, centred, nobody in frame, space above the keys. + style suffix.

Motion: None; a still plate with a little grain motion is enough.

Overlay (CODE): the URL in white lowercase serif, centred, about a third of the frame wide. It appears whole in one frame at 46.65 s (1.8 s into the shot): no fade, no typing, no sound.

Swap the typewriter for any analogue object that means your product's one idea [inferred: the typewriter stands for one thing at a time].

### 39 · 49.091–50.759 · 1.67 s · CODE

The logo, icon only, small (about 5 % of the frame width), centred on pure black. A short sound on the cut.
