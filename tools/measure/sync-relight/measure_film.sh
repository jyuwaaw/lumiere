#!/usr/bin/env bash
# One-shot measurement of a finished film (the "成片验收" step).
# Usage: measure_film.sh <film.mp4 (video + audio)> <words.json> <outdir>
#   words.json: the `segments` array of media__transcribe (timestamps=true) for this film
# Env (optional):
#   LIBROSA_PY  python with librosa (default: <this dir>/.venv/bin/python)
#   DEMUCS_PY   python with demucs  (default: <this dir>/.venv_demucs/bin/python)
#   HARD / SOFT scene-score thresholds for scene_cuts.py (default 0.2 / 0.08)
set -euo pipefail
FILM="$(realpath "$1")"; WORDS="$(realpath "$2")"; OUT="$3"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LIBROSA_PY="${LIBROSA_PY:-$HERE/.venv/bin/python}"
DEMUCS_PY="${DEMUCS_PY:-$HERE/.venv_demucs/bin/python}"
HARD="${HARD:-0.2}"; SOFT="${SOFT:-0.08}"
mkdir -p "$OUT"; OUT="$(realpath "$OUT")"
log(){ echo "[measure] $*" >&2; }

log "1/8 audio"
ffmpeg -hide_banner -v error -y -i "$FILM" -vn -ac 2 -ar 44100 "$OUT/audio.wav"

log "2/8 cuts (scene score, hard=$HARD soft=$SOFT)"
python3 -I "$HERE/scene_cuts.py" "$FILM" "$OUT/cuts.json" --hard "$HARD" --soft "$SOFT" > "$OUT/cuts.txt"

log "3/8 stem separation (demucs htdemucs --shifts 0 = deterministic, 2 and 4 stems)"
"$DEMUCS_PY" -I -m demucs --two-stems vocals -n htdemucs --shifts 0 -o "$OUT/sep2" "$OUT/audio.wav" >/dev/null 2>&1
"$DEMUCS_PY" -I -m demucs -n htdemucs --shifts 0 -o "$OUT/sep4" "$OUT/audio.wav" >/dev/null 2>&1
MUSIC="$OUT/sep2/htdemucs/audio/no_vocals.wav"; VOX="$OUT/sep2/htdemucs/audio/vocals.wav"

log "4/8 loudness (EBU R128)"
{
  for f in "$OUT/audio.wav" "$MUSIC" "$VOX"; do
    echo "== $(basename "$f")"
    ffmpeg -hide_banner -nostats -i "$f" -af ebur128=peak=true -f null - 2>&1 \
      | grep -E "^\s+(I|LRA|Peak):" | sed 's/^ */  /'
  done
} > "$OUT/loudness.txt"

log "5/8 audio analysis (mix, music stem, drums/bass/other)"
"$LIBROSA_PY" -I "$HERE/audio_analysis.py" "$OUT/audio.wav" "$OUT/analysis_mix.json" > /dev/null 2>&1
"$LIBROSA_PY" -I "$HERE/audio_analysis.py" "$MUSIC" "$OUT/analysis_music.json" > /dev/null 2>&1
for s in drums bass other; do
  "$LIBROSA_PY" -I "$HERE/audio_analysis.py" "$OUT/sep4/htdemucs/audio/$s.wav" "$OUT/analysis_$s.json" > /dev/null 2>&1
done

log "6/8 BPM scan on the music stem"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$FILM")
"$LIBROSA_PY" -I "$HERE/bpm_comb.py" "$MUSIC" 0 "$DUR" 2>/dev/null > "$OUT/bpm_scan.txt"

log "7/8 cut sync (cuts vs music onsets vs VO words)"
"$LIBROSA_PY" -I "$HERE/cut_sync.py" "$MUSIC" "$WORDS" --cuts "$OUT/cuts.json" --json "$OUT/cut_sync.json" 2>/dev/null > "$OUT/cut_sync.txt"

log "8/8 luma curve, in-shot relights, contact sheet"
ffmpeg -hide_banner -v error -i "$FILM" -an -vf "scale=64:36,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" -f null - \
  | python3 -I -c "
import re, sys
t = None
print('t,yavg')
for l in sys.stdin:
    m = re.search(r'pts_time:([\d.]+)', l)
    if m: t = float(m.group(1))
    m = re.search(r'YAVG=([\d.]+)', l)
    if m and t is not None: print(f'{t:.3f},{float(m.group(1)):.1f}')
" > "$OUT/luma.csv"
python3 -I "$HERE/relights.py" "$OUT/luma.csv" "$OUT/cuts.json" > "$OUT/relights.txt"
bash "$HERE/contact_sheet.sh" "$FILM" "$OUT/cuts.json" "$OUT/contact_sheet_shots.png" "$OUT/cs_tmp" >/dev/null
rm -rf "$OUT/cs_tmp"

log "summary"
python3 -I - "$OUT" "$WORDS" <<'EOF' | tee "$OUT/summary.txt"
import json, os, sys
out, words_path = sys.argv[1], sys.argv[2]
c = json.load(open(os.path.join(out, "cuts.json")))
w = json.load(open(words_path))
cs = json.load(open(os.path.join(out, "cut_sync.json")))
st = c["stats"]
print(f"duration {c['duration']:.2f}s @ {c['fps']:.3f} fps")
print(f"shots {st['shots']}  ASL {st['asl']}s  median {st['median']}s  min {st['min']}s  max {st['max']}s")
if w:
    span = w[-1]["end"] - w[0]["start"]
    print(f"VO {len(w)} words, {w[0]['start']:.2f}-{w[-1]['end']:.2f}s, {len(w) / span * 60:.0f} wpm (written words)")
    print(f"first VO word at {w[0]['start']:.2f}s = {100 * w[0]['start'] / c['duration']:.1f}% of runtime")
s = cs["summary"]
print(f"cuts on a strong music onset: {s['on_strong_onset']}/{s['cuts']} (chance {s['expected_by_chance']})")
print("loudness:")
print(open(os.path.join(out, "loudness.txt")).read().rstrip())
print("in-shot luma changes (relight candidates, check on the contact sheet):")
print(open(os.path.join(out, "relights.txt")).read().rstrip())
print("bpm scan (top 3):")
print("".join(open(os.path.join(out, "bpm_scan.txt")).readlines()[1:4]).rstrip())
EOF
log "done -> $OUT"
