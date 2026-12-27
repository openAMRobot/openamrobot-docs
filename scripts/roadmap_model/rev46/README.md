# Hardware rev 4.6 issue 6 of 26 Dec 2026: input of the roadmap model

This folder holds the data that the roadmap model reads from the public extract of the OpenAMRobot 2.0 hardware package
rev 4.6 issue 6 of 26 Dec 2026. The package files are in openamr-platform-hw, folder `mechanical/cad/OpenAMRobot_2.0_rev4.6`. `SOURCE.txt` names
every file that was read, with its SHA-256. `rev46_pack.py` writes this folder; never edit it by hand.

Status of everything here: CAD and documents. Nothing is cut, printed, assembled, powered or measured.

## Configurations

- **A1 (standard, the default in every view).**
- **B1: Jetson AGX Thor compute.** The Thor option kit (rear I/O panel and antennas) is a separate option on B1.
- Never both in one robot, view, table row or mass total. The model keys are `A` (A1) and `B` (B1).

## Contents

| Folder | What | Read by |
|---|---|---|
| `cad/` | every body of the full assembly with its box, class and CAD colour (`bodies_A1.csv`, `bodies_B1.csv`); the bodies of the Thor option kit from its own STEP (`bodies_kit_B1.csv`, a proposal on HOLD); frames of the LiDAR, the IMU and the compute; body counts per class | `rev46.py` |
| `harness/` | cable lists and harness segment boxes per configuration, PRELIMINARY (not confirmed by the electrical lead) | `harness.py`, `rev46.py` |
| `assembly/` | fastener schedule per configuration (BOM sheet Fasteners) | `rev46.py` |
| `bom/` | sheet metal parts, printed parts, plates and profile of the mechanical BOM: part number, name, revision, quantity, state. No prices | `rev46.py`, `rev46_pages.py` |
| `release/` | revision table of the package: part, revision, state (released, preliminary, hold) | `rev46_pages.py` |
| `logo/` | the Product Owner logo files (orange #FF9500) and their placement note | `rev46.py` |

Coordinates are in the ROS convention: x forward, y left, z up, metres, origin on the floor under the robot centre
(base_footprint). Boxes are axis-aligned body envelopes; sensor optical centres are not in the pack.

## How the model uses it

`run_all.sh` runs `build.py` (the earlier layout), then `rev46.py`, which replaces the base of the layout with the bodies of
this pack, writes the configuration split into `placement.json`, hides the base GLB nodes of removed or replaced parts and
rewrites `exploded.json`, `cable_list_rev46.csv`, `fastener_schedule.csv` and `rev46_summary.json`. `rev46.py --mass` writes
`rev46_mass.json` from `facts.yaml` (the package values, nothing is computed). `rev46_pages.py` writes the hardware sections
of the roadmap pages. The platform chassis stays one mesh (the base GLB).

## Update for a new package issue

1. Unpack the public extract of the package. Read the boxes of the Thor option kit with
   `python3 step_boxes.py <kit STEP> kit_boxes.csv` (needs the OCP module of the CAD environment), then run
   `python3 rev46_pack.py <package folder> --cables <cable route list CSV> --kit kit_boxes.csv --kit-step <kit STEP> --title "<issue and date>"`.
2. Update the block `rev46` of `facts.yaml` (issue, date, status, open items, files).
3. Run `run_all.sh`, then render the stills (`evidence/2026-12-27-roadmap-hw-rev46/render/`) and run `rev46_pages.py` again.
