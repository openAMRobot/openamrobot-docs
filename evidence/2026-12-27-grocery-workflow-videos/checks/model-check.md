# Robot model check (STEP-based GLB, configuration A1)

Source: `openAMRobot/openamr-platform-hw`, branch `hw/rev4.6-issue6`, commit `da6e9a1c843e06b7111940610bf7c381933be1f8`,
`mechanical/cad/OpenAMRobot_2.0_rev4.6/01_Full_assembly/MMP_00_00_00_000_full_assembly_rev24_A1.step.zip`,
SHA-256 `e8c3fef35090167647f5086fada917490ee5107db4291acdd139a771c2c9acf4` (computed on the downloaded file, equal to the stated value).
Model: `docs/assets/roadmap/model/oamr2_rev46_issue6_A1.glb`. Scripts, log and report: `../step_model/`.

| Check | Required | Found | Result |
|---|---|---|---|
| Triangles | at most 600,000 | 533,488 rendered (498,804 indexed in the file) | PASS |
| File size | at most 20 MB | 15,756,928 bytes | PASS |
| Bodies | every body visible from outside is kept | 3527 leaf instances in the STEP (the package README states 3526), 2420 tessellated solids, 337 visible from outside in 386 views (12 pixels or more at 1.21 px per mm) and kept | PASS, with the count note |
| Rigid groups | base, moving lift stage, head | nodes `base`, `wheel_left`, `wheel_right`, `lift_stage`, `head`, `chain_link` under `root` | PASS |
| Frame | x forward, y left, z up, metres, floor at z = 0 | CAD (X, -Z, Y), no offset | PASS |
| Length | 853.3 mm | 853.26 mm | PASS |
| Width | 582.4 mm | 582.40 mm | PASS |
| Height, lift down | 1252.0 mm | 1251.63 mm on the STEP bodies (0.4 mm low) | PASS within 0.5 mm; see note 1 |
| LiDAR scan plane | 222.75 mm | LiDAR bodies from 192.2 mm to 233.5 mm above the floor, as in `14_Software_handoff/Frames_rev24.yaml` (192.1 to 233.5 mm); scan plane 30.65 mm above the body bottom: 222.85 mm | PASS within 0.1 mm |
| Arm mounts | the articulated OpenArm model of `model/openarm.js` sits at the STEP arm mounts | mount frames of the page kinematics equal the STEP mounts | PASS |
| Colours | cover, front and rear panels RAL 9006 satin; side panels RAL 9005; inner sheet metal RAL 2004; orange logo on the chest | set by material class in `build_glb.py`; logo from `model/logo` | PASS by eye |
| Stills against the package renders | front right and rear left match part by part | `model-front-right.jpg`, `model-rear-left.jpg` (model left, package render right) | PASS by eye; see note 2 |

Notes

1. The lowest point of the tessellated bodies is 1.84 mm below the floor plane (wheel tread). The video engine keeps the head camera
   envelope of the page model for the camera views; its top is at 1.274 m. This is not a measurement of the hardware.
2. Differences seen in the stills: the arms are the page's articulated OpenArm model (darker grey than the STEP arms, which were
   left out of the GLB), the base camera window reflects the light, and the cover is drawn in the satin RAL 9006 of the colour rule
   instead of the grey of the package render. The comparison is by eye at these two views, not an automatic image comparison.
3. The model is used in the video scenes only (`robot.html?grocery=...`, `model=step46` by default, `model=page` for the page
   model). The public page model, its checks and the defaults of `robot.html` are unchanged.
