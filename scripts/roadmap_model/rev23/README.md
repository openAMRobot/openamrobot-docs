# Hardware rev23 issue 2: input of the roadmap model

This folder holds the parts of the OpenAMRobot 2.0 rev23 roadmap data pack (issue 2, 14 Dec 2026) that the roadmap model reads.
`SOURCE.txt` names the pack and the logo archive with their SHA-256. The full archives are in
`evidence/2026-12-14-roadmap-refresh-rev23/`.

Status of everything here: CAD and documents. Nothing is cut, printed, assembled, powered or measured.
The stop circuit is not approved by the electrical lead, so no powered work is allowed.

## Variants

- **A (standard, the default in every view):** Jetson Orin on the J401 carrier on cartridge ELP-L.
- **Option B:** Jetson AGX Thor Developer Kit with the DC-DC converter DDR-240B-24 on the lower panel LWP-01 under the bridge.
- Never both in one robot, view, table row or mass total.

## Contents

| Folder | What | Read by |
|---|---|---|
| `cad/` | every body with its box (`bodies_rev23_A.csv`, `_B.csv`); frames and the frames that moved since rev22 | `rev23.py` |
| `harness/` | cable lists and loom segments per variant, PRELIMINARY (rev22 cable numbers, not confirmed by the electrical lead) | `harness.py`, `rev23.py` |
| `assembly/` | the 31 steps of assembly guide rev 3.0 (step 9 option B only) and the fastener schedule per variant | `rev23.py` |
| `bom/` | sheet parts and printed parts of mechanical BOM rev 3.0 (masses used by `mass_ledger.yaml`) | `rev23.py --mass` |
| `electrical/` | drafts for the electrical lead: fuse schedule, power calculation, host interface map, BOM changes | `rev23_pages.py` |
| `notes/` | change note rev22 to rev23, traceability matrix (54 findings), calculations | `rev23_pages.py` |
| `logo/` | the Product Owner logo files (orange #FF9500) and their placement note | `rev23.py` |

Coordinates are in the ROS convention: x forward, y left, z up, metres, origin on the floor under the robot centre
(base_footprint). Boxes are axis-aligned body envelopes; sensor optical centres are not in the pack.

## How the model uses it

`run_all.sh` runs `build.py` (the earlier layout), then `rev23.py`, which replaces the base of the layout with the rev23 bodies,
writes the variant split into `placement.json`, hides the base GLB nodes of removed or replaced parts, rewrites
`exploded.json`, `assembly_sequence.csv`, `fastener_schedule.csv`, `cable_list_rev23.csv` and `rev23_summary.json`,
and repoints `bom_coverage.csv`. `rev23.py --mass` writes `rev23_mass.json`; `rev23_pages.py` writes the rev23 sections of the
roadmap pages. The platform chassis stays one mesh (the base GLB). Never edit the generated files by hand.
