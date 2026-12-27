#!/usr/bin/env bash
# Assemble grocery-00-three-workflows.mp4 from the rendered frames (no scene is rendered a second time).
# Usage: combine.sh <frames-root> <out.mp4> [target-bytes] [x264-preset]
#   <frames-root>/a, /b, /c: the frames of the three scenes (00000.png ...), /x: the 312 card frames of robot.html?grocery=X
#   (0 to 71 opening card, 72 to 191 roadmap card, 192 to 311 end card). The last 96 frames of each scene are its own
#   roadmap card and are left out.
set -euo pipefail
F=$1; OUT=$2; TARGET=${3:-57000000}; PRESET=${4:-slow}
W=$(mktemp -d); n=0
add() { local i; for i in $(seq "$2" "$3"); do ln -s "$1/$(printf %05d "$i").png" "$W/$(printf %05d "$n").png"; n=$((n + 1)); done; echo "$1 $2 to $3 -> $n"; }
last() { echo $(( $(ls "$1" | grep -c '^[0-9]\{5\}\.png$') - 96 - 1 )); }
add "$F/x" 0 71
add "$F/a" 0 "$(last "$F/a")"
add "$F/b" 0 "$(last "$F/b")"
add "$F/c" 0 "$(last "$F/c")"
add "$F/x" 72 191
add "$F/x" 192 311
KB=$(( TARGET * 8 * 24 / n / 1000 ))
echo "$n frames, $(( n / 24 )) s, two-pass at $KB kbit/s, preset $PRESET"
enc() { ffmpeg -y -loglevel error -framerate 24 -i "$W/%05d.png" -c:v libx264 -preset "$PRESET" -b:v "${KB}k" -pix_fmt yuv420p -passlogfile "$W/p" -an "$@"; }
enc -pass 1 -f null /dev/null
enc -pass 2 -movflags +faststart "$OUT"
echo "link folder left in place: $W"
ls -l "$OUT"
