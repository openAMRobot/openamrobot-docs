#!/bin/bash
# Publish step of the 7 Dec 2026 media job: copies the rendered stills into media/stills, writes the palette-reduced
# no-WebGL image into model/, and keeps the current-tour poster frames, the log and the contact sheets in this evidence folder.
# The two tour posters in media/ are NOT replaced: they are the posters of the 9 Nov 2026 tour videos, which stay.
# Usage: S=<scratch dir of media_job.sh> bash publish.sh
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"; E="$(cd "$HERE/.." && pwd)"; R="$(cd "$E/../.." && pwd)"
mkdir -p $E/out
cp $S/jpg/0[1-8]_*.jpg $R/docs/assets/roadmap/media/stills/
python3 $HERE/pictures.py poster $S/posters/exploded-static.png $R/docs/assets/roadmap/model/exploded-static.png 128
python3 $HERE/pictures.py poster $S/posters/openamrobot-2-tour-1080p-poster.png $E/out/tour_frame780_1080p_current_model.png 192
python3 $HERE/pictures.py poster $S/posters/openamrobot-2-tour-1080x1350-poster.png $E/out/tour_frame780_1080x1350_current_model.png 192
python3 $HERE/pictures.py sheet $E/contact_stills.jpg "Stills 01 to 08, 7 Dec 2026 (roadmap model, simulation visualization)" 4 480 $S/jpg/0[1-8]_*.jpg
python3 $HERE/pictures.py sheet $E/contact_posters_static.jpg "Tour frame 780 of the current model (not published as posters) and the no-WebGL image, 7 Dec 2026" 3 640 $E/out/tour_frame780_1080p_current_model.png $E/out/tour_frame780_1080x1350_current_model.png $R/docs/assets/roadmap/model/exploded-static.png
cp $S/media_job.log $E/render/media_job.log
