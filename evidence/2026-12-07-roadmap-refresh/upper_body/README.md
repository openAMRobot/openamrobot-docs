# Upper body of the roadmap model, 7 Dec 2026

What this folder holds: four renders of the roadmap viewer (render mode of `exploded.html`, software rendering) after the upper body
was changed to follow the full-robot CAD of 6 Dec 2026 (owner decisions of 7 Dec 2026). They are simulation visualizations, not
evidence of a working robot.

| File | View | Lift |
|---|---|---|
| `viewer_front_three_quarter.jpg` | front three-quarter | retracted, arm axis 990 mm |
| `viewer_rear_three_quarter.jpg` | rear three-quarter | extended, arm axis 1340 mm |
| `viewer_side.jpg` | side | retracted |
| `viewer_lift_rear.jpg` | lift column from the rear | retracted |

Not made: a direct render of the CAD upper body beside these pictures. The tessellation cache of this run holds only the 24 own
designed part definitions that the viewer asset uses, not the whole upper body. The comparison below is therefore numeric for the
own designed parts and by eye for the rest.

Numeric: `model/upper_cad.json` is built from the CAD tessellation of these parts at their CAD positions (robot frame, mm, lift
retracted). Boxes read from the build:

| Part group | CAD parts | x | y | z |
|---|---|---|---|---|
| Adapter plate | MEC-004 rev G | -125 to 300 | -50 to 50 | 824 to 834 |
| Junction box | UPR-J01 tray rev D, lid rev F | -5 to 200 | -50 to 50 | 834 to 894 |
| Post duct | UPR-J04-1, -2, -3 rev A | 161 to 180 | -30 to 30 | 894 to 1174 |
| Screen pockets | UI-003-L/R rev E, UI-004-L/R rev C | 132.6 to 165 | -130.6 to 130.6 | 1047.4 to 1167 |
| Camera yoke, cradle, rear frame | ARM-011-1, -2, -3 rev D | 236 to 350.5 | -86 to 86 | 1174 to 1251.6 |
| Camera and light housing | ARM-012-1 rev C, ARM-012-2 rev B | 300 to 365.4 | -88.6 to 85.3 | 1008 to 1129.4 |
| Lift boxes and cable cover | MEC-024-A, MEC-024-B, MEC-025 | -210 to -54.6 | -53.9 to 53.9 | 295 to 699 |
| Chain supports | MEC-013-DC, MEC-013-FS, UPR-J02, UPR-J03-2 | -210 to -5 | -87 to 102.2 | 699 to 873.7 |

Seen in the pictures: the camera yoke on the top end of the post, the camera and light housing on its front face between the arms,
the screen pockets with the tablet envelope behind the post, the junction box with the red second E-stop on the adapter plate, the
plate with its rear extension and the chain bracket, the lift boxes on the rear face of the column.

Differences from the CAD, all intended or listed as open: the post is 60 x 60 mm (the CAD still shows 60 x 120 mm and is being
changed), so the post duct and the screen pockets stand 60 mm behind it; the arms are in a display pose (CAD: straight down); the
tablet and camera envelopes exist only in the viewer (the CAD has no such bodies); the head light is not drawn; the cable chain,
the upper harness tubes (their free ends are visible beside the post) and the lift controller envelope are still the earlier
roadmap model.

Arm arrangement: upstream openarm_description at a037d8b (v2.0 body `reference_points.yaml` and `urdf/example/v2.urdf`) has the
arm bases at y +0.030 and -0.030 m, z 0.697 m, no rotation. The viewer had 0.031 m; the two mount values in `openarm.js` were
corrected to the upstream values. The meshes and joints in `openarm.js` were not regenerated.
