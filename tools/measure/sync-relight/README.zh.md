# 成片测量脚本（Revolut 拆解用的那一套）

[English](README.md) | **中文**

这套脚本最早用来拆 Revolut Business 的 30 s 广告（风格见 `styles/cinematic-night-to-dawn/`）。现在拿来做工作流里的"成片验收"：用同一套测量去量我们自己做出来的片子，再和参照片的数值对比。

脚本只做测量，不改片子。所有数值都能复现：Demucs 固定用 `--shifts 0`，同一个输入，每次输出的字节都一样。

## 文件

| 文件 | 作用 |
|---|---|
| `measure_film.sh` | 一键跑全套测量（验收时用这个） |
| `scene_cuts.py` | 从 ffmpeg scene score 找硬切和软接缝，输出 `cuts.json` |
| `cut_sync.py` | 检查切点和配乐起音、旁白词的对齐关系 |
| `audio_analysis.py` | 测节拍、起音、分频段能量、频谱质心（音色的明暗）、调性 |
| `bpm_comb.py` | 用梳状滤波扫 BPM，判断有没有稳定的节拍网格 |
| `contact_sheet.sh` | 逐镜头 contact sheet（每个镜头取首、中、尾三帧） |
| `relights.py` | 从 `luma.csv` 找镜头内部的换光（延时、日夜变化），硬切前后的亮度跳变不算 |
| `revolut_reference.json` | Revolut 的人工核对切点、带标签的事件，以及各项参照数值 |

## 依赖（2026-12-02 实测版本）

| 依赖 | 版本 | 用在哪 |
|---|---|---|
| ffmpeg / ffprobe | 7.1.5（Debian 13 apt 源） | 抽音频、scene score、ebur128 响度、signalstats 亮度、拼图 |
| Python | 3.13.5 | 全部 `.py` |
| librosa | 1.0.1（numpy 2.5.5、scipy 1.18.1、numba 0.68.1、soundfile 0.14.0、soxr 1.2.0） | `audio_analysis.py`、`bpm_comb.py`、`cut_sync.py` |
| demucs | 4.1.0（torch 2.15.0+cpu、torchaudio 2.11.1+cpu），模型 `htdemucs` | 把旁白和配乐分开，再分出 drums / bass / other |
| DejaVu 字体 | `fonts-dejavu-core` | contact sheet 上的标签 |
| yt-dlp（可选） | 2026.11.23 | 只在拆别人的片子时用来下载 |

`scene_cuts.py`、`relights.py` 和 `contact_sheet.sh` 只要 ffmpeg 加系统自带的 `python3`，不需要装别的。

安装（脚本放在哪个目录都行，两个 venv 建在脚本同一目录下，`measure_film.sh` 会自动找到）：

```bash
sudo apt-get install -y ffmpeg fonts-dejavu-core
cd <脚本目录>
uv venv .venv        && uv pip install --python .venv/bin/python "librosa==1.0.1" soundfile numpy
uv venv .venv_demucs && uv pip install --python .venv_demucs/bin/python --index-url https://download.pytorch.org/whl/cpu torch torchaudio \
                     && uv pip install --python .venv_demucs/bin/python "demucs==4.1.0" soundfile
chmod +x measure_film.sh contact_sheet.sh
```

第一次跑 Demucs 会从 Hugging Face Hub 下载 `htdemucs` 权重（84 MB，缓存在 `~/.cache/huggingface`；没设 `HF_TOKEN` 时会打一行警告，不影响使用）。之后在 CPU 上分离一支 30 s 的片子只要 7 s 左右。

## 验收：一条命令

```bash
./measure_film.sh <成片.mp4> <words.json> <输出目录>
```

**输入**
- `成片.mp4`：带音轨的成片。
- `words.json`：旁白的词级时间码，格式是 `[{"start": 5.12, "end": 5.36, "text": "That's"}, ...]`。来源见下面"words.json 怎么拿"。

**可选环境变量**
- `LIBROSA_PY`、`DEMUCS_PY`：指定两个 Python 解释器的路径，默认用脚本目录下的 `.venv` 和 `.venv_demucs`。
- `HARD`、`SOFT`：scene score 阈值，默认 0.2 / 0.08。

**输出目录里有什么**

| 文件 | 内容 |
|---|---|
| `summary.txt` | 一页总结：镜头数、平均镜头长、最短/最长、旁白词数和 wpm、第一个词出现的时间点、切点踩起音的比例、响度、镜头内换光候选、BPM 扫描前 3 名 |
| `cuts.json` / `cuts.txt` | 硬切、软接缝、逐镜头的起止和时长、统计值 |
| `cut_sync.json` / `cut_sync.txt` | 每个切点附近的配乐起音（偏移和百分位）、低频冲击、正在说的词；和随机基线的比较 |
| `loudness.txt` | 整片、配乐轨、人声轨各自的 Integrated LUFS、LRA、True Peak |
| `analysis_{mix,music,drums,bass,other}.json` | `audio_analysis.py` 对整片和各个音轨的结果 |
| `bpm_scan.txt` | 配乐轨的 BPM 候选 |
| `luma.csv` | 逐帧平均亮度（YAVG） |
| `relights.txt` | `relights.py` 找到的镜头内亮度变化 |
| `contact_sheet_shots.png` | 逐镜头 contact sheet |
| `audio.wav`、`sep2/`、`sep4/` | 抽出的音频，以及 Demucs 的 2 轨和 4 轨分离结果 |

在 Revolut 原片上跑一遍约 45 s（CPU），产出的数值见 `revolut_reference.json` 里的 `benchmarks`。

## 单个脚本的用法

### `scene_cuts.py`
```bash
python3 -I scene_cuts.py film.mp4 cuts.json [--hard 0.2] [--soft 0.08] [--merge 0.2]
```
- 输出 `cuts.json`，内容见上表。
- `--merge` 会把间隔小于这个值的峰合并成一个。
- **阈值只是起点，一定要拿帧图人工核对一遍**：
  - 甩镜头或闪白可能被误判成硬切。
  - 慢叠化、镜头内换光的分数会低于软阈值，这类变化要用 `relights.py` 看。
  - 在 Revolut 上：硬切 15/15 全对；软接缝抓到了环绕镜头里的 4 处接缝（8.08 / 8.56 / 9.20 / 9.92 s），另有 0.64 s 一处是前景有人走过造成的误报；25.7–26.3 s 的天亮换光是缓变，scene score 抓不到。

### `cut_sync.py`
```bash
.venv/bin/python -I cut_sync.py sep2/htdemucs/audio/no_vocals.wav words.json --cuts cuts.json [--json out.json] [--tol 0.12]
```
- 第一个参数必须是**去掉人声的配乐轨**；用整片混音的话，旁白的辅音会被当成起音。
- `--cuts` 可以给 `scene_cuts.py` 的输出，也可以给手写的 JSON（`{"cuts": [...], "soft": [{"t": .., "label": ".."}]}`），例如 `revolut_reference.json`。
- 怎么判断：`on_strong_onset` 明显高于 `expected_by_chance`，说明是跟着拍子剪的；两者差不多，说明不是跟拍子剪的。这时去看每个切点的 `vo` 一栏，判断切点是不是卡在旁白的词上。

### `audio_analysis.py`
```bash
.venv/bin/python -I audio_analysis.py <wav> <out.json>
```
- 先做 HPSS（谐波/打击分离），再算以下几项：beat tracker 的 tempo 和拍点、tempogram 候选、每 2 s 的动态 tempo、强起音（≥90 百分位）、低频（30–150 Hz）冲击、高频（>6 kHz）冲击、每 0.5 s 的 RMS（混音、谐波、打击、低频）、每 0.5 s 的谐波频谱质心、调性候选（Krumhansl 模板）。
- beat tracker 和 tempogram 在没有稳定律动的配乐上会给出互相矛盾的数，**BPM 以 `bpm_comb.py` 为准**。

### `bpm_comb.py`
```bash
.venv/bin/python -I bpm_comb.py <music_stem.wav> <t0> <t1>
```
- 在 70–180 BPM 区间、每 0.5 BPM 一档，给每个速度找最佳相位，按"起音包络的 z 分数均值"打分，打印前 12 名。
- 有稳定律动时，会有一个候选（以及它的 ×2 / ×0.5）明显领先，分数远高于约 1.5。前几名分数都在 1 左右、BPM 分散，说明没有节拍网格（Revolut 就是这种情况）。

### `relights.py`
```bash
python3 -I relights.py out/luma.csv out/cuts.json [--window 0.6] [--delta 15] [--guard 0.12]
```
- 在每个镜头内部（每个硬切前后各留 `--guard` 秒不算），找 `--window` 秒内平均亮度变化超过 `--delta`（0–255 刻度）的地方，重叠的合并成一段输出。
- 在 Revolut 上找到 3 处：
  - 7.68–10.36 s：环绕延时，白天变深夜；
  - 25.48–26.28 s：亮度 46→73，天亮；
  - 0.44–1.00 s：镜头往亮处推造成的，不是换光，属于误报。
- 运镜也会让亮度变，**每一处都要拿 contact sheet 核对一遍**。

### `contact_sheet.sh`
```bash
bash contact_sheet.sh film.mp4 cuts.json out.png /tmp/cs_tmp
```
每个镜头取首、中、尾三帧，每行放 2 个镜头，帧上标出镜头号和时间。

## 不在脚本里、但验收常用的命令

```bash
# 某个时间窗的响度，例如配乐在功能段比冷开场低了多少 LU
ffmpeg -hide_banner -nostats -ss 15 -t 6 -i out/sep2/htdemucs/audio/no_vocals.wav -af ebur128 -f null - 2>&1 | grep -A1 "Integrated loudness"

# 某一帧某个区域的平均色，例如品牌色卡片
ffmpeg -v error -ss 20.6 -i film.mp4 -frames:v 1 -vf "crop=300:200:520:160,scale=1:1:flags=area" -f rawvideo -pix_fmt rgb24 - | od -An -tu1
```

## words.json 怎么拿

- **推荐**：用 `media__transcribe`，`timestamps: true`。把返回里 `structuredContent.segments` 这个数组原样存成 `words.json`。
  - 本地文件要先上传：`drive__create_upload` 拿到上传地址，带上返回的全部 headers 用 curl PUT 上去，再把 `drv_…` 句柄传给 `media__transcribe`。
  - 注意：数字会被拆开，比如 "3.51" 会变成 "3" 和 "51" 两个 segment，所以词数会比实际写的词多一两个。
- **备选**：YouTube 自动字幕的 VTT 里有词级时间标签；在 Revolut 上和 transcribe 的时间差在 ±0.1 s 以内。

## 读结果时对照的参照值（Revolut 30 s）

完整数值见 `revolut_reference.json` 的 `benchmarks`，下面是验收最常用的几项：

| 指标 | Revolut | 对应styles/cinematic-night-to-dawn/STYLE.md 里的参照测量的哪条硬约束 |
|---|---|---|
| 镜头数 / 平均镜头长 / 最短 / 最长 | 16 / 1.875 s / 0.52 s / 3.76 s | 16±2 个镜头，平均 1.6–2.0 s，最短不短于 0.5 s |
| 第一个旁白词 | 5.12 s（17 %） | 前 5 s 没有旁白 |
| 旁白语速 | `summary.txt` 显示 129 wpm（transcribe 把 "3.51" 拆成两个词）；报告里按写的词算是 126 wpm，按读出来的词算是 136 wpm | 125–135 wpm |
| 切点踩强起音 | 7/15，随机基线 7.1 | 不跟拍子剪，跟词剪 |
| 整片响度 / LRA / 真峰值 | −15.1 LUFS / 1.8 LU / −0.6 dBTP | — |
| 配乐：冷开场 0–5 s vs 功能段 15–21 s | −17.2 vs −26.5 LUFS（压低 9.3 LU） | 功能段配乐比冷开场低约 9 LU |
| 镜头内换光（`relights.txt`） | 7.68–10.36 s 环绕延时（最后入夜 91→53）；25.48–26.28 s 亮度 46→73 | 换光落在关键词上（对照 `words.json`） |

产品 UI 首次出现的时间点、功能段占比这类叙事指标量不出来，要人看 contact sheet 判断。

## 已知的坑

- **Demucs 默认不确定**：默认 `shifts=1` 会随机平移，同一个输入每次的输出都不同；`--shifts 0` 输出字节级一致。`measure_film.sh` 已经固定用 `--shifts 0`。拆 Revolut 报告时用的是默认设置，所以报告里写的是 "6/15 vs 7.4"，用本工具跑出来是 "7/15 vs 7.1"，结论相同。
- **`media__understand` 给的 BPM 不能直接用**：它说 Revolut 的配乐是 "≈100 BPM 4/4"，测量结果是没有稳定的节拍。BPM 以 `bpm_comb.py` 为准。
- **处理下载来的片子**：放进单独的空目录；Python 一律用 `-I` 跑；脚本放在另一个目录里，不要从片子所在的目录执行脚本。
- **25 fps 的片子精度是 0.04 s**：其他帧率的片子，scene score 的时间点会自动跟着变，`contact_sheet.sh` 里每帧往后偏 0.02 s 的取帧偏移不用改。
