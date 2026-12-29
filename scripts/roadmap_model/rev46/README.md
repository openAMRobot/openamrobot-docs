# Hardware rev 4.6 issue 7 of 28 Dec 2026: input of the roadmap model

This folder holds the data that the roadmap model reads from the public extract of the OpenAMRobot 2.0 hardware package
rev 4.6 issue 7 of 28 Dec 2026. The package files are in openamr-platform-hw, folder `mechanical/cad/OpenAMRobot_2.0_rev4.6`. `SOURCE.txt` names
every file that was read, with its SHA-256. `rev46_pack.py` writes this folder; never edit it by hand.

Status of everything here: CAD and documents. Nothing was cut, printed, built, wired, powered or measured by the design team.

## Configurations

- **A1 (standard, the default in every view).**
- **B1: Jetson AGX Thor compute.** The Thor option kit (rear I/O panel and antennas) is a separate option on B1.
- Never both in one robot, view, table row or mass total. The model keys are `A` (A1) and `B` (B1).

## Contents

| Folder | What | Read by |
|---|---|---|
| `cad/` | every body of the full assembly with its box, class and CAD colour (`bodies_A1.csv`, `bodies_B1.csv`); the bodies of the Thor option kit from its own STEP (`bodies_kit_B1.csv`, a proposal on HOLD); frames of the LiDAR, the IMU and the compute; body counts per class | `rev46.py` |
| `harness/` | cable lists and harness segment boxes per configuration, PRELIMINARY (not confirmed by the electrical lead). Column `route_and_loops_mm_without_end_allowance`: Route length with service loops from the PRELIMINARY cable route list, without the end allowances for stripping and terminals. It is not a cut length. The PRELIMINARY cut lengths stand in the wire list of the hardware package; no cable is released for cutting | `harness.py`, `rev46.py` |
| `assembly/` | fastener schedule per configuration (BOM sheet Fasteners) | `rev46.py` |
| `bom/` | sheet metal parts, printed parts, plates and profile of the mechanical BOM: part number, name, revision, quantity, state (from the revision table). No prices | `rev46.py`, `rev46_pages.py` |
| `release/` | revision table of the package: part, revision, state (released, preliminary, hold) | `rev46_pages.py` |
| `logo/` | the Product Owner logo files (orange #FF9500) and their placement note | `rev46.py` |

Coordinates are in the ROS convention: x forward, y left, z up, metres, origin on the floor under the robot centre
(base_footprint). Boxes are axis-aligned body envelopes; sensor optical centres are not in the pack.

Body names are labels of the STEP model and are copied as they are. The names of the four carriers CBC-01 say that the board
holes are drilled at the measured positions. The papers of the package hold instead: CBC-01 is not printed before the
delivered board is measured; the design team then confirms the files or issues a new revision (OP-502). The release notes
DOC-002 list this, and the text in the name of the charge inlet label, as known deviations.

## How the model uses it

`run_all.sh` runs `build.py` (the earlier layout), then `rev46.py`, which replaces the base of the layout with the bodies of
this pack, writes the configuration split into `placement.json`, hides the base GLB nodes of removed or replaced parts and
rewrites `exploded.json`, `cable_list_rev46.csv`, `fastener_schedule.csv` and `rev46_summary.json`. `rev46.py --mass` writes
`rev46_mass.json` from `facts.yaml` (the package values, nothing is computed). `rev46_pages.py` writes the hardware sections
of the roadmap pages. The platform chassis stays one mesh (the base GLB).

## Update for a new package issue

1. Unpack the public extract of the package. Read the boxes of the Thor option kit with
   `python3 step_boxes.py <kit STEP> kit_boxes.csv` (needs the OCP module of the CAD environment), then run
   `python3 rev46_pack.py <package folder> --cables <cable route list CSV> --kit kit_boxes.csv --kit-step <kit STEP> --title "<issue and date>" --commit <full commit ID>`.
   The commit is the one of openamr-platform-hw that holds these files; `SOURCE.txt` names it.
2. Update the block `rev46` of `facts.yaml` (issue, date, status, open items, files).
3. Run `run_all.sh`, then render the stills (`evidence/2026-12-27-roadmap-hw-rev46/render/`) and run `rev46_pages.py` again.
