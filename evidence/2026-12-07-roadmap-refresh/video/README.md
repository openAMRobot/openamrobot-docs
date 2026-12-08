# Tour videos from the model of 7 Dec 2026: segment render

The two tour videos and their posters in `docs/assets/roadmap/media/` were rendered again on 7 and 8 Dec 2026 from the
current roadmap model and tour (Option A, chassis and upper body from the full-robot CAD of 6 Dec 2026, 60 x 60 mm arm
post, cables entering from the rear). This folder is the record of that render. Everything here is a simulation
visualization rendered offline from the roadmap pages; none of it is footage of a real robot.

Later change, not in the videos: on 8 Dec 2026 the junction box on the adapter plate was lengthened by 60 mm to the arm post
(owner decision of 8 Dec 2026). The videos were rendered before that change and were not rendered again: they show the
junction box before it was lengthened, ending 21 mm behind the cable duct, and are otherwise current. The posters show the
opened base without the upper body and are not affected.

Second later change, not in the videos: on 8 Dec 2026 the on/off switch of the robot was drawn at the horizontal centre of the
rear panel, in its opening (owner statement of 8 Dec 2026; record in `evidence/2026-12-08-roadmap-audit/rear_switch/`). The
videos predate it: they show the switch opening empty and 26 mm to the left of the panel centre, and the caption at 50 s
does not name the switch.

## State

Both videos are finished, verified and looked at. Times in the logs are UTC.

| Video | Segments | Render time | Seconds per frame | Joined file (CRF 27) | File in `media/` (CRF 39) |
|---|---|---|---|---|---|
| 1920 x 1080 | 27 | 3.45 hours | mean 4.73 (2.4 to 11.0 per segment) | 11,953,723 bytes, SHA-256 `edf4e6250bb8405be35d0353a99b98489c326f230f281ae5e231417ee5c8b669` | `openamrobot-2-tour-1080p.mp4`, 2,922,807 bytes, SHA-256 `57096c930119838833f786318f84ff75b545d8a6e49adb43d42c9eb6adfd0539` |
| 1080 x 1350 | 21 | 2.82 hours | mean 3.86 (2.2 to 6.1 per segment) | 10,451,715 bytes, SHA-256 `3bb8c9b6e059af144c500ae2e0440171852f25eb1216537b8893d35c025e10db` | `openamrobot-2-tour-1080x1350.mp4`, 3,062,021 bytes, SHA-256 `5f4479b3926ffba08542454ece7945487549178ae7c2e7721ea72c69d587ed56` |

Joined files (checked by `join.sh`): 2,626 frames, 87.533333 s, h264 High, yuv420p, 30 fps, every time step exactly one
frame, one key frame per segment (27 and 21), one full decode without an error line, `moov` in front. The joined files
are larger than the size limit for a push in the build environment (3,500,000 bytes), so they are not in this
repository.

Files in `media/`: one re-encode of each joined file (libx264, preset slow, CRF 39, yuv420p, no audio, `+faststart`).
Each has 2,626 frames at 30 fps and decodes fully without an error line. Three frames of each were looked at at full
size (26.5 s, 50 s and 71.5 s; all camera stops): label numbers and names, the title in the corner and the captions are
sharp and readable, with no blocks or halos around the text; thin lines and fine geometry are slightly softer than in
the CRF 27 file (compared on the 1920 x 1080 frame at 50 s). Frames during camera moves were not looked at.

Posters in `media/`: `openamrobot-2-tour-1080p-poster.png` (162,747 bytes, SHA-256
`92ae5d9f1b912c64a30ad5025a115f921e604921f3f3e03795054b675f34a160`) and `openamrobot-2-tour-1080x1350-poster.png`
(130,029 bytes, SHA-256 `fc53f7690802043345d9ea93081b10d143f3590defda9937c1b981d59d2c61d1`): frame 780 of the tour
(26 s, a camera stop), rendered by `poster_frames.js` and reduced to a palette of 192 colours. Compared with frame 780
decoded from the files in `media/`: mean absolute difference 2.05 (1920 x 1080) and 2.44 (1080 x 1350) on the scale 0
to 255, against 13.9 and 25.7 for frame 600, so each poster is a frame of its video.

`job.log` holds one line per segment, per join and per re-encode. `log_summary.txt` lists every segment with its
frames, bytes, seconds per frame and SHA-256, the join checks and the probes.

## Method

The tour is rendered as on 9 Nov 2026 (`scripts/render_tour.js`: render mode of `exploded.html`, one PNG per frame from
`window.__renderFrame(n)`, piped into ffmpeg; libx264, preset veryfast, CRF 27, yuv420p, 30 fps, no audio; 2,626 frames
per video), but in segments, because one call of the render environment ends after 10 minutes:

- `render_tour_segment.js` renders frames A to B only and writes `seg_<A>_<B>.mp4`. No frame folder is written. Every
  segment is its own encode with a closed GOP, so it starts with a key frame. With `--budget` a run stops cleanly when
  its time is used up and names the file after the last frame it holds.
- `seg.sh` serves the pages, runs one or more segments and logs one line per segment (`job.log`). `next.sh` finds the
  first frame that no segment holds yet and renders from there, so the job can be resumed at any point.
- `join.sh` joins the segments with the ffmpeg concat demuxer (stream copy, `-movflags +faststart`) and checks the
  result: frame count, duration, resolution, codec, pixel format, frame rate, presentation times in steps of exactly one
  frame, one full decode. The concat list states the exact length of every segment (frames / 30 s): the length in the
  MP4 header is rounded to 1 ms and shifted the join by a third of a millisecond in the first test.
- `poster_frames.js` renders the poster frame of both videos (frame 780 of the tour, as the earlier jobs did);
  `tour_preview.js` renders one reduced frame per tour stop; `sheet.py` makes the contact sheets; `store_probe.js`
  measures the dark-store render.

Frames do not depend on the frames rendered before them: frames 390 to 409 at 1920 x 1080 were rendered once in a row
and once as two separate runs starting at 390 and at 400, and the 20 PNG hashes are identical (`frames_390-409.sha256`).

## Finished 1920 x 1080 video (looked at)

`contact_1080p_1.jpg` and `contact_1080p_2.jpg`: one frame 0.5 s after each of the 36 tour stops, taken from the joined
file. Seen in these pictures and in frame 1515 (50 s) at full size:

- 46 s and 48 s, static lift column: no lift stop sensors and no flag rod. The caption says they are removed.
- 50 s, full size: the labels are 57 FB-B, 59 F0 main fuse, 58 BUS+ / BUS-, 78 G10 power plate. No part is labelled as
  contactor, safety relay unit or 24 V converter, and `model/exploded.json` names these parts only in notes that say
  they are removed or not placed. The caption says FB-A, the stop relays K1 and K2 and the precharge parts of BOM 7.17-F
  are not placed yet. Red bars and one dark block with a red top to the right of FB-B carry no label; they were not
  identified by eye.
- 43.5 s and 45 s: the square arm post with the cable duct on its rear face; the caption says 60 x 60 and "cable duct
  and screen pockets on the rear face of the post".
- 71.5 s to 77.5 s: one cable chain behind the lift on the chain supports; no cable channel on either side of the lift.
- 79.5 s and 84 s: the second E-stop on the lid of the junction box.
- Captions are inside the frame and readable at all 36 stops.

## Finished 1080 x 1350 video (looked at)

`contact_1080x1350_1.jpg` and `contact_1080x1350_2.jpg`: one frame 0.5 s after each of the 36 tour stops, taken from the
joined file (the sheet titles say 7 Dec 2026; the render of this video ended on 8 Dec 2026). Seen in these pictures
and in four frames at full size (26.5 s, 50 s and 71.5 s from the file in `media/`, 43.5 s from the joined file):

- 46 s and 48 s, static lift column: no lift stop sensors and no flag rod. The caption says they are removed.
- 50 s and 52.5 s: the labels are 57 FB-B, 59 F0 main fuse, 58 BUS+ / BUS-, 78 G10 power plate. No part is labelled as
  contactor, safety relay unit or 24 V converter. The caption says FB-A, the stop relays K1 and K2 and the precharge
  parts of BOM 7.17-F are not placed yet. The red bars and the dark block with a red top next to FB-B carry no label
  here either.
- 43.5 s and 45 s: the square arm post with the cable duct on its rear face; the caption says 60 x 60 and "cable duct
  and screen pockets on the rear face of the post". The 60 mm cannot be measured in a picture.
- 71.5 s to 77.5 s: one cable chain behind the lift on the chain supports; no cable channel, sleeve or tube beside the
  lift on either side. The caption says all lift and upper-body cables enter from the rear and are not routed in this
  model.
- 79.5 s and 84 s: the second E-stop on the lid of the junction box.
- Captions are inside the frame and readable at all 36 stops; the longest take three lines.
- The title in the upper left corner lies over geometry of the zoomed view at 46 s, 48 s, 50 s, 65 s and 69.5 s and is
  hard to read there in part. The captions are not affected.

## Preview gate (looked at before the long render)

`contact_preview_16x9.jpg` and `contact_preview_4x5.jpg`: one reduced frame 0.5 s after each of the 36 tour stops (the
keyframes of `model/exploded.json`), 960 x 540 and 540 x 675. Seen in these pictures:

- No lift stop sensors and no flag rod at 46 s (the caption says they are removed). No contactors, no safety relay and
  no 24 V converters are labelled or named as placed at 50 s (the caption says the stop relays and the precharge parts
  of BOM 7.17-F are not placed yet). At 54 s the receiver space is labelled as reserved.
- At 71.5 s to 77.5 s: one cable chain behind the lift on the chain supports, no cable channel, sleeve or tube beside
  the lift on either side.
- At 43.5 s and 45 s: the 60 x 60 post with the cable duct on its rear face; the caption says so.
- Captions are inside the frame and readable at every stop in both formats; the longest ones take three lines.
- In the 4:5 cut at 46 s and 48 s the title in the upper left corner lies over dark geometry of the zoomed lift view and
  is hard to read there. The caption is not affected.

These are reduced frames; the full-size frames of the finished files are described in the two sections above.

## Dark-store video

`store_probe.js` opened the render mode of `robot.html` with the settings of the last store render (1920 x 1080, 24 fps,
speed 7.5). The page was ready after 24 s. One frame took 72 s (frame 0) and 47 s (a second frame). The run has 894
frames, so the video is not feasible in this environment; it was not rendered. The store video and the store stills in
`media/` are unchanged and stay labelled as the earlier renders.

## To repeat

Serve nothing by hand: set `ROOT` to `docs/assets/roadmap` and the Playwright variables of the environment, then run
`bash next.sh <format>` (`1080p` or `1080x1350`) until it prints "complete", then `bash join.sh <format> <out.mp4>`.
Look at the contact sheets of the joined file before the video is used. The file for `media/` is one re-encode of the
joined file: `ffmpeg -i <out.mp4> -c:v libx264 -preset slow -crf 39 -pix_fmt yuv420p -an -movflags +faststart <file>`.
Publish a poster only together with its finished and verified video.
