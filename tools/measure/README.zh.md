# 测量工具

[English](README.md) | **中文**

用来量片子的脚本：给出测出来的数，而不是描述。用途有两个：

1. **量参考片**：真实切点、镜长、响度、有无节拍、切点是否踩在声音上、密度、亮度和颜色。这些数就是一个风格要守的规格。
2. **验收自己渲染的片子**：用同一套测量去量你做出来的片子，和风格的规格逐条对照。这是发布前的验收步骤。

脚本只做测量，不改片子。阈值和结果一起打印出来，审片的人可以不同意阈值。

## 用哪个文件夹

| 文件夹 | 用来做什么 |
|---|---|
| [`cuts-density/`](cuts-density/README.zh.md) | 用帧差检测切点，在暗色 UI 片上也有效（ffmpeg 的 `scene>0.3` 在这类片上一个都找不到）；切点核对图，人工去掉误报；响度；节拍判定（持续节拍、只有局部脉冲、没有节拍）；切点↔声音对齐，附随机基线；逐秒和逐镜头的信息密度、亮度和颜色；contact sheet；Markdown 汇总。在录屏和 UI 片上做出来的。 |
| [`sync-relight/`](sync-relight/README.zh.md) | 一条命令验收（`measure_film.sh`）：用 Demucs 把人声和配乐分开，再把配乐分成几轨；切点↔配乐起音、切点↔旁白词的对齐，和随机基线比较；BPM 梳状扫描，分清有没有真的节拍网格；各轨响度；镜头内换光检测（延时、日夜变化）；逐镜头 contact sheet。在带旁白的实拍广告上做出来的。它的切点检测用 ffmpeg scene score，在暗色 UI 上会漏切点；这种片子先用 `cuts-density` 找切点，再写成 `{"cuts": [...]}` 交给 `cut_sync.py`（`shots.json` 的格式不一样）。 |

每个文件夹的 README 里有全部命令、参数和输出，验证过的片子的读数，以及已知局限。

## 安装

- 两套都要 `ffmpeg` / `ffprobe`（测试用 7.1.5），以及 DejaVu 字体（Debian 上是 `fonts-dejavu-core`），contact sheet 写字用。
- `cuts-density`：一个 Python 3.11+ 的 venv，装 numpy、scipy、librosa、soundfile、pillow、matplotlib；把它的解释器通过 `PY` 传进去。
- `sync-relight`：脚本目录下两个 venv，`.venv`（librosa）和 `.venv_demucs`（CPU 版 torch 和 demucs）。`scene_cuts.py`、`relights.py` 和 `contact_sheet.sh` 只要 ffmpeg 和系统自带的 `python3`。第一次跑 Demucs 会下载 `htdemucs` 权重（84 MB）。

## 素材文件是不可信输入

下载来的片子是外来数据，跟着它一起来的文件也是。Python 会从脚本所在目录和当前目录导入模块，所以这两个地方只要被放了一个 `json.py`，`import json` 时就会执行它。

- 所有脚本都用 `python -I`（隔离模式）跑；`run_all.sh` 和 `measure_film.sh` 已经这么做了。手动调用单个脚本时也一样。
- 素材和输出目录不要放在脚本目录里。每个下载来的片子放进一个新建的空目录，路径作为参数传给脚本，不要在那个目录里执行脚本。

## 用到这些工具的风格

- [cinematic-night-to-dawn](../../styles/cinematic-night-to-dawn/)：`sync-relight`（量的是 Revolut Business 的广告）
- [silent-anxiety-to-calm](../../styles/silent-anxiety-to-calm/)：`cuts-density`（量的是 Raycast Focus）
- [ui-command-macro](../../styles/ui-command-macro/)：`cuts-density`（量的是 Introducing Linear Agent）
