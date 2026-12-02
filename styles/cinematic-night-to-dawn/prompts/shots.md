# Shot prompts

Two sets. **A** is the shot list for a 30 s film, written after measuring the reference and never generated as a whole. **B** is what our 16.8 s short actually used, with the product-specific parts removed and notes on how each shot turned out.

Models in our short: one image model for every keyframe and edit (multi-reference editing); `google/gemini-omni-flash/v1.2/image-to-video` for every clip, 1080p, the screen plate in 4K. Clips come back at 24 fps with a 3 s minimum; `template/assemble.py` trims them and converts to 25 fps.

## Anchors (on every prompt)

**Style prefix**

> Cinematic commercial, shot on ARRI Alexa 35 with spherical prime lenses, 16:9, shallow depth of field, soft contrast, subtle film grain. No text, no logos, nothing readable on any screen.

**Space anchor** (frozen as a keyframe, then referenced as "image 2"):

> A board-formed concrete loft office with tall steel-framed windows and distant city lights, a white-oak slab desk on black steel legs, an L-shaped linear LED floor lamp beside the desk (a slim glowing vertical bar on a small black base, with a slim glowing arm reaching over the desk), a lived-in desk: papers, a notebook and pen, a white ceramic mug, a small plant, a coiled cable.

Our first keyframes used a black arc floor lamp with a big dome; review found it dated and asked for a light bar. The final cut swapped the lamp in every keyframe by editing, not by regenerating: one wide keyframe was edited first to define the lamp, its lamp was cropped out as a close-up, and that crop (not the whole frame) was the reference for editing every other keyframe. See "Prop swap across keyframes" at the end.

**Character anchor** (frozen as a keyframe, then referenced as "image 1"): one paragraph that fixes face, hair, glasses, clothes and one detail that reads in close-up. Ours: a woman, round tortoiseshell glasses, a charcoal hoodie, a thin silver ring. Write it once and paste it unchanged.

**Edit pattern**: every keyframe after the anchors starts with *"Using image 1 for the woman's exact identity, glasses and clothes and image 2 for the desk, light and loft: …"*. To swap a prop in every keyframe, pass a cropped close-up of the new prop only; a full-frame reference gets its whole composition copied.

## A. 30 s shot list (from the reference's structure)

| Shot | Method | Prompt |
|---|---|---|
| Cold-open dolly | GEN (keyframe, then i2v) | Ground-level camera, 18mm wide lens, smooth forward dolly through a busy daylight office; colleagues walk across the foreground very close to the lens with motion blur; soft overcast skylight, neutral grey palette, low saturation; the camera glides toward a desk where a phone lies face up with its screen glowing; at the end a hand enters frame and reaches for the phone. Leave the centre of the frame clear behind the walkers for the wordmark. |
| Pick-up, low angle | GEN | Extreme low angle from the desk surface looking up: the protagonist lifts the phone toward their face and looks down at the screen, skylights behind, neutral daylight, static camera. |
| Message insert | MIX | Plate: over-the-shoulder macro of a hand holding a phone whose screen is a plain dark gradient with no text, office bokeh, slight drift. The message is CODE, corner-pinned on the screen. |
| Reading close-up | GEN | Close-up of the protagonist reading the phone, serious and contemplative, no smile, slow push-in, soft key light from the left, cool background bokeh. |
| Orbit, day to night | GEN, first/last frame, in 2–3 segments if needed | First frame: behind the protagonist's head, daylight office full of people. Last frame: front three-quarter view at the desk at night, office empty, the light bar on, teal-blue ambience, laptop open. Motion: continuous orbit around the seated protagonist; time-lapse, daylight fades to dusk then night, colleagues disappear, practical lights switch on; the protagonist stays continuous. Match brightness across segment seams (the reference has four soft seams in 3.76 s). |
| Screen insert | MIX | Low side angle on an open laptop on the desk at night, the screen a flat uniform dark grey, the light bar glowing behind, a hand on the keyboard, very shallow focus. Locked-off; the push-in is done in code. |
| Eyes | GEN | Extreme close-up of the eyes behind the glasses, warm practical light on one side, cool monitor glow on the other, night, static. |
| Feature hero | MIX | Low wide angle from behind and to the left of the protagonist at the laptop at night, teal-blue room, the light bar warm on the right; clean dark negative space in the upper right third for a later overlay; very slow lateral drift. |
| Hands insert | GEN | Macro of fingers with a silver ring typing on a dark laptop keyboard, warm backlight reflections, extremely shallow depth of field. |
| Tabletop truck | MIX | Tabletop low angle: a time prop (hourglass with falling sand, or a steaming mug) sharp in the left foreground, the laptop behind, the protagonist's hand out of focus; slow right-to-left truck; negative space in the upper centre for an overlay; night teal palette. |
| Dawn | GEN, first/last frame | First frame: low wide angle, night, the protagonist at the laptop, light bar on. Last frame: the same desk, symmetrical frontal medium-wide, neutral morning daylight, light bar off, the protagonist upright, looking straight into the lens with a faint smile. Motion: camera rises and pushes in as night turns to morning. No hand action. |
| End-card plate | GEN | Daylight, the same space; the protagonist at the desk in the centre of frame; static; clean upper half for the tagline and wordmark. |

## B. What our short used

Every keyframe prompt below ended with the style prefix in short ("Cinematic, ARRI Alexa 35, film grain. No text, no logos."). "The lamp" stands for the first lamp we generated (a black arc floor lamp with a warm dome); the final cut replaced it with the light bar by the edit below. Product-specific details are removed and some clothing words shortened; the rest is as generated.

### Keyframes (image model, edits on the two anchors)

**k1 · cold-open wide**
> Using image 1 for the woman and image 2 for the desk, floor lamp and loft: ground-level camera low across the polished concrete floor of the night loft office, 18mm wide lens, very shallow depth of field; in the middle distance the white-oak slab desk on black steel legs with the woman working at her laptop, the lamp glowing warm amber over the desk; a chair leg and a coiled cable blur in the extreme foreground; tall steel-framed windows with distant city lights, deep teal-blue ambience, everyone else gone.

Note: our open is at night with no crowd, so the wordmark sits over the room, not behind people.

**k2 · screen keyframe** (first version)
> Using image 1 for the woman's hands, silver ring and sleeve and image 2 for the desk and light: close low side angle on the open silver laptop on the white-oak desk at night, the laptop turned about 25 degrees from camera so its screen is clearly visible and large in frame, the screen is ON and glowing with a dark interface that is completely out of focus and unreadable, its cool light spilling onto the keyboard and her hands typing, the lamp glowing out of focus behind, papers, notebook and a coffee mug at the desk edges, very shallow depth of field.

The plate actually used (k2-ots) is an over-the-shoulder edit of this frame with the screen a plain dark grey; its exact prompt was not kept. A plain screen is what the corner fit and the glass-reflection layer need (LESSONS 6).

**k3 · face**: a close-up of the woman reading her laptop, cool monitor light on her face. The exact prompt was not kept.

**k8 · eyes**
> Using image 1 for the woman's exact identity and round tortoiseshell glasses: extreme close-up of her eyes behind the glasses at night, warm amber lamp light on one side, cool blue-white monitor glow on the other, the laptop screen reflected as a small rectangle in the lenses, a hint of a relieved half-smile at the corner of the eyes, very shallow depth of field.

**k9 · feature hero**
> Using image 1 for the woman and image 2 for the desk, lamp and loft: low wide angle from behind and to the left of the woman seated at the white-oak slab desk working on her laptop at night, the lamp arching over the desk, tall steel-framed windows with distant city lights fill the background, deep teal-blue ambience; the upper right third of the frame is clean dark window and wall (negative space for a later graphic overlay). 24mm.

**k10 · hands**
> Using image 1 for her hands, thin silver ring and sleeve and image 2 for the desk: macro close-up of her hands lifting off a silver laptop keyboard and reaching for a white ceramic coffee mug on the white-oak desk beside a notebook and a pen, night, warm amber backlight, cool screen glow, extremely shallow depth of field.

**k11 · tabletop**
> Using image 2 for the desk and light: tabletop low angle along the white-oak desk at night, a white ceramic mug with steam sharp in the left foreground beside a notebook with a pen and a phone, the open silver laptop further back turned toward camera with its screen glowing out of focus, the lamp glowing above and behind, deep teal-blue ambience; the upper centre of the frame is clean dark wall (negative space for an overlay). Very shallow depth of field.

**k12 · night and dawn pair**: k12-night is the same framing at night with the lamp on (its prompt was not kept); k12-dawn was made **by editing it**:
> Using image 1 for the woman's exact identity, glasses and hoodie and image 2 for the desk, lamp and loft: symmetrical frontal medium-wide shot of the woman seated at the desk facing camera, early morning: soft pale dawn light pours through the tall windows behind her, sky a gentle peach and pale blue dawn with small soft clouds, the room neutral and bright, the lamp switched off. Her laptop stays open on the desk in front of her. She leans back in her chair relaxed and looks straight into the lens with a faint confident smile. Desk has papers, notebook, plant, mug. 35mm.

**k13 · end-card plate**
> Using image 1 for the woman's identity and hoodie and image 2 for the desk, lamp and loft: bright clean morning daylight in the same concrete loft office, static medium-wide shot from a slight side angle of the woman seated at the desk with her open laptop, a fresh coffee in hand, calm and satisfied, the lamp off, sunlight through the tall windows, nobody else in frame; the upper half of the frame is clean bright concrete wall and window (space for a title). 35mm.

Result: this replaced an earlier closing plate of colleagues walking around her, which review found meaningless.

### Clips (image-to-video from the keyframes)

Every motion prompt ends with "No cuts, no text."

| Shot | Keyframe | Length, res | Method | Motion prompt | Result |
|---|---|---|---|---|---|
| s01 cold open | k1 | 4 s, 1080p | GEN + CODE wordmark | Smooth slow forward dolly at ground level across the polished concrete floor toward the lit desk in the middle distance; the foreground chair leg and cable slide past and out of frame with motion blur; the woman at the desk keeps typing under the warm lamp; city lights twinkle softly through the windows. Steady cinematic camera. | Used 0.3–2.1 s |
| s02 screen plate | k2 | 6 s, **4K** | MIX (five shots) | Locked-off static camera, absolutely no camera movement. Over her shoulder: the woman types on the laptop keyboard, small natural movements of her fingers and head; the laptop and its screen stay perfectly still and the screen stays a plain dark grey; the lamp glows; city lights twinkle faintly. | Screen drift measured at 0 px over 6 s; one plate gave five screen shots at push-ins from 1.45× to 2.45× |
| s03 face | k3 | 3 s | GEN | Very slow push-in on the woman's face as she reads her laptop; she stops typing, her brow tightens, she exhales through her nose, tired and annoyed; cool monitor light flickers slightly on her face; background stays soft. | Used 1.0–1.8 s |
| s08 eyes | k8 | 3 s | GEN | Extreme close-up, almost static: her eyes behind the glasses read left to right, then relax, and the corners of her eyes crinkle into a small relieved smile. No blink at the end. | Used 1.6–2.16 s |
| s09 feature hero | k9 | 4 s | MIX | Very slow lateral camera drift to the right behind the woman as she works at her laptop at night under the lamp; she types steadily, calm; city lights twinkle through the tall windows; the upper right of the frame stays clean and dark. Steady cinematic camera. | Used 0.6–2.76 s; the CODE panel sits in the clean third |
| s10 hands | k10 | 3 s | GEN | Macro: her hands lift off the laptop keyboard and calmly pick up the white coffee mug and lift it out of frame; the laptop stays still; shallow depth of field, warm and cool light. | Used 1.0–1.52 s |
| s11 tabletop | k11 | 3 s | MIX | Locked-off static camera, no camera movement. Steam rises gently from the coffee mug; the laptop screen glows and stays perfectly still; the lamp glows; city lights twinkle. | Used 0.5–2.1 s, with a second CODE panel |
| s12 dawn | k12-night → k12-dawn (first/last frame) | 4 s | GEN | Static camera, one continuous shot, time-lapse: night slowly turns to early morning, the windows go from dark blue night to soft peach and pale blue dawn, the room brightens to neutral daylight, the lamp switches off. The laptop stays open and completely still on the desk the whole time; nobody touches it. The woman sits back in her chair, relaxes her shoulders and ends looking straight into the lens with a faint confident smile. | Used 0.2–4.0 s, sped up to 1.08 s. An earlier version asked her to close the laptop during the change, and her hands twitched |
| s13 end card | k13 | 4 s | GEN + CODE tagline and wordmark | Static camera. Calm bright morning: the woman takes a slow sip of coffee, smiles to herself and glances at her laptop; sunlight drifts across the concrete wall; nobody else in the room. | Used 0.5–2.9 s under the tagline and wordmark |

### Never generate these (CODE)

- Everything on the laptop screen, every message, every floating card, panel, bar, counter and highlight.
- The wordmark in the cold open and on the end card, and the tagline.
- Any legal line.

They are drawn in `template/scenes.html` and rendered per frame by `template/render.mjs`.


## Prop swap across keyframes (what the final cut did)

1. Define the new prop once, on the widest keyframe (edit model, one input image):

> Edit image 1. Remove the black arc floor lamp with the large dome shade completely (no dome, no bulb, no arc, nothing hanging over the desk). In its place put a modern minimalist linear floor lamp: one slim vertical LED light bar about 1.7 m tall and 4 cm wide in a thin matte black aluminium frame, standing on a small square matte black base just beside the desk, the bar glowing warm amber along its whole length and casting warm light across the desk and the woman. Keep everything else exactly the same: camera, framing, the woman, the desk and every object on it, the loft, the windows, the light mood.

   The model drew it as an L: a vertical bar with a horizontal glowing arm over the desk. We kept that.

2. Crop the new lamp out of that frame as a close-up (about 560 × 800 px) and use the crop as image 2 for every other keyframe:

> Edit image 1 only. Image 2 is just a close-up reference photo of a lamp design; do not copy its framing, desk or room. In image 1, remove the black floor lamp with the large round dome shade completely (no dome, no round shade, no bulb, no arc). Put the lamp design from image 2 in its place: an L-shaped linear LED light bar floor lamp, a slim vertical glowing bar on a small black base standing beside the desk with a slim horizontal glowing bar arm reaching over the desk, warm amber light. {per-shot note} Everything else in image 1 stays pixel-identical: same camera angle, same framing and crop, same woman and pose, same desk and objects, same laptop and screen, same windows.

   Outcome: passing the whole wide frame as image 2 (our first try) made the model copy the wide composition into six of eight keyframes. With the crop, framing held; one insert put the lamp in the foreground on the desk and was redone with "no lamp is visible in this shot; the warm light comes from off-screen".

3. For the night-to-dawn pair, edit the night frame first, then derive the dawn frame from it ("keep image 1 exactly … change only the time, light and her expression … the lamp is switched off, its bars matte white"). Two separately edited frames would put the lamp in different places and the interpolation would morph it.
