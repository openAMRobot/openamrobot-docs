#!/bin/bash
# seg.sh <format> <A-B> [<A-B> ...]: renders the listed tour segments of one format (1080p or 1080x1350), all at the
# same time (one headless Chromium each), and appends one JSON line per segment to job.log next to this script.
# A segment that already exists with the right frame count is skipped, so the job can be resumed at any point.
# Environment: ROOT = served folder (docs/assets/roadmap of the repository tree), NODE_PATH, PLAYWRIGHT_BROWSERS_PATH and
# LD_LIBRARY_PATH as the render environment needs them; BUDGET = seconds after which a segment stops cleanly (default 500).
# PIN=1 pins the k-th job (with its browser and encoder) to processor k: the software renderer then does not spread its
# worker threads over all processors, which lets two jobs run side by side on two processors.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
FMT=$1; shift
case $FMT in 1080p) VW=1920; VH=1080;; 1080x1350) VW=1080; VH=1350;; *) echo "format?"; exit 2;; esac
OUT=$HERE/$FMT; mkdir -p $OUT
export TMPDIR=${TMPDIR:-/tmp/cr}; mkdir -p $TMPDIR /tmp/vseg; cd /tmp
P=$((20000 + RANDOM % 20000))
(cd $ROOT && exec python3 -m http.server $P >/dev/null 2>&1) & SRV=$!
for i in $(seq 1 40); do curl -sf -o /dev/null http://localhost:$P/model/look.js && break; sleep 0.25; done
PIDS=""; K=${PINSTART:-0}
for r in "$@"; do
  A=${r%-*}; B=${r#*-}; F=$(printf '%s/seg_%05d_%05d.mp4' $OUT $A $B)
  if [ -f $F ]; then
    N=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 $F 2>/dev/null)
    if [ "$N" = "$((B - A + 1))" ]; then echo "skip $r (exists, $N frames)"; continue; fi
  fi
  PRE=""; [ -n "${PIN:-}" ] && PRE="taskset -c $((K % $(nproc)))"; K=$((K + 1))
  ( timeout ${TMO:-570} $PRE node $HERE/render_tour_segment.js $VW $VH $A $B $OUT http://localhost:$P/ --budget ${BUDGET:-500} --tmp /tmp/vseg ${EXTRA:-} \
      > /tmp/vseg/log_$A.txt 2> /tmp/vseg/err_$A.txt; echo "rc=$? $r"; ) &
  PIDS="$PIDS $!"
done
for p in $PIDS; do wait $p; done
for r in "$@"; do A=${r%-*}
  [ -f /tmp/vseg/log_$A.txt ] && { L=$(tail -1 /tmp/vseg/log_$A.txt); [ -n "$L" ] && echo "$(date -u +%FT%TZ) $FMT $L" | tee -a $HERE/job.log; }
  [ -s /tmp/vseg/err_$A.txt ] && head -c 600 /tmp/vseg/err_$A.txt
done
kill $SRV 2>/dev/null
rm -rf /tmp/cr /tmp/vseg >/dev/null 2>&1
exit 0
