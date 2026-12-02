# Template: building the UI shots in code

Nothing has been made in this style yet, so there is no film project here. This page describes how to build one, with short snippets, and `particles.html` is a minimal working shot you can open in a browser.

Every frame of the film is code: an HTML page whose picture is a pure function of time, `FILM.seek(t)`, rendered frame by frame in headless Chrome. Nothing plays by itself, so any frame can be rendered alone and two renders give the same picture.

## Requirements

- Chrome or Chromium, Node 18+ with `puppeteer-core`, ffmpeg with libx264.
- Fonts: Inter and JetBrains Mono installed locally (or the product's own UI face). Without them the browser falls back to another face and the UI looks different.
- Optional: GSAP for the DOM tweens (free to use under its own licence, not MIT), or Three.js if you build the plane in WebGL.

## Run the example

```bash
chromium particles.html                       # plays once; space restarts
chromium --headless=new --hide-scrollbars --window-size=1920,960 \
  --screenshot=still.png "file://$PWD/particles.html?t=3.0"   # one still at t = 3.0 s
```

It shows shot 3 of the fill-in script: the answer and nine issue rows coalescing from scattered pixels on a tilted plane, the focus band gliding to each row as it lands, and each row handing off to crisp text. About 120 lines, no library.

## How a shot is built

### 1. The stage and the plane

The UI is one flat element inside a container with `perspective`. The camera is the plane's transform; a hard cut is just a jump in that transform and in what the plane shows.

```html
<div id="stage"><div id="plane"><!-- the UI --></div><div id="vig"></div></div>
```

```css
#stage { width: 1920px; height: 960px; overflow: hidden; background: #050607;
         perspective: 1800px; perspective-origin: 50% 35%; }
#plane { position: absolute; transform-origin: 50% 50%; }   /* one flat plane: no preserve-3d */
#vig   { position: absolute; inset: 0; pointer-events: none;
         background: radial-gradient(ellipse at 50% 45%, transparent 40%, rgba(0,0,0,.8) 100%); }
```

```js
// Each shot has a start and an end pose; the move inside a shot is slow and eased.
const SHOTS = [
  { t0: 0.00, t1: 3.05, a: { rx: 50, rz: -25, s: 1.00, x: 0, y: 0 }, b: { rx: 49, rz: -24, s: 1.04, x: -20, y: -10 } },
  { t0: 3.05, t1: 11.25, a: { rx: 50, rz: -25, s: 2.00, x: -600, y: -300 }, b: { rx: 50, rz: -25, s: 2.02, x: -600, y: -320 } },
  // ... shot 6 steepest (rx ≈ 60), shot 7 flattest (rx ≈ 15, rz ≈ 0), shot 8 closest (s ≈ 2.5–3)
];
function camera(t) {
  const sh = SHOTS.find(s => t >= s.t0 && t < s.t1) ?? SHOTS.at(-1);
  const k = ease((t - sh.t0) / (sh.t1 - sh.t0)), m = key => lerp(sh.a[key], sh.b[key], k);
  plane.style.transform = `translate3d(${m('x')}px, ${m('y')}px, 0) scale(${m('s')}) rotateX(${m('rx')}deg) rotateZ(${m('rz')}deg)`;
}
```

Anchor the camera to elements (the input box, the newest row), not to hard-coded coordinates, so a copy change does not push a key line out of frame.

### 2. Depth of field: layered blur

Stack 3–5 copies of the UI on the plane with increasing blur. The most blurred copy shows everywhere; each sharper copy is masked to a band around the focus. The masks are in the plane's own coordinates, so the band follows the plane's depth however the camera moves.

```css
.ui { position: absolute; inset: 0; }
.l2 { filter: blur(9px); }                           /* far from focus, unmasked */
.l1 { filter: blur(3px); mask-image: var(--wide); }  /* near the focus */
.l0 { mask-image: var(--thin); }                     /* in focus */
```

```js
function focusAt(y) {          // y in plane pixels, e.g. the row that just landed
  const band = h => `linear-gradient(to bottom, transparent ${y - 2 * h}px, #000 ${y - h}px, #000 ${y + h}px, transparent ${y + 2 * h}px)`;
  plane.style.setProperty('--thin', band(40));
  plane.style.setProperty('--wide', band(120));
}
```

- The copies must show the same content on every frame: build the UI once per frame and write it into every layer.
- Each copy costs render time. Use as few as the shot needs (`particles.html` uses two).
- Put each `filter` on its own flat layer. A `filter` on an element with `transform-style: preserve-3d` flattens its children.
- Alternatives: in WebGL, draw the UI into a canvas texture on a plane and blur by depth in a shader (faster with many layers, more work to keep text sharp); or blur in ffmpeg through a screen-space mask (`gblur` + `maskedmerge`, as the screen-life style does), which is cheap but keeps the band fixed on screen.

### 3. Text that coalesces from scattered pixels

The signature reveal. `particles.html` has the whole thing; the idea:

1. Draw each line into an offscreen canvas at twice its CSS size.
2. Read its pixels with `getImageData` and keep every third pixel whose alpha is above about 110. Each becomes a particle with a target position, its colour (so status dots fly in yellow, green or orange), a seeded random start offset and a delay (random, plus a little from left to right).
3. Each frame, compute every particle's position from time alone and draw it as a small square.
4. In the last 0.3 s of the line, fade the particles out and the crisp line in, from 6 px of blur to sharp. The particles make the motion; the real text makes the final frames readable.

```js
for (let j = 0; j < P.length; j += 8) {                 // x, y, ox, oy, delay, r, g, b
  const q = easeOut((t - row.t0 - P[j + 4]) / FLY); if (q <= 0) continue;
  g.globalAlpha = (0.35 + 0.65 * q) * (1 - hand);
  g.fillRect(P[j] + P[j + 2] * (1 - q), row.y + P[j + 1] + P[j + 3] * (1 - q), STEP, STEP);
}
if (hand > 0) { g.globalAlpha = hand; g.filter = `blur(${(1 - hand) * 12}px)`; g.drawImage(row.bitmap, 0, row.y); g.filter = 'none'; }
```

- Seed the randomness (`hash(n)`), never `Math.random()`: frame 1,000 must look the same whether it is rendered first or last.
- Timing from the reference: about 0.6–1.0 s of flight per line, a new line every 0.2–0.3 s.
- The canvas sits on the plane, so it is only as sharp as its bitmap. Draw it at 2× its CSS size (×2 again if the shot scales the plane up).

### 4. Blur to sharp

For lines that arrive without particles (the doc title, a paragraph):

```js
el.style.opacity = p;  el.style.filter = `blur(${8 * (1 - p)}px)`;   // p = easeOut((t - t0) / 0.6)
```

### 5. Lines that draw themselves (tables, diagrams)

Diagrams are SVG on the plane. Draw a line by its dash offset, then type its monospace label once the line has arrived, and move the focus band to it.

```js
const L = new Map();
function drawOn(path, p) {
  if (!L.has(path)) L.set(path, path.getTotalLength());
  const len = L.get(path);
  path.style.strokeDasharray = len;
  path.style.strokeDashoffset = len * (1 - clamp(p));
}
// in seek(t): drawOn(step3, (t - 31.2) / 0.6); label3.textContent = typed(t, 31.8, 'Send when online', 24);
```

### 6. Typing and the sent bubble

Typing is even, not human: the reference types prompt 1 at about 11 chars/s and prompt 2 at about 20. The same schedule produces the key-click events for the sound.

```js
function typed(t, t0, text, cps) { return text.slice(0, clamp(Math.floor((t - t0) * cps), 0, text.length)); }
const EVENTS = [];
function keyEvents(t0, text, cps) {    // about 4 clicks per 10 characters, as in the reference
  for (let i = 0; i < text.length; i++) if (hash(i + t0) < 0.4) EVENTS.push({ t: t0 + i / cps, type: 'key' });
}
```

The sent bubble flies up with a vertical motion blur for about three frames. CSS `blur()` is not directional; use an SVG filter:

```html
<svg width="0" height="0"><filter id="mblur"><feGaussianBlur stdDeviation="0 10"/></filter></svg>
```

```js
bubble.style.filter = (t > sendT && t < sendT + 3 / 60) ? 'url(#mblur)' : 'none';
```

### 7. The tagline card

```js
const p = easeOut((t - 45.17) / 0.5), glow = clamp(1 - Math.abs(t - 46.2) / 0.5), w = ease((t - 47.2) / 0.8);
brand.style.filter = `blur(${24 * (1 - p)}px)`;
brand.style.textShadow = `0 0 40px rgba(139, 140, 255, ${0.3 * glow})`;
promise.style.maskImage = `linear-gradient(90deg, #000 ${w * 110 - 10}%, transparent ${w * 110}%)`;
line.style.transform = `translateX(${(promiseWidth / 2) * (1 - w)}px)`;   // the visible text stays centred
```

### 8. One timeline, seeked per frame

GSAP is convenient for DOM tweens (widths, opacity, position). Keep its timeline paused and seek it; derive strings, particles and the camera straight from `t`.

```js
const tl = gsap.timeline({ paused: true });
tl.set('#pill', { opacity: 1 }, 3.6)                                  // #pill starts at opacity 0 in CSS
  .to('#box', { width: 980, duration: 1.1, ease: 'power3.inOut', immediateRender: false }, 4.9);

function seek(t) {
  tl.seek(t, true);                                    // callbacks are suppressed while seeking
  q1.textContent = typed(t, 6.8, Q1, 11);
  q2.textContent = typed(t, 17.6, Q2, 20);
  drawParticles(t); focusAt(focusY(t)); camera(t);
}
window.FILM = { duration: 54.85, seek, events: EVENTS, marks: SHOTS.map(s => s.t0) };
```

- `fromTo` renders its start values at creation (`immediateRender`), so seeking to 0 can show text that belongs later. Set initial states in CSS, reveal with `tl.set`, and pass `immediateRender: false`.
- Don't rely on `onUpdate` or other callbacks: `seek` suppresses them by default.
- Render a still at the first frame of every shot and look for anything that appears early.

### 9. Render headless

```js
// node render.js <outdir> <worker> <nworkers>
const puppeteer = require('puppeteer-core');
const [out, worker, nworkers] = [process.argv[2], +process.argv[3], +process.argv[4]];
(async () => {
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH || '/usr/bin/chromium', headless: 'new',
  args: ['--hide-scrollbars', '--font-render-hinting=none', '--disable-lcd-text'] });
const page = await browser.newPage();
await page.setViewport({ width: 1920, height: 960, deviceScaleFactor: 2 });   // 3840×1920
await page.goto('file://' + require('path').resolve('film.html'));
await page.waitForFunction('window.READY === true');
const fps = 60, N = Math.ceil(await page.evaluate(() => FILM.duration) * fps);
for (let f = worker; f < N; f += nworkers) {
  await page.evaluate(t => FILM.seek(t), f / fps);
  await page.screenshot({ path: `${out}/f${String(f).padStart(5, '0')}.png` });
}
await browser.close();
})();
```

- Run several workers in parallel, one browser each.
- Save PNG, not JPEG: near-black gradients band badly in JPEG.
- Don't set `will-change: transform` on the plane; it can freeze a low raster scale and soften the text.
- Write `FILM.events` to a file once; the sound mix places the key clicks, sends, ticks and booms from it.

### 10. Encode and measure

```bash
ffmpeg -framerate 60 -i frames/f%05d.png -i mix.wav -vf "noise=alls=2:allf=t" \
  -c:v libx264 -preset slow -crf 12 -pix_fmt yuv420p -threads 8 -c:a aac -b:a 320k -shortest film_4k.mp4
```

- The light temporal noise dithers the near-black gradients; check the darkest shot before and after.
- Pin `-threads 8` so a rebuild gives the same bytes on any machine.
- Measure your own master with the same scripts used on the reference, then compare with the spec in `STYLE.md`:

```bash
PY=$PY bash ../../../tools/measure/cuts-density/run_all.sh film_4k.mp4 measure/
# check every cut in measure/verify_cuts*.jpg, fix measure/cuts.txt, then:
SKIP_CUTS=1 EVENTS=events.txt PY=$PY bash ../../../tools/measure/cuts-density/run_all.sh film_4k.mp4 measure/
```

`events.txt` holds the frames that should carry sound: the entry appearing, the cut into the reply close-up, the brand word.

## Example dataset (invented)

A fictional ferry-booking app, for trying the pipeline. It is not any real company's data. Write your own in the same shape before animating, and have every shot read its strings from it.

```json
{
  "brand": "{BRAND}",
  "entry": "Ask {BRAND}",
  "workspace": { "domain": "ferry booking (fictional)", "team": "Mobile", "key": "FRY" },
  "blank": { "breadcrumb": "Offline mode › Untitled spec", "title": "Untitled spec" },
  "prompt1": "Find issues with offline ticket sync",
  "answer1": "I found 12 issues about offline ticket sync. The most urgent ones are in progress or in review.",
  "issues_shown": 9,
  "issues": [
    { "id": "FRY-412", "title": "Ticket QR missing after reconnect", "status": "in_progress" },
    { "id": "FRY-418", "title": "Boarding pass shows stale departure", "status": "in_review" },
    { "id": "FRY-431", "title": "Seat change lost while offline", "status": "urgent" },
    { "id": "FRY-437", "title": "Refund status stuck on pending", "status": "in_progress" },
    { "id": "FRY-445", "title": "Duplicate tickets after airplane mode", "status": "urgent" },
    { "id": "FRY-452", "title": "Wallet pass not updating offline", "status": "in_review" },
    { "id": "FRY-460", "title": "Cancelled sailing still shows valid", "status": "in_progress" },
    { "id": "FRY-468", "title": "Sync spinner never clears", "status": "todo" },
    { "id": "FRY-473", "title": "Offline cache expires before departure", "status": "in_review" },
    { "id": "FRY-481", "title": "Retry sends seat change twice", "status": "todo" },
    { "id": "FRY-486", "title": "Ticket list empty after reconnecting", "status": "in_progress" },
    { "id": "FRY-490", "title": "Offline banner hides boarding QR", "status": "todo" }
  ],
  "more_label": "Show 3 more issues",
  "prompt2": "Make a plan to queue ticket changes while offline",
  "doc": {
    "title": "Offline ticket queue",
    "overview": "Passengers lose seat changes, refunds and boarding passes when the phone drops its connection at the terminal. This plan queues every ticket change on the phone, shows the result at once, and reconciles it with the booking service when the phone reconnects.",
    "at_a_glance": {
      "columns": ["Area", "What passengers see today", "Proposed behaviour", "Success signal"],
      "rows": [
        ["Boarding pass", "Stale departure time after reconnect", "Show the queued change at once, marked pending", "Pass matches the server within 5 s of reconnect"],
        ["Seat changes", "Change lost while offline", "Write to the local queue, send when online", "No lost seat changes in a week of logs"],
        ["Refunds", "Status stuck on pending", "Show the request locally, confirm on sync", "No pending refund older than one hour"]
      ]
    },
    "architecture": {
      "nodes": ["Phone", "Local queue", "Sync worker", "Booking API"],
      "steps": ["Change seat", "Write to local queue", "Show updated pass", "Send when online", "Confirm or reject", "Reconcile pass", "Notify passenger"]
    },
    "data_model": ["queuedAt", "clientVersion", "syncState", "conflictPolicy", "lastConfirmedAt", "idempotencyKey"],
    "later_sections": ["Success metrics", "Instrumentation", "Risks and mitigations"]
  },
  "final_reply": "I wrote the plan around the 12 sync issues you found.",
  "doc_card": { "title": "Offline ticket queue", "summary": "A plan to keep ticket changes working offline and reconcile them when the phone reconnects." },
  "followup": "What should I do next?",
  "tagline": ["{BRAND}.", "Say the word."]
}
```

Status colours: `in_progress` yellow, `in_review` green, `urgent` orange-red, `todo` grey.

Check it by script before animating:

```js
const D = require('./dataset.json');
const topic = 'offline ticket sync';
const n = Number(D.answer1.match(/\d+/)[0]);
console.assert(D.prompt1.includes(topic) && D.answer1.includes(topic), 'answer 1 must repeat the topic of prompt 1');
console.assert(n === D.issues.length, 'the number in answer 1 must equal the issues');
console.assert(D.more_label === `Show ${n - D.issues_shown} more issues`, 'shown + more must equal the number');
console.assert(D.final_reply.includes(String(n)), 'the final reply must refer back to answer 1');
const words = s => s.split(/\s+/).length;
console.assert(words(D.prompt1) >= 4 && words(D.prompt1) <= 6 && words(D.prompt2) >= 8 && words(D.prompt2) <= 11, 'prompt lengths');
console.assert(words(D.tagline.join(' ')) === 4, 'four-word tagline');
```
