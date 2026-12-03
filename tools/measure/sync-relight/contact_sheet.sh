#!/usr/bin/env bash
# Build a per-shot contact sheet: first / middle / last frame of every shot, 2 shots per row.
# Usage: contact_sheet.sh <video> <cuts.json> <out.png> <tmpdir>
#   cuts.json: output of scene_cuts.py (uses its "shots" list; falls back to "cuts" + duration)
# Needs ffmpeg, python3 and the DejaVu fonts (Debian: fonts-dejavu-core).
set -euo pipefail
V="$1"; CUTS="$2"; OUT="$3"; TMP="$4"
F=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
mkdir -p "$TMP"; rm -f "$TMP"/t_*.png

# "n first mid last" per shot, computed from the JSON
SHOTS=$(python3 -I - "$CUTS" "$V" <<'EOF'
import json, subprocess, sys
d = json.load(open(sys.argv[1]))
shots = d.get("shots")
if not shots:
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", sys.argv[2]], capture_output=True, text=True).stdout)
    b = [0.0] + [float(t) for t in d["cuts"]] + [dur]
    shots = [{"n": i + 1, "start": b[i], "end": b[i + 1]} for i in range(len(b) - 1)]
for s in shots:
    a, e = float(s["start"]), float(s["end"])
    print(s["n"], f"{a + 0.02:.2f}", f"{(a + e) / 2:.2f}", f"{max(a + 0.02, e - 0.06):.2f}")
EOF
)

i=0; n_shots=0
while read -r n first mid last; do
  n_shots=$((n_shots+1))
  for pair in "first:$first" "mid:$mid" "last:$last"; do
    lab=${pair%%:*}; t=${pair##*:}; i=$((i+1))
    ffmpeg -hide_banner -v error -ss "$t" -i "$V" -frames:v 1 \
      -vf "scale=400:-2,drawtext=fontfile=$F:text='#$n $lab  $t s':x=6:y=6:fontsize=17:fontcolor=white:box=1:boxcolor=black@0.75:boxborderw=4" \
      "$TMP/t_$(printf %03d $i).png"
  done
done <<< "$SHOTS"

rows=$(( (n_shots + 1) / 2 ))
ffmpeg -hide_banner -v error -y -framerate 1 -i "$TMP/t_%03d.png" \
  -vf "tile=6x${rows}:padding=6:margin=6:color=0x202020" -frames:v 1 "$OUT"
echo "wrote $OUT ($n_shots shots, $i tiles)"
