# Evidence: grocery workflow videos of 27 December 2026 (hardware rev 4.6 issue 6)

Three workflow videos and one combined video of OpenAMRobot 2.0 in grocery sites, made as simulation
visualizations with the roadmap page renderer. Visual and media work only. Nothing in the videos is tested,
measured, certified or deployed; the robot steps are development targets shown in simulation.

## Precondition block

| Item | Value |
|---|---|
| Repository | `openAMRobot/openamrobot-docs` |
| Branch | `media/grocery-workflow-videos`, from `roadmap/hw-rev4.6-issue6` |
| Parent SHA | `e7319657922b84651661b4841c3d2ecf34dda044` |
| Robot source (read only) | `openAMRobot/openamr-platform-hw`, branch `hw/rev4.6-issue6`, commit `da6e9a1c843e06b7111940610bf7c381933be1f8`, folder `mechanical/cad/OpenAMRobot_2.0_rev4.6`, configuration A1 |
| STEP archive | `01_Full_assembly/MMP_00_00_00_000_full_assembly_rev24_A1.step.zip`, SHA-256 `e8c3fef35090167647f5086fada917490ee5107db4291acdd139a771c2c9acf4` (checked before use) |
| Expected outcome | Four MP4 files and their posters in `evidence/2026-12-28-grocery-videos/media/`, the video scenes and the STEP-based robot model behind a URL parameter of `robot.html`, this evidence folder, a section in `STATE.md`, a draft pull request against `roadmap/hw-rev4.6-issue6` |
| Not touched | Safety logic, wiring, firmware, hardware documents, licence files, dependency manifests, the public page model and the defaults and controls of `robot.html` |

The same block (repository, branch, parent SHA, expected outcome) was printed before every commit of the branch.

## Result

| File in `evidence/2026-12-28-grocery-videos/media/` | Content | Frames | Duration | Size (bytes) | Limit |
|---|---|---|---|---|---|
| `grocery-01-hub-replenish-and-pick.mp4` | Scene A, compact fulfilment hub | 1437 | 59.88 s | 19,108,961 | 20 MB |
| `grocery-02-store-case-exchange.mp4` | Scene B, shelf-ready case exchange | 1395 | 58.12 s | 19,075,596 | 20 MB |
| `grocery-03-store-morning-readiness.mp4` | Scene C, morning readiness item by item | 1238 | 51.58 s | 18,927,103 | 20 MB |
| `grocery-00-three-workflows.mp4` (removed, see below) | Opening card, scenes A, B and C without their roadmap cards, roadmap card, end card | 4094 | 170.58 s | 57,031,777 | 60 MB |

The combined video was removed from the branch on 28 December 2026, after the review by the docs owner in pull request 157: it
repeats the three scenes, and a file of 57 MB stays in the Git history for good. It is meant for a video platform. The file is
at commit `6302c0f` (SHA-256 `0d4858a8978e3e9f259de64b245e6f82f8691e867fb1f9c68480775f66258994`); its poster stays in the folder. The three
scenes, their posters and the still pictures are also proposed for `main` on their own, without change, in pull request 159
(https://github.com/openAMRobot/openamrobot-docs/pull/159).

All four: H.264, yuv420p, 1920 x 1080, 24 fps, no audio (ffprobe output in `checks/ffprobe.txt`). One poster PNG per video in the
same folder (grocery-01-hub-replenish-and-pick-poster.png 540,340 bytes; grocery-02-store-case-exchange-poster.png 512,430 bytes; grocery-03-store-morning-readiness-poster.png 508,881 bytes; grocery-00-three-workflows-poster.png 607,247 bytes; limit 1 MB each).

Picture set, added on 28 December 2026 at the owner's request: 21 still pictures, seven per scene, in
`evidence/2026-12-28-grocery-videos/media/stills/` (JPEG, 1920 x 1080, 225,117 to 507,081 bytes each, 7,994,964 bytes in total). Each shows the state of one video
frame from a camera position that the video does not use, without the on-screen texts of the video and with the corner
caption "OpenAMRobot 2.0, simulation visualization". One line per picture with frame, camera and a sentence on what it
shows: `stills.md`.

## What is where

| Path | Content |
|---|---|
| `docs/assets/roadmap/model/grocery.js` | Video engine: time line, base paths, lift, arm motion with the page kinematics, objects, shots, overlays, cards, collision check |
| `docs/assets/roadmap/model/grocery_scenes.js` | Site kit (shelves, products, totes, risers, figures, roll cage, bench) and the two-arm skills |
| `docs/assets/roadmap/model/grocery_scene_a.js`, `_b.js`, `_c.js` | The three scenes |
| `docs/assets/roadmap/model/grocery_ik_a.bin`, `_b.bin`, `_c.bin` | Recorded solutions of the arm kinematics per scene, so that every render worker draws the same motion |
| `docs/assets/roadmap/model/oamr2_rev46_issue6_A1.glb` | Robot model built from the STEP file (video scenes only) |
| `storyboard/` | Shot list per scene and one still per shot at 1280 x 720. Made before the first full render of each scene and made again for the final state after the review fixes |
| `checks/` | Model check, collision check on every 10th frame, intersection measure with the drawn geometry on every frame (scenes A and C before and after the correction of pass 8, scene B before and after the correction of pass 9), tote wall check, roll cage wall and shelf upright check of scene B, the placed case in the picture of the verify shot of scene B, turn check, carrier check, review checklist, review pass with the defect lists (`review-pass.md`), ffprobe output |
| `reach/` | Reach studies with the page kinematics for the frontal working pose, the totes and the case carrier |
| `step_model/` | STEP to GLB scripts, logs and report |
| `tools/` | Headless browser helpers used for the stills and checks |
| `stills.md`, `tools/stills.js`, `tools/stills.json` | The list of the 21 still pictures, the tool that renders them and its specification (video frame, camera and sentence per picture) |

The scenes load only with the URL parameter `grocery` of `robot.html`
(`robot.html?render=1&grocery=A`, `B`, `C`; `X` draws the cards of the combined video, `M` the model for the model check;
`model=page` selects the page model instead of the STEP-based one). Without the parameter the page is unchanged.

## How the videos were rendered

```
(cd docs/assets/roadmap && python3 -m http.server 8765) &
node scripts/render_store.js 1920 1080 evidence/2026-12-28-grocery-videos/media/grocery-01-hub-replenish-and-pick.mp4 \
  --fps 24 --workers 3 --frames-dir <frames>/a --target-bytes 19400000 --preset slow --query "grocery=A"
node scripts/render_store.js 1920 1080 evidence/2026-12-28-grocery-videos/media/grocery-02-store-case-exchange.mp4 \
  --fps 24 --workers 3 --frames-dir <frames>/b --target-bytes 19400000 --preset slow --query "grocery=B"
node scripts/render_store.js 1920 1080 evidence/2026-12-28-grocery-videos/media/grocery-03-store-morning-readiness.mp4 \
  --fps 24 --workers 3 --frames-dir <frames>/c --target-bytes 19400000 --preset slow --query "grocery=C"
node scripts/render_store.js 1920 1080 x.mp4 --fps 24 --workers 1 --frames 0:312 --frames-dir <frames>/x --query "grocery=X"
```

`scripts/render_store.js` is the existing renderer; the only changes are two options, `--query`, which appends URL
parameters, and `--preset`, the x264 preset of the encode (the default is the old value). Rendering is deterministic per
frame and runs in parallel workers; `--frames A:B` renders a frame range again and `--resume 1` keeps complete frames. The
two-pass encode to the target size is the one of the script (`--target-bytes`).

Timing probe at the start (existing store scene, 1920 x 1080, full look, software WebGL on 4 CPU cores, while the STEP
conversion ran in parallel): 10 frames in 63 s with 1 worker, 20 frames in 71 s with 2 workers, 20 frames in 54 s with
4 workers. Chosen: the full look and 3 workers, which leaves one core for the storyboard work of the next scene.

| Scene | Frames | First full render (frames only) | Final full render (frames and encode) | Workers | Look |
|---|---|---|---|---|---|
| A | 1437 | 1657 s | 1472 s for the frames, 68 s for the two-pass encode (render of pass 8) | 3 | full |
| B | 1395 | 1310 s | 1316 s for the frames, 81 s for the two-pass encode (second render of pass 9) | 3 | full |
| C | 1238 | 1989 s | 1647 s for the frames, 64 s for the two-pass encode (render of pass 8) | 3 | full |

The first full renders of the three scenes together took 4956 s, well inside the 5 hours of the plan; the light look was not
needed. Between the first and the final full render the scenes were rendered again after review passes 1 to 3 (frames only, from the render logs: scene A 1338 s and 1542 s, scene B 786 s and 1319 s, scene C 1734 s). After passes 4 and 5 only the affected frame ranges were rendered again and each changed scene was encoded again from its frame folder: scene A frames 1180 to 1436 twice (217 s and 221 s), scene B frames 552 to 699 twice (149 s and 162 s), scene C frames 130 to 227 (140 s), 930 to 1145 (328 s) and 930 to 1025 (152 s). After the owner of the repository had watched the videos and reported hands and products passing through products and shelf boards, the shelf motions and the shelf layout of scenes A and C were changed (review pass 8); both scenes were rendered again in full (the times in the table are those renders; the last full renders before them took 1602 s for scene A and 1740 s for scene C) and the combined video was built again. After that the owner asked for the same correction of scene B: the case motions and the layout around them were changed (review pass 9), scene B was rendered again in full (1251 s; the last full render before it took 1254 s) and the combined video was built again. A check written in the same pass for the wire walls of the roll cage then found the right gripper through one of them; the roll cage was turned with its long side to the aisle, and scene B and the combined video were made once more (the time in the table is that render).

Combined video (no scene rendered a second time):

```
bash evidence/2026-12-27-grocery-workflow-videos/tools/combine.sh <frames> evidence/2026-12-28-grocery-videos/media/grocery-00-three-workflows.mp4
# <frames>/x: frames 0 to 311 of "grocery=X" (opening card 72, roadmap card 120, end card 120 frames)
# final build (after the correction of scene B): 4094 frames, 170.58 s, two-pass at 2673 kbit/s, preset slow, 57,031,777 bytes, 241 s (five earlier builds took 455 s with a cold disk cache, 209 s, 207 s, 208 s and 209 s)
```

## Checks

| Check | Result |
|---|---|
| STEP archive SHA-256 | PASS, equal to the stated value |
| Robot model against the package values and the two package renders | PASS with notes, `checks/model-check.md` |
| Engine errors (reach, straight approach, carried objects, grip width at most 88 mm) | 0 in all three scenes; recorded arm solutions replayed without a new solution (A 3360, B 424, C 2278) |
| Collision check of the engine on every 10th frame (seven spheres per arm against the boxes of the robot, the totes, the risers, the carrier and the site; not the products, not a carried product, not the shape of the fingers) | A: 130 frames, 3 hits, all of them the intended hook of the left jaws on the rim of the stock tote (frames 260 to 280, up to 6.3 mm). B: 125 frames, 0 hits. C: 110 frames, 0 hits. `checks/scene-a-collision.json`, `-b-`, `-c-` |
| Intersection measure with the drawn geometry on every frame (`tools/intersect.js`: meshes of the arm links and fingers and the box of a carried object against shelf products, other objects, site boxes and the body of the robot; a shelf-ready case of scene B is its walls and its content; depth above 4 mm) | Scene A: before the correction of pass 8 194 of 1293 frames with a contact, deepest 63.2 mm (a carried carton inside its neighbours); after it 42 frames, deepest 9.0 mm, no carried product inside another product. Scene C: before 118 of 1098 frames, deepest 49.5 mm; after 20 of 1094 frames, deepest 9.7 mm, no carried product inside another product. Scene B: before the correction of pass 9 421 of 1251 frames, deepest 80.7 mm (a carried case or tray inside the cases beside its place on the shelf); after it 0 of 1252 frames. The wire walls of the roll cage and the shelf uprights of scene B are not boxes of this measure; a second tool checks the arm meshes and the cases against them (tool `cagewall.js`, results `scene-b-roll-cage-walls.json` and `-before.json` in `checks/`): before, the outer finger of the right gripper went 5 mm through the right wall of the roll cage in 27 frames; after, no contact in 643 frames, nearest 56 mm, and the arms stay 125 mm in front of the shelf uprights. Contacts remain in scenes A and C, so this is not a PASS for them. `checks/scene-a-intersections.json`, `-b-`, `-c-`; before the corrections: `scene-a-intersections-before.json`, `-b-`, `-c-` |
| Turn on the spot with arms and load | PASS: 18 turns, swept radius at most 0.622 m, smallest margin 0.128 m in the 1.50 m aisle, `checks/turn-check.md` |
| Base and staff clearance, every 0.1 s of simulation time | PASS: the outline of the base touches no floor obstacle; staff figure never nearer to the outline of the base than 1.31 m (A), 1.62 m (B), 2.76 m (C), `checks/clearance.json` |
| Arms against the packing bench of scene A (legs, lower shelf, cardboard stack), every frame | PASS after the fix of review pass 4: no contact in 1293 frames; before it the right gripper cut 15 mm into a bench leg in frames 1290 to 1340, `checks/scene-a-bench.json` |
| Case carrier of scene B | PASS: 120 mm channel, arm at least 81 mm from the neighbouring case or tray, `checks/scene-b-carrier.json` |
| Video format, duration and size | PASS, `checks/ffprobe.txt` |
| Review pass, one frame per second and every on-screen text at full size | Nine passes, see `checks/review-pass.md`. Passes 1 to 3 led to re-renders of changed shots and of whole scenes. Pass 4 (full, 259 frames, two reviewers per scene): 1 high, 3 medium, 18 low; fixed or accepted with a reason, the affected frame ranges rendered again. Passes 5 and 6: one reviewer per re-rendered range. Pass 7 (second full pass, 259 frames): 0 high, 3 medium, 18 low; the two findings on the tray shot of scene B were fixed, the others accepted with reasons. NOT reached: a full pass that finds nothing, which the task asks for. The loop stopped at the time limit. The last change (the tray shot of scene B, frames 552 to 699) was looked at once more by one reviewer run: 0 high, 0 medium, 2 low, both accepted. Pass 8 followed the owner's report of hands and products passing through products and shelf boards: scenes A and C were corrected and rendered again, and three reviewer runs per scene looked at 249 frames of the new renders (one per second, every on-screen text, every 12th frame of the shelf work): 0 high, 0 medium, 13 low, no visible intersection reported, nothing changed after it. Pass 9 looked at scene B only, twice. First render of the pass: 139 frames, three reviewer runs, 0 high, 1 medium (in the verify shot the arm of the robot hangs in front of a corner of the placed case; measured, camera kept) and 3 low; a remark of that pass led to the check of the roll cage walls and to a second render. Second render, the final one: 147 frames, three reviewer runs, 0 high, 0 medium and 3 low items, two accepted with a reason and one checked on the frame and found to be no defect; no visible intersection was reported, and the reviewers note that contacts of a centimetre or two cannot be judged at full-frame size. The combined video was built again from the same frames and checked with ffprobe only. |
| `python3 scripts/check_roadmap.py` | PASS: "Roadmap check passed: 6 pages, snapshot 27 Dec 2026", exit 0 |
| Other repository checks | `bash scripts/check_docs.sh`: PASS, 0 warnings. `python3 -m unittest discover -s scripts/tests`: 177 tests, OK. `python3 -m unittest discover -s tests`: 15 tests, OK. `python -m unittest discover -s tools/docs_mcp/tests`: 13 tests, OK. Tracked JSON and XML: 64 and 1 files parse. No merge markers, governance files present. Organisation checks on the changed files: decisions of record 0 findings, public extract 0 findings, pull request evidence check PASS (exit 0) with seven informational questions on Decisions impact, answered there. `mkdocs build --strict`: BLOCKED here, not PASS (the social card plugin downloads a font from a host that the network policy of the build environment does not allow); with the `social` plugin line removed in a temporary copy of `mkdocs.yml` the strict build passes (exit 0). Workflow policy check: 8 findings (actions not pinned to a commit), the same 8 on the base commit; this pull request changes no workflow. Roadmap model parity (`parity.py --ci`): exit 0, warnings only, files not touched here. The link check of CI (lychee) was not run locally |

Collision check, note: the task asks for every 10th frame; the JSON files hold that run. A second run of the same check on
every frame of the final scenes found no contact in scenes B and C (1252 and 1094 frames) and, in scene A, only the intended
rim contact (frames 255 to 284, up to 6.4 mm). The two short contacts of the right gripper with a shelf board that the first
renders of scene A had (frames 698 to 699 and 912 to 918) are gone with the new shelf motions.

Correction of 27 December 2026 (review pass 8): the first version of this README reported "0 hits" for scenes B and C and
said under Not verified that the check covered carried products. It did not. The check knows the arms as seven spheres and
the site as boxes; it does not know the products on the shelves, a carried product or the shape of the fingers. The owner of
the repository watched the first renders and saw hands and products pass through neighbouring products and shelf boards.
The intersection measure was written after that report and confirmed it: in scene A a carried carton was up to 63 mm inside
its neighbours in the close head camera shot, fingers and the wrist link were up to 29 mm inside products; in scene C a
carried carton was up to 50 mm inside its neighbours and fingers up to 26 mm inside bottles.

What was changed in scenes A and C: 35 mm between the products of the facings in which the arms work (17 mm before; a
finger is 22 mm thick beside the product); the place behind a product that an arm takes is empty; a carried product is
turned and lifted in front of the shelf and then goes straight in, where before it turned on its last 3 cm; the arms go to
a point in front of the shelf before a grasp and fold back in two joint steps, where before one joint move swung the hand
through the shelf front; the leaning bottle of scene C is replaced by a bottle that is set down turned (see Simplified).

Correction of 28 December 2026 (review pass 9), scene B: the owner of the repository asked for the same correction of scene B.
With the measure extended for shelf-ready cases (see the note below), the scene as rendered until then had contacts in 421 of
1251 frames, up to 81 mm: the carried case cut the rear corner of the damaged case on the roll cage (frames 369 to 379, 57 mm); the tray and the new case were moved sideways while their fronts were still 8 cm inside the row of cases on the shelf (frames 612 to 621 and 801 to 812, 81 mm); while the robot stood at the shelf, the cases on the carrier were 14 mm inside the front edge of the shelf board (frames 544 to 882); the outer finger of each gripper was inside the side wall of the case beside the worked position (frames 570 to 581 and 851 to 864, 46 mm); a finger was 8 to 9 mm inside a wall of a case on the carrier in two single frames (702 and 703); and at the collection container the tray on the carrier was 24 mm inside the front wall (frames 1041 to 1111).
The wire walls of the roll cage are drawn as bars and are not boxes of the measure. A second tool, written in this pass (`tools/cagewall.js`), found one more contact there: while the hands went to the case on the roll cage, the outer finger of the right gripper reached 5 mm through the wall at the right side of the cage (frames 279 to 305), and the last arm link touched it.

What was changed in scene B: the robot stops 6 cm further from the shelf (8 cm between its base and the shelf board) and 2 cm further from the roll cage (4 cm), so that the cases on the carrier stay in front of both; for the longer reach the lift stands 8 cm (shelf) and 6 cm (roll cage) lower, so that the hands are higher against the shoulders; a case or tray is pulled back until it is clear of the row before it is moved sideways to its carrier position, and the new case is moved in front of its place before it goes in; the hands go to a point in front of the shelf before a grasp and come back out through it; on the board the robot works on, the two cases beside the worked position stand 45 mm from it (17 mm before; the outer finger of a gripper is 22 mm thick); the damaged case stands 0.16 m deeper on the roll cage; the roll cage stands with its 800 mm side to the aisle (its 720 mm side before), so that its right wall is 0.31 m from the centre line of the robot instead of 0.23 m; the front wall of the collection container is 0.33 m high, lower than the carrier plate, so that the tray on the carrier passes over it.
Scene B and the combined video were rendered again, twice: once after the correction of the case motions and once more after the roll cage was turned. The final files are those of the second render.

Intersection measure, note: what remains in scenes A and C after the correction of pass 8, on every frame, depth above 4 mm.
None of it is fixed. Scene B follows below the table.

| Scene | Frames | Contact | Deepest |
|---|---|---|---|
| A | 428 to 438, 577 to 587 | A finger of the left gripper and a carton in the stock tote | 9.0 mm |
| A | 481 | The carried carton and the box of the chest equipment of the robot (found by the check added in pass 9; the motion is that of pass 8) | 7.0 mm |
| A | 726 to 729 | A finger of the right gripper and the shelf board at 0.86 m | 8.0 mm |
| A | 945 to 966 | A finger of the right gripper and a can on the shelf | 7.9 mm |
| A | 969 | The carried can and the shelf board at 0.86 m | 7.0 mm |
| A | 1128 to 1138 | The last link of each arm and the shelf board at 1.20 m, at the PET bottles | 7.1 mm |
| A | 1131 to 1133 | A finger and the last link of each arm and a bottle on the shelf | 6.5 mm |
| C | 231 to 235 | A finger of the left gripper and a carton in the stock tote | 9.0 mm |
| C | 384 to 385 | A finger of the left gripper and a bottle on the shelf (5.6 mm), then the shelf board at 0.86 m (9.7 mm) | 9.7 mm |
| C | 592 | A finger of the left gripper and a can on the shelf | 9.2 mm |
| C | 730 | The last link of the right arm and a restocked water bottle | 5.2 mm |
| C | 757 to 767 | A finger of the right gripper and a bottle on the shelf | 5.7 mm |

Scene B after the correction of pass 9: the measure reports no contact in 1252 frames, none at four samples per frame
(5005 samples, `node intersect_run.js grocery=B intersect.js 0.25`) and none with the threshold lowered from 4 mm to 1 mm.
The collision check of the engine on every frame reports none either.
The wire walls of the roll cage and the uprights of the shelf are not boxes of these two checks. `tools/cagewall.js` checks the meshes of the arms and the boxes of the cases against them on every frame (`checks/scene-b-roll-cage-walls-before.json`, `scene-b-roll-cage-walls.json`): no contact in 643 frames near the roll cage, the nearest arm vertex is 56 mm from a wall (the outer finger of the right gripper, frame 444), the carried case stays 203 mm from the walls, and at the shelf the arms stay 125 mm in front of the uprights.
Not checked by any tool in scene B: the label rail and the labels on the front edge of the shelf boards (8 mm thick; the cases on the carrier stand 46 mm in front of that edge), the content of the collection container, the staff figure and the background objects.
This is a result of checks on drawn geometry, with their limits; it says nothing about a real robot.
The limits of the measure are stated at the top of `tools/intersect.js`: products are boxes; the product an arm is about to
take or has just set down is left out for that arm; a tote and the products inside it are not checked against each other;
a shelf-ready case is four walls, a floor and one box for its content; contacts of 4 mm or less are not reported; the
staff figures are not part of the measure.

Extension of the measure in pass 9: a shelf-ready case is open at the top, so for the arms it is no longer a solid box but
its walls and its content (before, a finger on the inner side of a wall that it holds counted as a contact of 31 to 38 mm);
the cases on the shelves and on the roll cage are obstacles; a case that stands on the carrier is checked against the site
and the other cases while the robot moves; a carried object is checked against the base, the lift column and the chest
equipment of the robot. All six result files were written again with the extended tool. For scenes A and C this adds one
item: one frame in which the carried carton touches the box of the chest equipment (scene A frame 481, 7.0 mm, before and
after the correction of pass 8; scene C frame 262, 4.0 mm, only before it). The first version of this note therefore gave
193 and 41 frames for scene A and 117 frames for scene C, and for scene B as it was then 186 frames and 57.2 mm.

Totes: the intersection measure leaves totes out, because a hand inside a tote is not a contact. A second tool
(`tools/totewall.js`, every frame) checks the fingers and the last two arm links against the 4 mm walls of the totes
(`checks/scene-a-tote-walls.json`, `scene-c-tote-walls.json`). Scene C: no cut in 1094 frames, also in the carry pose in
which the open fingers hang at the front rims of the totes (a reviewer of pass 8 asked for this check). Scene A: no cut
except in the three frames after the left gripper lets go of the rim of the stock tote (frames 295 to 297, the fingers
cross the wall up to 39 mm below the rim). The rim hook is unchanged from the first renders and is not fixed.

## Still pictures

The owner asked on 28 December 2026 for a set of pictures from each video: five to seven each, from different angles, that
show what the robot does.

- Tool: `tools/stills.js` with the specification `tools/stills.json`. The page function `__grocery.still(t, camera)` sets
  the scene to the state of one video frame and draws it from a free camera without the on-screen texts; the tool adds
  the corner caption in the style of the videos and writes a JPEG (quality 0.92).
- Command: `node stills.js stills.json <outdir> 1920 1080`, with a web server in `docs/assets/roadmap` on port 8765.
  Rendered from the scene files of this commit, the state of the videos. Engine errors: 0. Result: 21 files,
  225,117 to 507,081 bytes each, 7,994,964 bytes in total; list in `stills.md`.
- Nothing was arranged for the pictures: robot, arms, products and staff figure are where the video frame has them. The
  camera is free, so a picture can show a side of the scene that no shot of the video shows.
- Choice of frames: none of the 21 frames lies in a frame range in which the intersection measure reports a contact
  (`checks/scene-a-intersections.json`, `scene-c-intersections.json`; scene B has none). The nearest such range is 12
  frames away in scene A and 30 frames in scene C.
- Review: four looks by independent AI reviewer runs, each at full size. First look, the 21 pictures of the first version: 0 high, 5 medium, 37 low. It found no certain intersection, no camera inside an object and the caption complete on every picture; the medium items were three sentences that said more than the picture shows and two pictures that read badly (the gripper at the packing bench looked as if it were under the worktop; the placing of the case was hard to read). After it five pictures were replaced or taken again from another frame or camera, and the sentences of seven others were corrected. Second look, the 13 pictures changed by then: 0 high, 4 medium, 33 low; the medium items were two pictures (the packing bench was only a strip at the edge of its picture; the carton picture of scene C stood too close to the shelf and showed neither a gap nor a held carton). Both were taken again and three sentences corrected. Third look, the five pictures changed by then: 0 high, 1 medium (the gripper that holds the carton was hidden behind the other arm), 10 low; that picture was taken again at frame 290 and one sentence corrected. Fourth look, that one picture: 0 high, 0 medium, 9 low. Two sentences were changed after the last look at their picture, following its notes. The low items that stay are places where two things overlap in the picture and the depth cannot be read, parts cut by the edge of the picture, and the remark that most pictures show the robot from behind or from the rear quarter. Details in `checks/review-pass.md`.

## Values the task asks to state

- Aisle width: 1.50 m between the shelf fronts in all three scenes (required: at least 1.3 m).
- Riser under each tote: 120 mm, unchanged. The legs of the riser frame stand on the flat part of the cover (measured by
  ray casting on the STEP mesh: flat for 0.22 m to each side of the centre line and up to 0.32 m forward), the tote
  overhangs on rails. Tote floor 0.420 m above the ground, rim at 0.616 m.
- Staff figures: no face. Checked every 0.1 s of simulation time (`checks/clearance.json`): the centre of the figure is never nearer to the outline of the robot base than 1.31 m in scene A, 1.62 m in scene B and 2.76 m in scene C.
- Finger opening: drawn from the measured tip gap of the page arm model (144 mm fully open, linear in the joint angle).
  The scenes never ask for more than 88 mm; the engine reports an error above that (0 errors).
- Case carrier (scene B, a concept, not a part of rev 4.6 issue 6): plate top 355 mm above the floor, 59 mm above the cover,
  because the arms do not reach a case at cover height with the lift down. Two cases of 300 x 200 x 220 mm, 120 mm centre
  channel, 520 mm over both cases. The case fronts are 0.46 m from the centre of the base (measured on the drawn case):
  33 mm past the front of the base outline (0.427 m) and 70 mm past the front of the chassis box of the collision model
  (0.39 m); the task allows 80 mm past the front edge of the cover. Earlier versions of this README said 64 mm past the
  outline. That value was wrong: it was taken from the hand position, which is 30 mm in front of the centre of the case.
- Speed factors of the corner caption: A 1x, 3.5x, 4.5x, 3x, 1.5x, 3x, 1.9x, 3x, 7.4x, 2.5x; B 2.5x, 1x, 2.4x, 3.9x, 5.1x, 6.8x, 5.8x, 2x, 4.4x, 4.2x, 2.2x, 1.4x; C 1.2x, 1.9x, 5.3x, 4.4x, 5.7x, 2x, 2.3x, 3.3x, 1x; cards 1x.

## Simplified against the task description

- All scenes: the riser frame under each tote is a concept part (120 mm high, legs on the flat part of the cover, the tote overhangs on rails). The tote walls are inside the outline of the base (286 mm from the centre line against a half width of 291.2 mm); the rim lip of the tote model ends at 294 mm, 2.8 mm outside on each side. The finger opening is drawn from the measured tip gap of the page arm model (144 mm fully open); grasp force and friction are not modelled. Products are taken with the finger tips at their top edge: in a tote only the top of a product is free, and in a handover the second arm takes the product at its body. Each site has one charging dock with power as a background prop; the robot does not dock in the videos. A packing bench stands only in the hub (scene A). Detection frames come from scene ground truth: the outline of the whole object, also where the robot's own body hides part of it, drawn only while at least 35 % of the frame is in the head camera view. Motion speeds are assumptions for a readable video; the caption gives the speed factor of every shot and no cycle time is shown. The staff figures are simple mannequins without faces and with two-part arms; with the hands held close to the chest the forearms can point up for a few frames.
- Scenes A and C, distance between facings: the task asks for robot facings about 17 mm apart. That holds for the facings the arms do not work in. In the facings where an arm takes or places a product, the products stand 35 mm apart (38 mm for the water bottles of scene A) since the correction of review pass 8. The reason is the gripper of the model: a finger is 22 mm thick beside the product, and its outer face is about 60 mm from the centre line when the gripper lets go. The place behind a product that an arm takes from the shelf is empty. A shelf in a store is usually filled more tightly; the videos do not show how the gripper would work there. Near a shelf the arm moves in two steps (first the joints that keep the hand back, then the others), goes to a point in front of the shelf and then straight in; it comes out the same way.
- Scene A: the totes stay on the robot at the bench (the robot stops with the front of its base 0.21 m from the bench edge); the picker's items join them there as two bags that the picker sets on the bench top. The prepared stock tote stands in the reserve rack on a board at riser height, so the left arm alone draws it level onto its riser (the jaws hook the rim at about 0.62 m). The order panel shows the split of Order A; Order B appears as its tick line at the bench. The picker and the trolley enter with part 2 (11:00). Between the two parts the robot is set back to the start of the aisle (cut, the time overlay changes).
- Scene B: "support from below" is not modelled, both grippers hold the case and the tray at the side walls. The carrier plate is 59 mm above the cover (see the carrier values). The team's staging in step 1 is shown as one case set on the roll cage. The robot stops 8 cm in front of the shelf board and 4 cm in front of the roll cage, so that the cases on the carrier stay in front of both, and reaches the rest with both arms; for that reach the lift stands lower, so that the hands are higher against the shoulders. A case or tray is pulled clear of its row before it is moved sideways. On the board the robot works on, the two cases beside the worked position stand 45 mm from it (17 mm between all other cases), because the outer finger of a gripper is 22 mm thick; a shelf in a store is usually filled more tightly. The damaged case stands 0.16 m back from the front edge of the lower level of the roll cage. The roll cage of this scene stands with its long side to the aisle (800 mm wide, 720 mm deep; the roll cages in the background of scenes A and C are 720 x 800 mm): with the short side to the aisle its side wall was 0.23 m from the centre line of the robot, too near for the right arm. The front wall of the collection container is 0.33 m high, lower than the carrier plate: the robot stops 1 cm in front of the container and the tray on the carrier reaches 24 mm over that wall. The robot backs off 0.14 m to verify. The full-screen head camera shot is the tray drop into the collection container. The staff figure takes the damaged case from the roll cage and carries it to the back room door; that walk happens during the head camera shot and is not shown. After the drop the robot returns to the head of the aisle (final shot). Steps 1 and 2 share one establishing camera move and step 7 runs into step 8 in one camera move, so the scene has nine cuts. The tray pull of step 5 is shown with a slow quarter orbit of the camera, from the side (the reach into the shelf) to above and behind the robot (both arms and both grippers on the tray); the grasp inside the shelf bay is seen with both grippers only in the head camera inset. Reduced lights: every second ceiling lamp is off and the exposure is lower than in the other scenes; the picture is kept bright enough to read the dark parts of the robot. With a case on the carrier the forearms cannot lie forward over the cover, so the robot drives with its arms held at its sides.
- Scene C: two facings are restored per shelf (cartons, then PET bottles), and at the third shelf the robot corrects one misplaced can and reports the stockout, so the left arm does not work at that shelf. The crooked bottle is the second bottle of the water facing: it is set down turned by 32 degrees and 30 mm short of its place, so it stands proud of the front line with 18 mm of its 66 mm base over the front edge of the shelf board, and the arm takes it again from the front and turns it straight. The first renders showed a bottle leaning on its neighbour; that was dropped, because a finger of the gripper does not fit between a leaning bottle and the bottle it leans on. After a placement the right arm moves back so that the head camera can check the facing. The staff figure works at the end of the aisle in the opening shot, leaves while the robot works and does not come back. The staff handheld is an overlay card. The clock stays at 06:15 until the final pan (06:55), so no cycle time can be read from it.

## Not verified

- Physical robot behaviour: nothing was tested on hardware. Reach, working pose and collisions come from the kinematics of the page arm model and a sphere and box collision model. There are no dynamics, payload, grasp force or stability calculations behind the motions.
- Collisions, what is checked and what is not. The collision check of the engine (`checks/scene-a-collision.json`, `-b-`, `-c-`) knows each arm as seven spheres and checks them against the boxes of the robot, the totes, the risers, the carrier and the site, and the outline of the base against floor obstacles. It does not know the products on the shelves, a carried product or the shape of the fingers. The first version of this text said that carried products were covered; that was wrong. The intersection measure with the drawn geometry (`tools/intersect.js`) was added after the owner of the repository had seen hands and products pass through products and shelf boards in the first renders. After the correction of scenes A and C it still finds contacts of fingers, of the last arm link and once of a carried can with a shelf board: at most 9.0 mm in 42 frames of scene A and at most 9.7 mm in 20 frames of scene C (list in the evidence README). They are not fixed. In scene A the fingers of the left gripper also cross the wall of the stock tote in the three frames after the rim hook lets go (frames 295 to 297, `checks/scene-a-tote-walls.json`); not fixed. Scene B was corrected in review pass 9. Before it the measure, extended for shelf-ready cases, found contacts in 421 of 1251 frames, up to 81 mm: the carried case inside the damaged case on the roll cage, the tray and the new case inside the cases beside their place on the shelf while they were moved sideways, the cases on the carrier 14 mm inside the front edge of the shelf board, fingers inside the side walls of the neighbouring cases, and the tray on the carrier inside the front wall of the collection container. A second tool, written in that pass for the wire walls of the roll cage, found the outer finger of the right gripper 5 mm through the right wall (27 frames); the roll cage now stands with its long side to the aisle. After the correction the measure finds no contact in 1252 frames of scene B, and the second tool none against the walls of the roll cage (nearest 56 mm) or the shelf uprights (125 mm). That is a result of the measure on drawn geometry, with its limits; it is not a statement about a real robot. Limits of the measure: products are boxes; a shelf-ready case is four walls, a floor and one box for its content; the product an arm is about to take or has just set down is left out for that arm; a tote and the products inside it are not checked against each other; contacts of 4 mm or less are not reported; the staff figures are not part of the measure. Drawn parts that are not boxes of the two checks are covered only where a tool was written for them (the tote walls, the bench legs, the walls of the roll cage and the shelf uprights of scene B); the label rails on the front edges of the shelf boards, the content of the collection container and the background objects are not checked.
- Camera views and detections: the head camera view is rendered from the head camera position of the model, not taken from a camera. Detection frames come from scene ground truth, not from a perception stack.
- Differences between the video model and the rev 4.6 issue 6 STEP: the arms are the articulated OpenArm model of the page, placed at the STEP arm mounts, not the arm bodies of the STEP file; 337 of 2420 tessellated solids are kept (fasteners, cables, harness segments and bodies hidden inside the closed base are dropped); the lift stage and the head move as rigid groups; colours are RAL approximations applied by rule, not measured finishes. The model was compared with the package by four dimensions and by eye against two package renders, not part by part. The height with the lift down is 1251.63 mm in the model against 1252.0 mm in the package, and the STEP file gave 3527 solids against 3526 stated.
- The case carrier of scene B is a concept: it is not designed, and there is no load or stability check. The same holds for the riser frames under the totes. No drawing, load case or decision stands behind them.
- The pages of botshare.ai could not be read from the build environment (network policy). All on-screen texts are the ones given in the task, word for word; they were not compared with the website.
- The review was done by the AI tool and by independent AI reviewer runs on sampled frames (one frame per second and every on-screen text). Passes 1 to 7 did not report the hands and products that passed through products and shelf boards; the owner of the repository saw them when watching the first renders, and that is the only viewing by a person so far. No person has watched the renders made after the corrections (scenes A and C of pass 8, scene B of pass 9 and the combined video). The review loop did not end with a full pass that finds nothing, as the task asks: the last full pass on all three scenes (pass 7) still listed 3 medium and 18 low items. Two were fixed, the others are accepted with a stated reason in `checks/review-pass.md`. Pass 8 looked at the new renders of scenes A and C only: 249 frames, three reviewer runs per scene, 0 high, 0 medium and 13 low items, each accepted with a reason or stated as not fixed; no visible intersection was reported, and the reviewers note that contacts of a few millimetres cannot be judged at the size of the grippers in the wide shots. Pass 9 looked at scene B only, twice. First render of the pass: 139 frames, three reviewer runs, 0 high, 1 medium (in the verify shot the arm of the robot hangs in front of a corner of the placed case; measured, camera kept) and 3 low; a remark of that pass led to the check of the roll cage walls and to a second render. Second render, the final one: 147 frames, three reviewer runs, 0 high, 0 medium and 3 low items, two accepted with a reason and one checked on the frame and found to be no defect; no visible intersection was reported, and the reviewers note that contacts of a centimetre or two cannot be judged at full-frame size. The combined video was built again from the same frames and checked with ffprobe only.
- Still pictures: no person has looked at the 21 pictures in `media/grocery/stills/`. AI reviewer runs looked at them at full size; contacts of a few millimetres cannot be judged in a picture. The checks cover the video frames that the pictures show, not the pictures themselves, and a free camera can show a place that no check and no video shot covers.
- Real GPU playback: all frames were rendered with software WebGL in a headless browser. The page scenes were not run on a real GPU, and the MP4 files were checked with ffprobe only, not played in browsers or on phones. No page of the site embeds them.
- Cycle times: the motion is illustrative, not a timing simulation. Speeds and pauses are assumptions for a readable video; nothing in the videos is a cycle time.
- The vertical 1080 x 1350 versions (stretch item) were not made.
- The commits are signed off with the git identity of the AI session. The human contributor has to confirm the DCO and contributor agreement statements.

## AI disclosure

Everything in this folder and in the pull request was produced by Claude Code (Anthropic) in one cloud session on the
instruction of the repository owner: scene and engine code, the STEP to GLB conversion, frames, videos, posters, checks and
texts. The review pass at full size was done by separate AI reviewer runs that had not seen the scene code. The owner of the
repository watched the first renders and reported the intersections that review passes 8 and 9 deal with. No person has reviewed
the code or the evidence, and no person has watched the renders made after that report.
