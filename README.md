# lumiere

**English** | [中文](README.zh.md)

[![SINGULARITY teaser (35 s): click to watch](docs/cover.jpg)](https://github.com/jyuwaaw/lumiere/releases/download/singularity-assets-v1/lumiere_teaser_720p.mp4)

Full film on Bilibili: (link after publishing)

An open playbook of video styles, named after the Lumière brothers, who invented cinema.

Each style is a complete, reusable recipe. It covers the keywords and references, the emotional arc and shot grammar, the look and sound design, the exact prompts used, the mistakes made along the way, and a working template you can render from. The goal is that your next video in a style starts from everything learned last time, not from scratch.

## Styles

| Style | In one line | Made with it |
|---|---|---|
| [screen-life-singularity](styles/screen-life-singularity/STYLE.md) | Cinematic fake screen recording: the camera hugs the screen while an AI takes over the computer and solves a problem no human has, and the content is real | SINGULARITY (2:52, 4K) |
| [archival-fable-somewhere-to-be](styles/archival-fable-somewhere-to-be/STYLE.md) | A parable told over archival engravings and 16mm footage with a whispered fairy-tale voiceover; every image of the answer is a real product capability, and the brand comes only at the end | Somewhere to Be (1:46, 1080p) |
| [cinematic-night-to-dawn](styles/cinematic-night-to-dawn/STYLE.md) | A live-action product spot with one silent lead and a conversational voiceover: the problem lands at night, product UI floats in the room as glass cards, and one in-shot relight turns the night into dawn | an internal 16.8 s product short (unreleased) |
| [silent-anxiety-to-calm](styles/silent-anxiety-to-calm/STYLE.md) | No voiceover, no captions: escalating real-world distractions cut about once a second until a collapse, one keystroke, then the world goes dark except one beam of light | not yet (reverse-engineered from a reference film) |
| [ui-command-macro](styles/ui-command-macro/STYLE.md) | A launch film shot entirely inside the product UI like macro photography: tilted plane, a thin band of focus, two prompts that find and then make, no voiceover | not yet (reverse-engineered from a reference film) |

## What's in a style folder

| File | What it holds |
|---|---|
| `STYLE.md` | keywords, references, emotional arc, shot grammar, look and sound recipes, cost |
| `LESSONS.md` | what went wrong, what reviewers caught, what to do from the start next time |
| `prompts/` | the original prompts for AI music, sound effects, images and video, with notes on how each turned out |
| `template/` | reusable code and scripts that render the film |
| `credits.md` | asset sources, licences and attributions |

Every document is in English, with a Chinese version alongside it as `*.zh.md`.

## Measuring tools

[`tools/measure/`](tools/measure/README.md) measures a reference film (cuts, shot lengths, loudness, beat, cut-to-sound sync, relights, density) and, with the same numbers, your own render against a style's spec. [`tools/check_plan.py`](tools/check_plan.py) checks a storyboard's plan against a style's `spec.json` before anything is generated.

## Checklists

- [Before rendering](checklists/before-render.md)
- [Before publishing](checklists/before-publish.md)

## Contributing a style

Start from [`styles/_template/`](styles/_template/) and read [CONTRIBUTING.md](CONTRIBUTING.md). Lessons learned are the most valuable part, so write `LESSONS.md` first.

## License

Docs are under CC BY 4.0 and code under MIT; see [LICENSE](LICENSE). Third-party assets keep their own licences, listed in each style's `credits.md`.

---

The first style was made by Claude (Opus 5.5) working in [CoreSpeed](https://corespeed.io)'s Agent Ensemble, with music, sound effects and live-action shots generated through CoreSpeed's media tools.
