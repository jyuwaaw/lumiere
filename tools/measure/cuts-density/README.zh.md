# 成片测量工具：切点与密度（cuts-density）

[English](README.md) | **中文**

拆解 Introducing Linear Agent 时写的测量脚本，已改成通用工具。用途有两个：

1. 量参考片：真实切点、镜长、响度、有无节拍、切点和声音是否对齐、信息密度、亮度和颜色。
2. **成片验收**：用同一套测量去量我们自己做出来的片子，和模板里的硬约束（镜长、logo 出现时间、响度、切点是否卡拍等）逐条对照。

所有数字都是测出来的，阈值都写在输出里，审片的人可以不同意阈值。

- 已在两支片子上验证：
  - Introducing Linear Agent（60 fps，暗色 UI，零旁白）：找出 9 个切点，与人工逐帧核对的结果一致。
  - Raycast Focus（23.976 fps，实拍快剪）：检测出 41 个候选，人工核对后去掉 3 个误报，剩 38 个切点。

## 环境

- `ffmpeg` / `ffprobe`（测试用 7.1.5）
- Python 3.11+，以及 numpy、scipy、librosa、matplotlib、pillow、soundfile（测试用 numpy 2.5.5、scipy 1.18.1、librosa 1.0.1、matplotlib 3.11.2、pillow 13.0.0、Python 3.13）
- 字体 DejaVu（Debian 自带 `/usr/share/fonts/truetype/dejavu/`），contact sheet 写字用

```bash
uv venv .venv && uv pip install --python .venv/bin/python numpy scipy librosa soundfile pillow matplotlib
export PY=$PWD/.venv/bin/python
```

素材属于不可信输入，所以脚本都用 `python -I` 跑，`run_all.sh` 已经这么做了。素材和输出目录不要放在脚本目录里。

## 推荐流程（两遍）

```bash
# 第 1 遍：全自动跑一遍
PY=$PY bash run_all.sh master.mp4 out/            # 音轨默认从视频里抽；也可以把单独音轨作为第 3 个参数

# 人工核对切点：看 out/verify_cuts*.jpg，每行依次是"切前一帧 | 切后第一帧 | 切后 +3 帧"
# 把误报从 out/cuts.txt 里删掉（漏掉的切点手动加上），一行一个秒数

# 第 2 遍：沿用改过的 cuts.txt，重算音频对齐、密度、contact sheet 和汇总
SKIP_CUTS=1 EVENTS=events.txt LABELS=labels.txt PY=$PY bash run_all.sh master.mp4 out/
```

- `events.txt`（可选）：一行写一个"秒数 说明"，比如 `36.286 产品窗口第一帧`。用来检查某个画面事件有没有配声音。
- `labels.txt`（可选）：一行一个镜头说明，写到 contact sheet 上。
- 最后的汇总在 `out/measured_auto.md`。

## 各脚本：输入、输出、用法

### `cuts.py`：硬切检测

```bash
$PY -I cuts.py VIDEO OUTDIR [--ratio 4] [--min-diff 0.6] [--window 31] [--isolation 2] [--size 192x96] [--merge 0.1]
```

- **输入**：视频文件，任意容器，按恒定帧率处理。
- **输出**：
  - `cuts.txt`：每行一个切点，单位秒，取新镜头第一帧的时间。
  - `shots.json`：镜头表；统计（镜头数、平均镜长、中位数、最短、最长）；每个候选的 diff / ratio / isolation；以及被拒绝的"多帧连续变化"。
  - `diff.npy`：每帧的 [时间, 差分, 亮度]。
- **原理**：逐帧灰度差分 ÷ 前后 31 帧中位数 > 4，**并且**是孤立的单帧尖峰（比左右邻帧大 2 倍以上）。连续几帧的大变化（UI 飞入、甩镜、气泡上飞）会记成 burst，不算切点。
- **为什么不用 `ffmpeg select='gt(scene,0.3)'`**：暗色 UI 片真实切点的 scene score 只有 0.07–0.2。0.3 在 Linear 片上一个切点都找不到。
- **已知误报**（Raycast 上出现过）：画面内某个灯突然亮、文字一帧内出现、启动器结果列表一帧刷新。所以必须过一遍 `verify_cuts.py`。
- **不检测**：叠化、淡入淡出、划变。这类转场看 contact sheet。

### `verify_cuts.py`：切点核对图

```bash
$PY -I verify_cuts.py VIDEO OUTDIR/shots.json OUT.jpg [--extra 13.9,24.0] [--per-page 24]
```

- **输出**：每个候选一行，依次是切前一帧、切后第一帧、+3 帧，标出 diff / ratio / isolation。超过一页会自动分成 `_p2`、`_p3`。
- `--extra` 可以额外加任意时间点（比如被拒绝的 burst），确认它们确实不是切点。

### `audio_measure.py`：响度、节拍、起音、静音、和声、切点与声音对齐

```bash
$PY -I audio_measure.py AUDIO OUTDIR [--cuts cuts.txt] [--events events.txt]
```

- **输入**：任意 ffmpeg 能读的音频或视频，内部用 ffmpeg 解码。librosa / soundfile 读不了 webm 和 mp4，所以别直接喂给 librosa。
- **输出**：`audio.json` 和 `audio_analysis.png`（频谱 + 起音 + 分频段起音 + RMS，红线是切点）。
- 输出各项：
  - `loudness`：ffmpeg ebur128 的积分响度（LUFS）、LRA、真峰值（dBTP）。注意：YouTube 下载的 opus/aac 解码后真峰值可能 > 0，那是编码造成的，不代表母版削波。
  - `tempo`：
    - `librosa_beat_track_bpm`：**它永远会给一个数**，无节拍的片子也会给。Linear 片上它报 140 BPM，其实是锁在了打字声上。**不能单独引用。**
    - `pulse_ac_peak_*`：起音包络自相关的峰值，分打击乐成分和 <150 Hz 两个频段。
    - `windows_5s`：每 5 秒一个窗口的周期性。
    - `verdict`：判定规则是，某个 5 s 窗口在全局速度（允许 ±6% 和倍频）上自相关峰 ≥ 0.3，就算"有脉冲"；≥ 50% 的窗口有脉冲才判 **sustained beat**；少于一半判 **local pulse only**，这时要去看是哪几个窗口，常见原因是打字声或钟表声；一个都没有判 **no beat**。
  - `grid`：如果有脉冲，就在有脉冲的时段里拟合一个周期网格（节拍或钟摆），并算出该时段内每个切点离网格的偏移，同时给出**随机情况下的期望值**。
  - `onsets`：三类起音时间，分别是打击乐成分、<150 Hz（boom / 鼓）、>2 kHz（click / 打字 / tick）。
  - `rms_db_per_s`、`band_db_per_s`：每秒电平和五个频段的能量。
  - `silences`：低于 max(−60 dBFS, 中位电平 − 35 dB) 且持续 ≥ 0.25 s 的段。只有真静音才会出现，"安静"和"静音"要分清。
  - `harmony`：chroma 均值、每段（按切点分段）最强的 4 个音级、和声变化点。环境 pad 的 chroma 只能当估计。
  - `cut_alignment` 和 `cut_alignment_chance`：每个切点最近的起音和最近的 beat 的偏移（毫秒）、切点前后 ±100 ms 的电平跳变；以及**随机期望**：在同样多起音的条件下，随便放切点也能"对上"几个。**只有明显高于随机期望才算有意卡点**。音效越密，随机期望越高：Raycast 片 38 个切点随机就能有约 9.7 个落在起音 ±50 ms 内。
  - `event_alignment`：`--events` 里每个事件最近的起音和电平跳变。

### `density.py`：信息密度、亮度、颜色

```bash
$PY -I density.py VIDEO OUTDIR [--cuts cuts.txt] [--fps 4]
```

- **输出**：`density.json`：
  - 逐秒：强边缘像素占比（Sobel > 60，衡量文字和线条有多密，**不代表可读性**）和平均亮度（0–255）。
  - 逐镜头：强边缘像素占比的均值和最大值、平均亮度和最大亮度（0–255）、平均 RGB（十六进制色值）。
- 终端会打印逐秒的密度和亮度 sparkline，以及逐镜头表。

### `sheets.py`：contact sheet

```bash
$PY -I sheets.py VIDEO cuts.txt OUTDIR [--labels labels.txt] [--step 1] [--cols 6]
```

- **输出**：
  - `contact_sheet_shots.jpg`：每镜一行，首 / 中 / 尾三帧，超过 25 镜自动分页成 `_p2`…
  - `contact_sheet_1fps.jpg`：逐秒一帧，标镜头号；`--step 0.5` 则生成 `contact_sheet_0.5s.jpg`。
- 任意画幅都能用（2:1、4:3、9:16）。

### `summarize.py`：汇总成 Markdown

```bash
$PY -I summarize.py OUTDIR > OUTDIR/measured_auto.md
```

- 读 `shots.json`、`audio.json`、`density.json`，以及 `cuts.txt`。**`cuts.txt` 是最终依据**：人工删改过的话，统计按 `cuts.txt` 重算，并列出删了哪些、加了哪些。
- 只输出测量值和判定规则，不做叙事解读。

### `run_all.sh`：一键跑全部

```bash
PY=$PY bash run_all.sh VIDEO OUTDIR [AUDIO]
SKIP_CUTS=1 EVENTS=events.txt LABELS=labels.txt PY=$PY bash run_all.sh VIDEO OUTDIR [AUDIO]
```

按顺序执行 cuts → verify_cuts → audio_measure → density → sheets → summarize。`SKIP_CUTS=1` 会跳过前两步，沿用已有的 `cuts.txt`。

## 参考读数（用来校准自己的判断）

| 指标 | Introducing Linear Agent | Raycast Focus |
|---|---|---|
| 画幅 / 帧率 | 3840×1920（2:1）/ 60 | 1920×1440（4:3）/ 23.976 |
| 镜头数 / 平均镜长 / 中位数 | 10 / 5.49 s / 5.32 s | 39 / 1.30 s / 1.00 s |
| 最短 / 最长镜 | 3.05 / 8.20 s | 0.17 / 5.13 s |
| 积分响度 / 真峰值 / LRA | −28.9 LUFS / −5.3 dBTP / 11.3 LU | −14.6 LUFS / +0.5 dBTP（opus）/ 17.9 LU |
| 节拍判定 | local pulse only（5–10 s 打字声），音乐无节拍 | local pulse only（4–29 s 是 60 BPM 钟表 tick），音乐无节拍 |
| 切点落在起音 ±50 ms 内（实测 / 随机期望） | 0/9（≈1.8） | 14/38（≈9.7） |
| 切点落在网格 ±1 帧内（实测 / 随机期望） | 网格只出现在 5–9.5 s，没有切点 | 3/18（≈1.5） |

## 验收清单示例：硬约束 → 看哪个数

- "每镜 ≤ X s / 平均镜长 Y s"：看 `measured_auto.md` 第一段的统计和镜头表。
- "logo 只在最后 N s 出现"：在 `events.txt` 里写 logo 第一帧，再看最后一个切点的时间。
- "切点卡拍"：看 `grid` 的实测值和随机期望；有音乐节拍时还要看 `cut_alignment` 里 beat 的偏移。
- "产品出现时有声音重音"：在 `events.txt` 里写这一帧，看 `event_alignment` 的起音偏移（≤ 50 ms）和电平跳变（≥ 6 dB）。
- "响度"：看 `loudness`。注意要量**我们自己导出的母版文件**，不要量平台转码后的版本。
- "结尾有 X s 静音 / 淡出"：看 `silences` 和 `rms_db_per_s`。

## 已知局限

- 默认恒定帧率。可变帧率的录屏素材，先用 `ffmpeg -i in.mp4 -fps_mode cfr out.mp4` 转成恒定帧率再量（`-vsync` 在 ffmpeg 7 里已弃用）。
- 只检测硬切。叠化、淡入淡出、甩镜都要人眼看 contact sheet。
- `density.py` 量的是"边缘有多密"，不是"能不能读"。极限微距（比如 LCD 子像素）会得到极高的值，Raycast 第 23、24 镜就是这样。
- 和声分析是 chroma 统计，只能给"像哪几个音"的方向，不能下"大调 / 小调"这种结论。
- 音频分析只看信号，**没有听感**：识别不了某个起音是钢琴、铃声还是提示音。要下这种结论，得看 `audio_analysis.png` 的频谱形状（谐波是横线，click 是竖线），或者人去听。
