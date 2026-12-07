#!/bin/bash
# Media job of 7 Dec 2026 (resumable): stills 01 to 08 and the no-WebGL image from the render mode of exploded.html.
# Method of evidence/2026-11-09-media (SwiftShader, 2560 x 1440 stills with the caption line, palette-reduced PNG).
# Not rendered here: the two tour videos and their posters (2,626 frames each, about 1.5 hours per video on 2 vCPU on 9 Nov),
# the dark-store video and the store stills 09 and 10. The tour poster frame (frame 780) is rendered into this evidence
# folder only, as a check of the current model at that frame; media/ keeps the 9 Nov posters that match the 9 Nov videos.
# Usage: S=<scratch dir> bash media_job.sh   (run through with_servers.sh, which exports VB, the base URL of the served pages)
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"; R="$(cd "$HERE/../../.." && pwd)"; S=${S:-/tmp/media1207}
mkdir -p $S/stills $S/posters $S/jpg
log() { echo "$(date -u +%FT%TZ) $*" | tee -a $S/media_job.log; }
for n in 01 02 03 04 05 06 07 08; do
  ls $S/stills/${n}_*.png >/dev/null 2>&1 || { log "still $n"; timeout 400 node $HERE/stills.js $VB $S/stills $n >> $S/media_job.log 2>&1; }
done
[ -f $S/posters/exploded-static.png ] || { log "static and poster frame"; timeout 500 node $HERE/exploded_stills.js $VB $S/posters >> $S/media_job.log 2>&1; }
log "caption and jpeg"; python3 $HERE/stills_caption.py $S/stills $S/jpg >> $S/media_job.log 2>&1
log ALL_DONE
