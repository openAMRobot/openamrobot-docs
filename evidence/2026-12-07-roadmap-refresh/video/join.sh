#!/bin/bash
# join.sh <format> <out.mp4> [partial]: joins the tour segments of one format (1080p or 1080x1350) with the ffmpeg
# concat demuxer (stream copy, -movflags +faststart) and verifies the result. Without "partial" it refuses to join
# unless the segments cover frames 0 to TOTAL-1 without a gap. Checks printed (and appended to job.log): frame count,
# duration, resolution, codec, pixel format, frame rate, that the presentation times step by exactly one frame, and
# one full decode with the error count. Then a contact sheet with one frame per tour stop (0.5 s after each keyframe
# of model/exploded.json) is written next to this script as contact_<format>.jpg (parts _1, _2 when it is split).
# Environment: ROOT = served folder (docs/assets/roadmap), for model/exploded.json.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
FMT=$1; OUT=$2; PARTIAL=${3:-}; TOTAL=${TOTAL:-2626}
T=/tmp/vjoin; rm -rf $T >/dev/null 2>&1; mkdir -p $T "$(dirname "$OUT")"
A=0; : > $T/list.txt; N=0
while :; do
  F=$(ls $HERE/$FMT/seg_$(printf '%05d' $A)_*.mp4 2>/dev/null | head -1)
  [ -z "$F" ] && break
  B=$(basename $F .mp4 | cut -d_ -f3); B=$((10#$B))
  C=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 $F 2>/dev/null)
  [ "$C" = "$((B - A + 1))" ] || { echo "broken segment: $(basename $F) has $C packets"; exit 1; }
  # the exact length of the segment (frames / 30 s): the length in the MP4 header is rounded to 1 ms, which would shift every join
  echo "file '$F'" >> $T/list.txt; awk -v n=$C 'BEGIN{printf "duration %.6f\n", n / 30}' >> $T/list.txt; N=$((N + 1)); A=$((B + 1))
done
echo "segments: $N, frames 0 to $((A - 1)) of $TOTAL"
if [ $A -lt $TOTAL ] && [ "$PARTIAL" != "partial" ]; then echo "not complete: next missing frame $A"; exit 1; fi
ffmpeg -y -loglevel error -f concat -safe 0 -i $T/list.txt -c copy -movflags +faststart -an $T/joined.mp4 || { echo "concat failed"; exit 1; }
cp $T/joined.mp4 "$OUT"
P=$(ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=codec_name,profile,pix_fmt,width,height,r_frame_rate,avg_frame_rate,nb_frames,nb_read_frames,duration -of default=nw=1 "$OUT" | tr '\n' ' ')
# presentation times: sorted, every step must be one frame (1/30 s)
STEP=$(ffprobe -v error -select_streams v:0 -show_entries packet=pts_time -of csv=p=0 "$OUT" | sort -n | awk 'NR>1{d=$1-p; if (d<0.0332||d>0.0335) bad++} {p=$1} END{print (bad+0) " irregular steps, first " 0 ", last " p}')
KEY=$(ffprobe -v error -select_streams v:0 -show_entries packet=flags -of csv=p=0 "$OUT" | grep -c K)
ERR=$(ffmpeg -v error -i "$OUT" -f null - 2>&1 | wc -l)
SHA=$(sha256sum "$OUT" | cut -d' ' -f1); SIZE=$(stat -c %s "$OUT")
MOOV=$(python3 -c "
import sys,struct
d=open(sys.argv[1],'rb').read(4096); o=0; names=[]
while o+8<=len(d):
    n,t=struct.unpack('>I4s',d[o:o+8]); names.append(t.decode('latin1'))
    if n<8: break
    o+=n
print('first boxes: '+' '.join(names[:3]))" "$OUT")
LINE="$(date -u +%FT%TZ) join $FMT $(basename "$OUT") segments=$N frames_expected=$A $P | $STEP | key_frames=$KEY | decode_error_lines=$ERR | bytes=$SIZE sha256=$SHA | $MOOV"
echo "$LINE" | tee -a $HERE/job.log
# contact sheet: one frame per tour stop that the file already holds
python3 - "$OUT" "$ROOT/model/exploded.json" "$HERE" "$FMT" "$A" <<'EOF'
import json, subprocess, sys, os, glob
out, xj, here, fmt, have = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
T = '/tmp/vjoin/cs'; os.makedirs(T, exist_ok=True)
keys = json.load(open(xj))['tour']; fps = keys.get('fps', 30)
stops = [(k['t'], min(2625, round((k['t'] + 0.5) * fps))) for k in keys['keys']]
stops = [(t, n) for t, n in stops if n < have]
if not stops: sys.exit(0)
sel = '+'.join('eq(n\\,%d)' % n for _, n in stops)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out, '-vf', "select='%s'" % sel, '-vsync', '0', T + '/f_%03d.png'], check=True)
files = sorted(glob.glob(T + '/f_*.png'))
assert len(files) == len(stops), (len(files), len(stops))
items = ['t %s s, frame %d=%s' % (t, n, f) for (t, n), f in zip(stops, files)]
cols, cw, per = (4, 480, 20) if fmt == '1080p' else (6, 320, 18)
parts = [items[i:i + per] for i in range(0, len(items), per)]
for i, part in enumerate(parts):
    name = 'contact_%s%s.jpg' % (fmt, '' if len(parts) == 1 else '_%d' % (i + 1))
    title = 'Tour video %s, 7 Dec 2026 render: one frame 0.5 s after each tour stop, taken from the joined file (simulation visualization)' % fmt
    subprocess.run(['python3', here + '/sheet.py', os.path.join(here, name), title, str(cols), str(cw)] + part, check=True)
EOF
rm -rf $T >/dev/null 2>&1
