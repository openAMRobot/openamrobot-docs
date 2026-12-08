#!/bin/bash
# next.sh <format> [max frames]: renders the next missing tour segment of one format (1080p or 1080x1350) and stops.
# It walks the chain of existing segments from frame 0 (each checked: packet count equals its frame range; a broken
# file is removed), then calls seg.sh for the frames that follow. Run it again and again until it prints "complete".
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
FMT=$1; N=${2:-300}; TOTAL=${TOTAL:-2626}
A=0
while :; do
  F=$(ls $HERE/$FMT/seg_$(printf '%05d' $A)_*.mp4 2>/dev/null | head -1)
  [ -z "$F" ] && break
  B=$(basename $F .mp4 | cut -d_ -f3); B=$((10#$B))
  C=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 $F 2>/dev/null)
  if [ "$C" != "$((B - A + 1))" ]; then echo "broken segment removed: $(basename $F)"; rm -f $F >/dev/null 2>&1; break; fi
  A=$((B + 1))
done
if [ $A -ge $TOTAL ]; then echo "complete: $FMT frames 0 to $((TOTAL - 1))"; exit 0; fi
B=$((A + N - 1)); [ $B -ge $TOTAL ] && B=$((TOTAL - 1))
echo "next: $FMT $A-$B"
bash $HERE/seg.sh $FMT $A-$B
