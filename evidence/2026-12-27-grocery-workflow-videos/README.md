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
| Expected outcome | Four MP4 files and their posters in `docs/assets/roadmap/media/grocery/`, the video scenes and the STEP-based robot model behind a URL parameter of `robot.html`, this evidence folder, a section in `STATE.md`, a draft pull request against `roadmap/hw-rev4.6-issue6` |
| Not touched | Safety logic, wiring, firmware, hardware documents, licence files, dependency manifests, the public page model and the defaults and controls of `robot.html` |

The same block (repository, branch, parent SHA, expected outcome) was printed before every commit of the branch.

## Result

| File in `docs/assets/roadmap/media/grocery/` | Content | Frames | Duration | Size (bytes) | Limit |
|---|---|---|---|---|---|
| `grocery-01-hub-replenish-and-pick.mp4` | Scene A, compact fulfilment hub | 1437 | 59.88 s | 19,105,359 | 20 MB |
| `grocery-02-store-case-exchange.mp4` | Scene B, shelf-ready case exchange | 1395 | 58.12 s | 19,083,486 | 20 MB |
| `grocery-03-store-morning-readiness.mp4` | Scene C, morning readiness item by item | 1242 | 51.75 s | 18,929,508 | 20 MB |
| `grocery-00-three-workflows.mp4` | Opening card, scenes A, B and C without their roadmap cards, roadmap card, end card | 4098 | 170.75 s | 57,020,701 | 60 MB |

All four: H.264, yuv420p, 1920 x 1080, 24 fps, no audio (ffprobe output in `checks/ffprobe.txt`). One poster PNG per video in the
same folder (grocery-01-hub-replenish-and-pick-poster.png 540,765 bytes; grocery-02-store-case-exchange-poster.png 515,263 bytes; grocery-03-store-morning-readiness-poster.png 520,709 bytes; grocery-00-three-workflows-poster.png 607,024 bytes; limit 1 MB each).

## What is where

| Path | Content |
|---|---|
| `docs/assets/roadmap/model/grocery.js` | Video engine: time line, base paths, lift, arm motion with the page kinematics, objects, shots, overlays, cards, collision check |
| `docs/assets/roadmap/model/grocery_scenes.js` | Site kit (shelves, products, totes, risers, figures, roll cage, bench) and the two-arm skills |
| `docs/assets/roadmap/model/grocery_scene_a.js`, `_b.js`, `_c.js` | The three scenes |
| `docs/assets/roadmap/model/grocery_ik_a.bin`, `_b.bin`, `_c.bin` | Recorded solutions of the arm kinematics per scene, so that every render worker draws the same motion |
| `docs/assets/roadmap/model/oamr2_rev46_issue6_A1.glb` | Robot model built from the STEP file (video scenes only) |
| `storyboard/` | Shot list per scene and one still per shot at 1280 x 720. Made before the first full render of each scene and made again for the final state after the review fixes |
| `checks/` | Model check, collision check on every 10th frame, turn check, carrier check, review checklist, review pass with the defect lists (`review-pass.md`), ffprobe output |
| `reach/` | Reach studies with the page kinematics for the frontal working pose, the totes and the case carrier |
| `step_model/` | STEP to GLB scripts, logs and report |
| `tools/` | Headless browser helpers used for the stills and checks |

The scenes load only with the URL parameter `grocery` of `robot.html`
(`robot.html?render=1&grocery=A`, `B`, `C`; `X` draws the cards of the combined video, `M` the model for the model check;
`model=page` selects the page model instead of the STEP-based one). Without the parameter the page is unchanged.

## How the videos were rendered

```
(cd docs/assets/roadmap && python3 -m http.server 8765) &
node scripts/render_store.js 1920 1080 docs/assets/roadmap/media/grocery/grocery-01-hub-replenish-and-pick.mp4 \
  --fps 24 --workers 3 --frames-dir <frames>/a --target-bytes 19400000 --preset slow --query "grocery=A"
node scripts/render_store.js 1920 1080 docs/assets/roadmap/media/grocery/grocery-02-store-case-exchange.mp4 \
  --fps 24 --workers 3 --frames-dir <frames>/b --target-bytes 19400000 --preset slow --query "grocery=B"
node scripts/render_store.js 1920 1080 docs/assets/roadmap/media/grocery/grocery-03-store-morning-readiness.mp4 \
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
| A | 1437 | 1657 s | 1602 s for the frames, 70 s for the two-pass encode | 3 | full |
| B | 1395 | 1310 s | 1254 s for the frames, 70 s for the two-pass encode | 3 | full |
| C | 1242 | 1989 s | 1740 s for the frames, 70 s for the two-pass encode | 3 | full |

The first full renders of the three scenes together took 4956 s, well inside the 5 hours of the plan; the light look was not
needed. Between the first and the final full render the scenes were rendered again after review passes 1 to 3 (frames only, from the render logs: scene A 1338 s and 1542 s, scene B 786 s and 1319 s, scene C 1734 s). After passes 4 and 5 only the affected frame ranges were rendered again and each changed scene was encoded again from its frame folder: scene A frames 1180 to 1436 twice (217 s and 221 s), scene B frames 552 to 699 twice (149 s and 162 s), scene C frames 130 to 227 (140 s), 930 to 1145 (328 s) and 930 to 1025 (152 s).

Combined video (no scene rendered a second time):

```
bash evidence/2026-12-27-grocery-workflow-videos/tools/combine.sh <frames> docs/assets/roadmap/media/grocery/grocery-00-three-workflows.mp4
# <frames>/x: frames 0 to 311 of "grocery=X" (opening card 72, roadmap card 120, end card 120 frames)
# final build: 4098 frames, 170.75 s, two-pass at 2670 kbit/s, preset slow, 57,020,701 bytes, 207 s (two earlier builds, before the last partial re-renders of the scenes, took 455 s with a cold disk cache and 209 s)
```

## Checks

| Check | Result |
|---|---|
| STEP archive SHA-256 | PASS, equal to the stated value |
| Robot model against the package values and the two package renders | PASS with notes, `checks/model-check.md` |
| Engine errors (reach, straight approach, carried objects, grip width at most 88 mm) | 0 in all three scenes; recorded arm solutions replayed without a new solution (A 3452, B 285, C 2325) |
| Collision check on every 10th frame | A: 130 frames, 3 hits, all of them the intended hook of the left jaws on the rim of the stock tote (frames 260 to 280, up to 6.3 mm). B: 125 frames, 0 hits. C: 110 frames, 0 hits. `checks/scene-a-collision.json`, `-b-`, `-c-` |
| Turn on the spot with arms and load | PASS: 18 turns, swept radius at most 0.622 m, smallest margin 0.128 m in the 1.50 m aisle, `checks/turn-check.md` |
| Base and staff clearance, every 0.1 s of simulation time | PASS: the outline of the base touches no floor obstacle; staff figure never nearer to the outline of the base than 1.31 m (A), 1.62 m (B), 2.76 m (C), `checks/clearance.json` |
| Arms against the packing bench of scene A (legs, lower shelf, cardboard stack), every frame | PASS after the fix of review pass 4: no contact in 1293 frames; before it the right gripper cut 15 mm into a bench leg in frames 1290 to 1340, `checks/scene-a-bench.json` |
| Case carrier of scene B | PASS: 120 mm channel, arm at least 74 mm from the neighbouring case or tray, `checks/scene-b-carrier.json` |
| Video format, duration and size | PASS, `checks/ffprobe.txt` |
| Review pass, one frame per second and every on-screen text at full size | Seven passes, see `checks/review-pass.md`. Passes 1 to 3 led to re-renders of changed shots and of whole scenes. Pass 4 (full, 259 frames, two reviewers per scene): 1 high, 3 medium, 18 low; fixed or accepted with a reason, the affected frame ranges rendered again. Passes 5 and 6: one reviewer per re-rendered range. Pass 7 (second full pass, 259 frames): 0 high, 3 medium, 18 low; the two findings on the tray shot of scene B were fixed, the others accepted with reasons. NOT reached: a full pass that finds nothing, which the task asks for. The loop stopped at the time limit. The last change (the tray shot of scene B, frames 552 to 699) was looked at once more by one reviewer run: 0 high, 0 medium, 2 low, both accepted. |
| `python3 scripts/check_roadmap.py` | PASS: "Roadmap check passed: 6 pages, snapshot 27 Dec 2026", exit 0 |
| Other repository checks | `bash scripts/check_docs.sh`: PASS, 0 warnings. `python3 -m unittest discover -s scripts/tests`: 177 tests, OK. `python3 -m unittest discover -s tests`: 15 tests, OK. `python -m unittest discover -s tools/docs_mcp/tests`: 13 tests, OK. Tracked JSON and XML: 52 and 1 files parse. No merge markers, governance files present. Organisation checks on the changed files: decisions of record 0 findings, public extract 0 findings, pull request evidence check PASS (exit 0) with four informational questions on Decisions impact, answered there. `mkdocs build --strict`: BLOCKED here, not PASS (the social card plugin downloads a font from a host that the network policy of the build environment does not allow); with the `social` plugin line removed in a temporary copy of `mkdocs.yml` the strict build passes (exit 0). Workflow policy check: 8 findings (actions not pinned to a commit), the same 8 on the base commit; this pull request changes no workflow. Roadmap model parity (`parity.py --ci`): exit 0, warnings only, files not touched here. The link check of CI (lychee) was not run locally |

Collision check, note: the task asks for every 10th frame; the JSON files hold that run. A second run on every frame of the
final scenes found no contact in scenes B and C (1251 and 1098 frames). In scene A it found the intended rim contact (frames
255 to 284) and two short contacts of the right gripper with the front edge of a shelf board at 0.86 m while the arm swings in
or out: frames 698 to 699 (jaws, 14 mm) and frames 912 to 918 (gripper body up to 35 mm for 5 frames, jaws 14 mm).
Looked at on the final frames at full size: in frames 698 to 699 (wide shot) and 912 to 918 (view from above) no intersection can be
made out, the gripper covers the edge of the board from the side of the camera. The two contacts are stated here and not fixed:
removing them needs new arm solutions for two reaches.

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
  channel, 520 mm over both cases, case fronts 64 mm past the front edge of the cover.
- Speed factors of the corner caption: A 1x, 3.5x, 4.5x, 3x, 1.5x, 3x, 1.9x, 3x, 7.4x, 2.5x; B 2.5x, 1x, 2.4x, 4.4x, 5.7x, 7.1x, 6x, 2x, 4.6x, 4.2x, 2.2x, 1.4x; C 1.2x, 1.9x, 5x, 4.4x, 5.3x, 1.9x, 1.7x, 2.9x, 1x; cards 1x.

## Simplified against the task description

- All scenes: the riser frame under each tote is a concept part (120 mm high, legs on the flat part of the cover, the tote overhangs on rails). The tote walls are inside the outline of the base (286 mm from the centre line against a half width of 291.2 mm); the rim lip of the tote model ends at 294 mm, 2.8 mm outside on each side. The finger opening is drawn from the measured tip gap of the page arm model (144 mm fully open); grasp force and friction are not modelled. Products are taken with the finger tips at their top edge: in a tote only the top of a product is free, and in a handover the second arm takes the product at its body. Each site has one charging dock with power as a background prop; the robot does not dock in the videos. A packing bench stands only in the hub (scene A). Detection frames come from scene ground truth: the outline of the whole object, also where the robot's own body hides part of it, drawn only while at least 35 % of the frame is in the head camera view. Motion speeds are assumptions for a readable video; the caption gives the speed factor of every shot and no cycle time is shown. The staff figures are simple mannequins without faces and with two-part arms; with the hands held close to the chest the forearms can point up for a few frames.
- Scene A: the totes stay on the robot at the bench (the robot stops with the front of its base 0.21 m from the bench edge); the picker's items join them there as two bags that the picker sets on the bench top. The prepared stock tote stands in the reserve rack on a board at riser height, so the left arm alone draws it level onto its riser (the jaws hook the rim at about 0.62 m). The order panel shows the split of Order A; Order B appears as its tick line at the bench. The picker and the trolley enter with part 2 (11:00). Between the two parts the robot is set back to the start of the aisle (cut, the time overlay changes).
- Scene B: "support from below" is not modelled, both grippers hold the case and the tray at the side walls. The carrier plate is 59 mm above the cover (see the carrier values). The team's staging in step 1 is shown as one case set on the roll cage. The robot backs off 0.2 m to verify. The full-screen head camera shot is the tray drop into the collection container. The staff figure takes the damaged case from the roll cage and carries it to the back room door; that walk happens during the head camera shot and is not shown. After the drop the robot returns to the head of the aisle (final shot). Steps 1 and 2 share one establishing camera move and step 7 runs into step 8 in one camera move, so the scene has nine cuts. The tray pull of step 5 is shown with a slow quarter orbit of the camera, from the side (the reach into the shelf) to above and behind the robot (both arms and both grippers on the tray); the grasp inside the shelf bay is seen with both grippers only in the head camera inset. Reduced lights: every second ceiling lamp is off and the exposure is lower than in the other scenes; the picture is kept bright enough to read the dark parts of the robot. With a case on the carrier the forearms cannot lie forward over the cover, so the robot drives with its arms held at its sides.
- Scene C: two facings are restored per shelf (cartons, then PET bottles), and at the third shelf the robot corrects one misplaced can and reports the stockout, so the left arm does not work at that shelf. The crooked bottle leans 6.4 degrees. After a placement the right arm moves back so that the head camera can check the facing. The staff figure works at the end of the aisle in the opening shot, leaves while the robot works and does not come back. The staff handheld is an overlay card. The clock stays at 06:15 until the final pan (06:55), so no cycle time can be read from it.

## Not verified

- Physical robot behaviour: nothing was tested on hardware. Reach, working pose and collisions come from the kinematics of the page arm model and a sphere and box collision model. There are no dynamics, payload, grasp force or stability calculations behind the motions.
- The collision check covers arms, grippers and carried products against shelves, totes, risers, carrier and the robot. Fingers against neighbouring products on a shelf are not in the model. A run on every frame found two short contacts of the right gripper with the front edge of a shelf board in scene A (2 and 7 frames, up to 35 mm). They cannot be made out in the frames and are not fixed; the evidence README lists them.
- Camera views and detections: the head camera view is rendered from the head camera position of the model, not taken from a camera. Detection frames come from scene ground truth, not from a perception stack.
- Differences between the video model and the rev 4.6 issue 6 STEP: the arms are the articulated OpenArm model of the page, placed at the STEP arm mounts, not the arm bodies of the STEP file; 337 of 2420 tessellated solids are kept (fasteners, cables, harness segments and bodies hidden inside the closed base are dropped); the lift stage and the head move as rigid groups; colours are RAL approximations applied by rule, not measured finishes. The model was compared with the package by four dimensions and by eye against two package renders, not part by part. The height with the lift down is 1251.63 mm in the model against 1252.0 mm in the package, and the STEP file gave 3527 solids against 3526 stated.
- The case carrier of scene B is a concept: it is not designed, and there is no load or stability check. The same holds for the riser frames under the totes. No drawing, load case or decision stands behind them.
- The pages of botshare.ai could not be read from the build environment (network policy). All on-screen texts are the ones given in the task, word for word; they were not compared with the website.
- The review was done by the AI tool and by independent AI reviewer runs on sampled frames (one frame per second and every on-screen text). No person has watched the videos. The review loop did not end with a full pass that finds nothing, as the task asks: the last full pass (pass 7) still listed 3 medium and 18 low items. Two were fixed, the others are accepted with a stated reason in `checks/review-pass.md`; the loop stopped at the time limit. The last change (the tray shot of scene B, frames 552 to 699) was looked at once more by one reviewer run: 0 high, 0 medium, 2 low, both accepted.
- Real GPU playback: all frames were rendered with software WebGL in a headless browser. The page scenes were not run on a real GPU, and the MP4 files were checked with ffprobe only, not played in browsers or on phones. No page of the site embeds them.
- Cycle times: the motion is illustrative, not a timing simulation. Speeds and pauses are assumptions for a readable video; nothing in the videos is a cycle time.
- The vertical 1080 x 1350 versions (stretch item) were not made.
- The commits are signed off with the git identity of the AI session. The human contributor has to confirm the DCO and contributor agreement statements.

## AI disclosure

Everything in this folder and in the pull request was produced by Claude Code (Anthropic) in one cloud session on the
instruction of the repository owner: scene and engine code, the STEP to GLB conversion, frames, videos, posters, checks and
texts. The review pass at full size was done by separate AI reviewer runs that had not seen the scene code. No human has
reviewed the result yet.
