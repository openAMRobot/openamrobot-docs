# On/off switch on the rear panel (8 Dec 2026)

Owner statement of 8 Dec 2026: the robot has an on/off switch at the horizontal centre of the rear panel. The exploded
view did not show it, and its opening was drawn off-centre. Every picture here is a render of the roadmap model, a
simulation visualization; none is a photograph of a robot.

Frame of all numbers: x forward, y to the robot's left, z up from the floor, millimetres.

## 1. Measured in the full-robot CAD of 6 Dec 2026

Rear panel `MMP_rear_panel_revH` (sheet 2 mm, outer face x -390, flat field 376.0 x 156.2 centred on y 0):

| Opening | Shape and size | Centre y | Centre z | Body in or behind it |
|---|---|---|---|---|
| On/off switch | round, 57.0 | +26.0 | 167.1 | `Single Circuit ON-OFF with Locking Key-6004` (in `Rear panel group`) |
| Charge connector | rectangle 50.0 x 31.0 | +100.0 | 150.0 | `Anderson SB50`, 51 x 38 x 16, centre z 147.4 |
| Rear ToF sensor | slot 40.0 x 23.1 | 0.0 | 91.4 | rear insert opening 35.6 x 20.1 |
| Ultrasonic sensors (2) | round, 29.5 | +130.0, -130.0 | 91.4 | `XL-MaxSonar-EZ`, centre z 90.5 |
| Light holes (6) | round, 12.0 | +109, +130, +151 and mirrored | 193.6 | two `3 LED RGB Module` |

Also on the panel: M4 screws at y 0, 90 and 180 (z 54.5), 205 (z 55.7 and 209.7) and 180 (z 210.5), each mirrored; a
sticker "Switch off before charging", 60 x 15, on the outer face at y 70 to 130, z 112 to 127.

Switch body: x -414 to -338, y -8 to +60, z 133.1 to 201.1 (76 x 68 x 68). Axis at y +26.0, z 167.1. A 68 x 68 body
behind the rear insert, a 51 mm collar through the insert and the panel, a 49 mm knob with its grip 24 mm proud of the
panel. The rear insert `SNS-R01_rear_panel_insert_revL` has the same 57 mm opening at y +26.0 and four screw bosses
(12 mm, pilot 5.6 mm) on a 55 x 55 pattern around it.

So in the CAD the switch and its opening are 26.0 mm to the left of the centre line, not at the centre.

## 2. The viewer before this change

- GLB node `rear_panel`: the same mesh as the CAD body (1,676 triangles, the openings of the table). Switch opening at
  y +26.0, z 167.1. No left-right mirror, no decimation damage, no older panel revision.
- Component `rz_disc` (BOM 7.17-F PWR-004, lockable battery disconnect QS1): a translucent box 64 x 67 x 67 at
  x -370 to -306, y -89.5 to -22.5, z 158 to 225. That is inside the base, behind closed sheet, 56 mm to the right of
  the centre line: the place of the rear power layout of 2 Nov 2026, which is older than panel rev H.
- Result: an empty opening 26 mm left of the centre and no switch in sight.

## 3. What is drawn now

- The switch is the BOM 7.17-F row PWR-004 (battery disconnect, lockable, key lock in OFF). The BOM has no other row
  for switching the robot on and off, and the CAD body carries the type number of that row. It is not an E-stop
  (SAF-001) and not RESET (SAF-005).
- `rz_disc`: simplified envelope with the CAD dimensions (body box 41 x 68 x 68, collar 51, knob 49, grip bar), at
  y 0, z 167.1, x -414 to -338. Supplier geometry is not published.
- GLB nodes `rear_panel` and `tof_mount_rear` (centre region of the rear insert): rebuilt from the CAD bodies with the
  57 mm opening and the four bosses moved 26.0 mm to the centre line (`build/solids.py`, `build/build_glb_rs.py`:
  boolean operations on the bodies, then the tessellation of the import at 0.6 mm). Volumes unchanged (panel
  148,238.1 mm3, insert 496,079.8 mm3). Node ids and materials kept; `extras.moved` records the shift. The other 45 nodes
  are byte-identical (`node_hashes.json`). GLB 810,272 to 810,988 bytes.
- Cable CBL-P02 (main fuse to the switch) ends at the back of the switch: 205 mm with one 45 degree transition
  (was 150 mm straight); tie T004 moved with it. Edited by hand; the generators were not rerun.
- The rear decal of the robot page is 150 x 19 mm on the free field right of the switch (y -185 to -35, z 140.5 to
  159.5). Before, it was 340 mm wide and lay across the charge and switch openings. Checked by its plane coordinates
  (`build/probe_decal.js`), not by a render of that page.
- `conflicts.yaml`: row "On/off switch position on the rear panel" (CAD 26.0 mm left, statement: centre; the CAD is to follow).

## 4. Other rear panel fittings, CAD against viewer (not changed)

| Fitting | CAD of 6 Dec 2026 | Viewer |
|---|---|---|
| Charge connector (`rz_sb50`) | body 51 x 38 x 16 at y 81 to 119, z 139.4 to 155.4 | box 40 x 50 x 38 at y 75 to 125, z 131 to 169: same opening, catalogue outline larger than the CAD body |
| Rear ultrasonic sensors | bodies at y 119 to 141, z 80.6 to 100.5 | earlier outline at y 112.6 to 147.3, z 74 to 108.8: same centres |
| Rear ToF sensor | opening centre y 0, z 91.4 | envelope y -17.5 to 17.5, z 81.8 to 106, front 11.7 mm proud of the panel |
| Light modules behind the six holes | two modules | not drawn (holes only) |
| Sticker next to the charge connector | 60 x 15 | not drawn |

## 5. Pictures (1280 x 720, exploded page render mode; `build/probe_rear.js`)

`before_rear_assembled.jpg`, `before_rear34_assembled.jpg`, `before_rear_exploded.jpg`, `before_rear34_exploded.jpg`:
the tree before the change. `after_*.jpg`: the same four views after it. Stills 02 to 08 and `model/exploded-static.png`
were rendered again with the job of `evidence/2026-12-07-roadmap-refresh/render/`; a new render of still 01 is identical
to its file. The tour videos were not rendered again and predate the switch.

## 6. Not regenerated

`mass_export.yaml`, `geometry_issues.csv` (GI-124, GI-165, GI-178), the layout STEP, the design-intent files and the
generator code (`rear_power.py`, `harness.py`) still carry the earlier switch position. `parts.yaml` and `link_map.yaml`
were edited to the new position; `build.py` was not rerun.
