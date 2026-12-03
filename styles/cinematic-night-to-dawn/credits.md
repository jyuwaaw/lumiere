# Credits: cinematic night to dawn

## Reference

- "Revolut Business - one platform for all your business finances", channel Revolut Business, 30 s, uploaded 2025-05-16: https://www.youtube.com/watch?v=3_1byVYvlM8
- It was measured for this style (cuts, loudness, onsets, luma, word timings). It is linked only: no frames, audio, transcript or contact sheets from it are in this repo. Its names, marks and footage belong to their owners.

## Generated assets

- None included. The film this recipe was used for is an internal, unreleased product short; its keyframes, clips, voice and music stay private.
- Models named in `prompts/`: `google/gemini-omni-flash/v1.2/image-to-video` for the clips; an image model with multi-reference editing for the keyframes; a TTS model; a music model with composition plans.

## Fonts

- **Inter** (Rasmus Andersson), SIL Open Font License 1.1: UI, cards, the tagline.
- **JetBrains Mono** (JetBrains), SIL Open Font License 1.1: terminals.
- Neither is bundled. Install them on the machine that renders `template/scenes.html`.

## Code and libraries

- `template/` is MIT, like all code in this repo.
- It loads, but does not include: GSAP (GreenSock's own standard licence, free to use), Puppeteer (`puppeteer-core`, Apache 2.0), and calls ffmpeg, Python with numpy and Pillow, and Chrome or Chromium. Check each licence for your use.
- The wordmark in the template is a placeholder. Use your own brand's wordmark; don't use another company's.
