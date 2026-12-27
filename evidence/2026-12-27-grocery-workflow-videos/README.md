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

## What is where

| Path | Content |
|---|---|
| `docs/assets/roadmap/model/grocery.js` | Video engine: time line, base paths, lift, arm motion with the page kinematics, objects, shots, overlays, cards, collision check |
| `docs/assets/roadmap/model/grocery_scenes.js` | Site kit (shelves, products, totes, risers, figures, roll cage, bench) and the two-arm skills |
| `docs/assets/roadmap/model/grocery_scene_a.js`, `_b.js`, `_c.js` | The three scenes |
| `docs/assets/roadmap/model/grocery_ik_a.bin`, `_b.bin`, `_c.bin` | Recorded solutions of the arm kinematics per scene, so that every render worker draws the same motion |
| `docs/assets/roadmap/model/oamr2_rev46_issue6_A1.glb` | Robot model built from the STEP file (video scenes only) |
| `storyboard/` | Shot list per scene and one still per shot at 1280 x 720, made before the full render |
| `checks/` | Collision check on every 10th frame per scene, model check, review pass |
| `reach/` | Reach studies with the page kinematics for the frontal working pose, the totes and the case carrier |
| `step_model/` | STEP to GLB scripts, build log and report |
| `tools/` | Headless browser helpers used for the stills and checks |

The scenes load only with the URL parameter `grocery` of `robot.html`
(`robot.html?render=1&grocery=A`, `B`, `C`; `model=page` selects the page model instead of the STEP-based one).
Without the parameter the page is unchanged.

## Render command (scene A; B and C alike)

```
(cd docs/assets/roadmap && python3 -m http.server 8765) &
node scripts/render_store.js 1920 1080 docs/assets/roadmap/media/grocery/grocery-01-hub-replenish-and-pick.mp4 \
  --fps 24 --workers 3 --frames-dir <frames> --resume 1 --target-bytes 19000000 --query "grocery=A"
```

`scripts/render_store.js` is the existing renderer; the only change is the option `--query`, which appends URL
parameters. Rendering is deterministic per frame, runs in parallel workers and resumes from the frames folder.
