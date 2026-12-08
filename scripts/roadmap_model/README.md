# Roadmap model builder

Builds the placement data of the OpenAMRobot 2.0 roadmap model (`docs/assets/roadmap/model/`) from its sources,
so that the weekly update is a rerun plus edits to the tables here.

Frame: `base_footprint` (floor under the drive-axle midpoint, x forward, y left, z up, REP 103/105).
`frames.bl_to_bf` is the only conversion (base_link = base_footprint + 0.098 m); the three.js scene uses the same axes.

| File | Role |
|---|---|
| `facts.yaml` | Facts of record of the snapshot (documents in force, heights, zones) |
| `parts.yaml` | Parts table: front bay and rear zone parts (packed), fixed parts with their position source |
| `bom_map.yaml` | BOM line to model coverage (class, geometry and position source, mass); since 7 Dec 2026 the lines of BOM 7.17-F |
| `conflicts.yaml` | Conflicts between sources (hardware page) |
| `bom_procurement_2026_12_07.py` | Imports the procurement BOM of 7 Dec 2026 (a purchasing list of the electrical owner, tabs Option A and Option B, no row ids) into the hardware page: the change table against BOM 7.17-F and the two procurement lists, kept apart. Strict header check, index and option flag checks, the commercial evidence column is never read, public text cleaning. Tests: `scripts/tests/test_bom_procurement_2026_12_07.py`. The workbook is not in this repository |
| `bom717f.py` | Imports BOM 7.17-F (design issue of 3 Dec 2026, Option A and Option B flags; since 8 Dec 2026 the row and drawing record next to the procurement BOM) into the hardware page PARTS list, built like `bom715.py`: strict header and id checks, public status cleaning, report of added, changed and removed records. The workbook is not in this repository |
| `bom714.py`, `bom715.py` | The importers of BOM Issue 7.14 and 7.15 (history; `bom717f.py` reuses their helpers) |
| `build.py` | Writes `placement.json`, `exploded.json` entries, `bom_coverage.csv`, `fastener_schedule.csv`, `cable_list.csv`, `assembly_sequence.csv`, `source_snapshot.json` |
| `scene_dump.js` | Dumps the page scene (Playwright) for the self-check |
| `analyse.py` | Geometry and hardware analysis, writes `geometry_issues.csv` and `analysis_summary.json` |
| `hardware_sections.py` | Writes the generated sections of `hardware.html` |
| `export_layout.py` | Writes `export/openamrobot2_layout.step` for SolidWorks |
| `front_bay.py` | Front bay options A (two-tier) and B (DIN parts in the side pockets) with the TZBOT receiver in place; fit numbers |
| `estop_positions.py` | Second E-stop positions P1 to P4 against the reach requirement (heights, arm sweep, reach study, ZED view) |
| `lift_plate_check.py` | Load check of the lift base plate on the centre-frame arch (bolts, rivet nuts, plate, arch top sheet, tilt) |
| `urdf_expand.py` | Expands the combined robot model (combined_robot.xacro) without ROS: pip xacro and a minimal ament index under `../ament` |
| `link_map.yaml`, `parity_dump.js`, `parity.py` | Roadmap vs combined model parity report (warn only, convergence phase 1) |
| `mass_export.py` | `mass_export.yaml`: masses, COM and box inertia per URDF link, for the platform-sw mass PR and mass_provenance.yaml |
| `harness.py` | Harness routing (called by `build.py`): named harnesses W01 to W09 on supported routes (5 mm voxel router with keep-outs, withdrawal paths and the bend radius per cable class), tie points, grommets, over-wheel guards, DP-LIFT, the lift energy chain over the stroke; writes `harness_routes.json` (checked by `scripts/check_roadmap.py`) and `harness_cad_changes.csv` (mounting points and parts for CAD). Routes are reused while their inputs are unchanged (`input_hash`); a full reroute takes about 15 minutes |
| `shots.js` | Screenshots of the shared model for the visual review |
| `harness_shots.js` | Screenshots of the harness routes, tie points and the energy chain at L1000, L1175 and L1350 |
| `design_intent/` | Parametric CadQuery scripts of the design-intent parts (`run_all.py`) |

Goal of the roadmap model: the roadmap becomes a renderer of the expanded combined_robot.xacro (openamr-upperbody-sw) at a pinned
commit, with no hand-typed dimensions in model.js. One geometry, two presentations. URDF only: physics, inertials, collisions,
ros2_control, MoveIt, Gazebo. Roadmap only: finishes, labels, exploded offsets, BOM classes, harness, fasteners, design-intent parts;
a roadmap-only part always attaches to a URDF link with an offset. Phases: 1) warn-only parity report; 2) URDF-to-GLB renderer plus
an overlay file keyed by URDF link name; 3) parity fails CI above 0.5 mm and the frozen fixture in upperbody-sw is removed; 4) the
combined model feeds the lift joint, limits, mass, COM, collision reports and MoveIt trajectories into the roadmap, and the roadmap
feeds BOM masses, visual-only detail links and confirmed design-intent datums back.

Dependencies: Python 3 with numpy, scipy, pyyaml, trimesh (with rtree), cadquery and build123d (if they conflict over OCP, keep the OCP
version cadquery needs), xacro (pip); Node with Playwright and Chromium for the scene dumps, the screenshots and the sync audit.

Sources are read from `../src` (clones of the openAMRobot repositories at the snapshot; override with `OAMR_SRC`):
`openamr-upperbody-sw` (datums.yaml), `openamr-platform-sw` (sensor_frames.yaml). Run everything with `./run_all.sh`.
Catalogue outlines marked "verify" in `parts.yaml` are not in the repositories and must be checked before CAD.

State of the generated files on 7 Dec 2026 (see STATE.md, "Roadmap refresh of 7 December 2026"): `build.py`, `analyse.py`, `parity.py`,
`hardware_sections.py` and the sync audit were rerun on the model without the parts that BOM 7.17-F no longer fits. Harness routes of
unchanged cables are reused from the 9 Nov 2026 cache (a full reroute did not finish in the build environment; `harness_routes.json`
keeps its earlier `input_hash`, so a plain `build.py` run reroutes everything). Not rerun: `design_intent/run_all.py` and
`export_layout.py` (CadQuery), so `export/openamrobot2_layout.step` and the design-intent files are those of 9 Nov 2026, and
`mass_export.py`, so `mass_export.yaml` is the export of 9 Nov 2026. `base_glb.js` is built from the full-robot CAD of 6 Dec 2026
with the scripts kept in `evidence/2026-12-07-roadmap-refresh/cad_import/` (the STEP file is not in this repository).
