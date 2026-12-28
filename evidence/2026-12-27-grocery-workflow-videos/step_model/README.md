# STEP to GLB: the robot model of the video scenes

Input (read only): `openAMRobot/openamr-platform-hw`, branch `hw/rev4.6-issue6`, commit `da6e9a1c843e06b7111940610bf7c381933be1f8`,
`mechanical/cad/OpenAMRobot_2.0_rev4.6/01_Full_assembly/MMP_00_00_00_000_full_assembly_rev24_A1.step.zip`
(SHA-256 `e8c3fef35090167647f5086fada917490ee5107db4291acdd139a771c2c9acf4`), with `STEP_contents_A1.csv` for the body names and
colour classes. Output: `docs/assets/roadmap/model/oamr2_rev46_issue6_A1.glb`.

| Step | Script | What it does |
|---|---|---|
| 1 | `tess.py` | Reads the STEP with its assembly tree, names and colours and tessellates every solid (3527 leaf instances; log in `tess.log`). |
| 2 | `prep.py` | Selects the bodies by name and assembly (the OpenArm arms, fasteners, cables and harness segments go), assigns each body to a rigid group and writes the input of the visibility render. |
| 3 | `vis.html`, `run_vis.js` | Visibility render in the headless browser: every remaining body is drawn in its own colour from 386 directions with cover and side panels fitted, at 1.21 pixels per millimetre; `res.json` holds the largest number of pixels each body shows. |
| 4 | `build_glb.py` | Keeps the bodies seen with at least 12 pixels (337) and simplifies their meshes to a triangle budget that follows the visible size of each body: five times finer on the parts seen in close shots (cameras, emergency stops, buttons, front and rear panel parts, LiDAR, cover, side panels, head camera yoke), three times on the lift and the head. Sets the colours by material class (RAL 9006 satin, RAL 9005, RAL 2004) and writes one GLB with the groups `base`, `wheel_left`, `wheel_right`, `lift_stage`, `head` and `chain_link`. |

Result: 533,488 triangles as rendered (498,804 indexed), 15,756,928 bytes. The orange chest logo is not stored in the GLB: the page draws it from `model/logo` at the place given in `placement.json` (`model/grocery.js`). `build2.log` is the log of the final build,
`oamr2_rev46_issue6_A1_report.json` lists every kept body with its group, material and triangle count. The checks are in
`../checks/model-check.md`.

Python packages used for the conversion, installed in a virtual environment of the build session only (nothing was added to a
manifest of this repository): cadquery-ocp 8.0.1.2.0 (Open CASCADE bindings, Apache-2.0 and LGPL-2.1-only with the OCCT
exception), numpy 2.5.5 (BSD-3-Clause), trimesh 5.2.6 (MIT), fast-simplification 0.2.0 (MIT), scipy 1.18.1 (BSD-3-Clause),
pillow 13.0.0 (MIT-CMU). The GLB derives from the project assembly STEP, which includes purchased-component geometry. The retained-body report lists body names, but it does not establish redistribution permission. Before publication, map the retained bought-part bodies to their sources and document redistribution permission under [Platform HW #55](https://github.com/openAMRobot/openamr-platform-hw/issues/55) and [#56](https://github.com/openAMRobot/openamr-platform-hw/pull/56), or replace those shapes with cleared geometry. This requirement also applies to the derived GLB.
