# Colour scheme of 14 Dec 2026: renders (evidence)

Base: `30b7077` (main). Every picture here is a simulation visualization rendered offline from the roadmap pages, not a photograph.

Decision: Product Owner decision of 14 Dec 2026 (colour scheme; register entry COLOUR-SCHEME in openAMRobot/.github). It is the target
look of the robot. It is not yet in the hardware package: the drawings and the BOM of rev23 still carry the old finishes, the next
hardware run brings them in line.

| Item | State |
|---|---|
| `model/finish.json` | Four part-class rules (outside sheet, inside sheet, inside printed, outside printed), sRGB values only |
| `media/stills/01` to `08` | Rendered again with `render/media_job.sh` (scripts of `evidence/2026-12-07-roadmap-refresh/render/`, copied unchanged; SwiftShader, 4 vCPU); log `render/media_job.log`, 0 page errors; `contact_stills.jpg` |
| `model/exploded-static.png`, `media/openamrobot-2-tour-1080p-poster.png`, `media/openamrobot-2-tour-1080x1350-poster.png` | Rendered again (frame 780 of the tour for the posters); `contact_posters_static.jpg` |
| Tour videos, store video and its poster, store pictures, stills 09 and 10 | Not rendered again (hours of SwiftShader rendering per video). The tour videos still show the colours of 8 Dec 2026 |
| Orange logo on the chest | Not drawn: no chest cover part in the model (UPR-F01 is a rev23 part) and no logo mark file in the repository |

Run: serve `docs/assets/roadmap` (`python3 -m http.server 8765`), then
`VB=http://localhost:8765/ S=<scratch> bash evidence/2026-12-14-colour-scheme/render/media_job.sh`, then copy the JPEG stills and
reduce the PNGs with `render/pictures.py poster <png> <out> 128|192`.
