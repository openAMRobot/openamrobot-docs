#!/bin/bash
# Media job of 14 Dec 2026 (colour scheme of the Product Owner decision of 14 Dec 2026): stills 01 to 08, the no-WebGL
# image and the two tour poster frames (frame 780), from the render mode of exploded.html, with the scripts of the media
# job of 7 Dec 2026 (copied here unchanged). SwiftShader. Serve docs/assets/roadmap first and pass its URL as VB.
# Usage: VB=http://localhost:8765/ S=<scratch dir> bash media_job.sh
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"; S=${S:-/tmp/media1214}
mkdir -p $S/stills $S/posters $S/jpg
log() { echo "$(date -u +%FT%TZ) $*" | tee -a $S/media_job.log; }
for n in 01 02 03 04 05 06 07 08; do
  ls $S/stills/${n}_*.png >/dev/null 2>&1 || { log "still $n"; timeout 600 node $HERE/stills.js $VB $S/stills $n >> $S/media_job.log 2>&1; }
done
[ -f $S/posters/exploded-static.png ] || { log "static and poster frames"; timeout 900 node $HERE/exploded_stills.js $VB $S/posters >> $S/media_job.log 2>&1; }
log "caption and jpeg"; python3 $HERE/stills_caption.py $S/stills $S/jpg >> $S/media_job.log 2>&1
log ALL_DONE
