#!/usr/bin/env bash
# One-shot measurement of a finished film (acceptance check).
# Usage: run_all.sh VIDEO OUTDIR [AUDIO]
#   pass 1: run as is -> look at OUTDIR/verify_cuts*.jpg, delete false cuts from OUTDIR/cuts.txt
#   pass 2: SKIP_CUTS=1 run_all.sh VIDEO OUTDIR [AUDIO]   (reuses the edited cuts.txt)
#   optional env: EVENTS=events.txt ("seconds label" per line), LABELS=labels.txt (one per shot)
#   VIDEO  the master file (mp4/mov/webm); AUDIO optional separate track, else taken from VIDEO
#   env PY = python interpreter with numpy scipy librosa pillow matplotlib (default: python3)
set -euo pipefail
VIDEO="$1"; OUT="$2"; AUDIO="${3:-}"
HERE="$(cd "$(dirname "$0")" && pwd)"; PY="${PY:-python3}"
mkdir -p "$OUT"
if [ -z "$AUDIO" ]; then AUDIO="$OUT/audio.wav"; ffmpeg -v error -y -i "$VIDEO" -vn -ac 2 -ar 48000 "$AUDIO"; fi
if [ -z "${SKIP_CUTS:-}" ]; then
  echo "== cuts";  "$PY" -I "$HERE/cuts.py" "$VIDEO" "$OUT"
  echo "== verify sheet"; "$PY" -I "$HERE/verify_cuts.py" "$VIDEO" "$OUT/shots.json" "$OUT/verify_cuts.jpg"
fi
echo "== audio";   "$PY" -I "$HERE/audio_measure.py" "$AUDIO" "$OUT" --cuts "$OUT/cuts.txt" ${EVENTS:+--events "$EVENTS"}
echo "== density"; "$PY" -I "$HERE/density.py" "$VIDEO" "$OUT" --cuts "$OUT/cuts.txt"
echo "== sheets";  "$PY" -I "$HERE/sheets.py" "$VIDEO" "$OUT/cuts.txt" "$OUT" ${LABELS:+--labels "$LABELS"}
echo "== summary"; "$PY" -I "$HERE/summarize.py" "$OUT" | tee "$OUT/measured_auto.md"
