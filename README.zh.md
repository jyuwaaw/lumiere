# lumiere

[English](README.md) | **中文**

[![SINGULARITY 预告（35 秒）：点击观看](docs/cover.jpg)](https://github.com/jyuwaaw/lumiere/releases/download/singularity-assets-v1/lumiere_teaser_720p.mp4)

完整版在 B 站：（发布后补上链接）

一个开放的视频风格手册，取名自发明电影的卢米埃尔兄弟。

每种风格都是一份完整、可复用的配方，包括：
- 关键词和参考片
- 情绪弧线和分镜语法
- 画面和声音设计
- 用过的提示词原文
- 踩过的坑
- 一份能直接渲染出片的模板

目标是：下次做同一种风格的视频时，从上次学到的所有东西开始，而不是从零开始。

## 风格索引

| 风格 | 一句话 | 代表作 |
|---|---|---|
| [screen-life-singularity](styles/screen-life-singularity/STYLE.zh.md) | 伪录屏电影风：镜头贴着屏幕拍，AI 接管电脑解决一个人类没解决的问题，内容是真的 | SINGULARITY（2:52，4K） |
| [archival-fable-somewhere-to-be](styles/archival-fable-somewhere-to-be/STYLE.zh.md) | 用档案铜版画和 16mm 胶片讲寓言，配耳语般的童话旁白；答案里的每个画面都是产品的真实能力，品牌只在最后出现 | Somewhere to Be（1:46，1080p） |
| [cinematic-night-to-dawn](styles/cinematic-night-to-dawn/STYLE.zh.md) | 实拍产品片：一个不说话的主角配口语化旁白，问题在深夜出现，产品 UI 以玻璃卡片浮在空间里，一个镜头内的换光把深夜变成黎明 | 一支内部 16.8 秒产品短片（未发布） |
| [silent-anxiety-to-calm](styles/silent-anxiety-to-calm/STYLE.zh.md) | 无旁白无字幕：真实的干扰一步步升级，约一秒一刀剪到崩溃，一下按键，然后世界暗下来只剩一束光 | 还没有（从参考片反推） |
| [ui-command-macro](styles/ui-command-macro/STYLE.zh.md) | 整支片子都在产品 UI 里拍，像产品微距摄影：斜放的平面、极薄的焦平面，两条指令先找再做，没有旁白 | 还没有（从参考片反推） |

## 每个风格文件夹里有什么

| 文件 | 内容 |
|---|---|
| `STYLE.md` | 关键词、参考片、情绪弧线、分镜语法、画面和声音配方、成本 |
| `LESSONS.md` | 哪里出了错、审片时被指出的问题、下次一开始就该怎么做 |
| `prompts/` | AI 配乐、音效、图片、视频的提示词原文，以及每条的效果说明 |
| `template/` | 能渲染出片的可复用代码和脚本 |
| `credits.md` | 素材来源、许可和署名 |

所有文档以英文为主，中文版是同目录下的 `*.zh.md`。

## 测量工具

[`tools/measure/`](tools/measure/README.zh.md) 用来测量参考片（切点、镜长、响度、节拍、切点与声音的对齐、镜头内换光、信息密度），也用同一套数字把你自己的成片和风格规格逐项对照。[`tools/check_plan.py`](tools/check_plan.py) 在生成任何素材之前，拿分镜的计划和风格的 `spec.json` 逐条核对。

## 通用清单

- [出片前自检](checklists/before-render.zh.md)
- [发布前检查](checklists/before-publish.zh.md)

## 贡献一种风格

从 [`styles/_template/`](styles/_template/) 开始，并阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。踩坑记录是最值钱的部分，所以先写 `LESSONS.md`。

## 许可

文档采用 CC BY 4.0，代码采用 MIT，见 [LICENSE](LICENSE)。第三方素材保留各自的许可，列在每种风格的 `credits.md` 里。

---

第一种风格由 Claude（Opus 5.5）在 [CoreSpeed](https://corespeed.io) 的 Agent Ensemble 里完成，配乐、音效和真人镜头都通过 CoreSpeed 的媒体工具生成。
