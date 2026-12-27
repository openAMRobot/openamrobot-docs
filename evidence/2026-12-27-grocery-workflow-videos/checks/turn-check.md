# Turn check: every turn on the spot, with arms and load

Tool: `tools/turn.js` in the page of each scene (`robot.html?render=1&grocery=A`, `B`, `C`), sampled every 0.05 s of simulation time.
Swept radius: the largest horizontal distance of any corner of a visible robot mesh (base, lift, head, arms, grippers, totes,
risers, case carrier) or of a carried object from the turn centre (the robot origin of the model, at the centre of the base between the drive wheels). The corners of the
mesh bounding boxes are used, so the value is a few centimetres on the safe side. Free radius: the horizontal distance from the
turn centre to the nearest obstacle box of the site (shelf boards, racks, roll cage, bench, walls) at any height.

The aisle between the shelf fronts is 1.50 m wide in all three scenes (required: at least 1.3 m); the robot turns on the aisle
centre line. The base outline alone sweeps a circle of 1.03 m diameter (radius 0.516 m).

| Scene | Turn (sim time, s) | At (x, y) m | Yaw (degrees) | Swept radius (m) | Widest part | Free radius (m) | Nearest obstacle | Margin (m) | Result |
|---|---|---|---|---|---|---|---|---|---|
| A | 20.05 to 24.25 | 3.75, 7.50 | 0 to 90 | 0.621 | right arm, at 0.72 m height | 0.900 | reserve rack shelf at 0.42 | 0.279 | PASS |
| A | 42.85 to 50.15 | 3.75, 7.50 | 90 to -90 | 0.621 | right arm, at 0.72 m height | 0.900 | reserve rack shelf at 0.42 | 0.279 | PASS |
| A | 55.85 to 60.00 | 3.75, 5.40 | -90 to 0 | 0.621 | right arm, at 0.72 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.129 | PASS |
| A | 177.60 to 181.75 | 3.75, 5.70 | -90 to -180 | 0.621 | right arm, at 0.73 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.129 | PASS |
| A | 213.35 to 217.50 | 3.75, 5.70 | -180 to -90 | 0.621 | right arm, at 0.73 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.129 | PASS |
| A | 223.25 to 227.40 | 3.75, 3.88 | -90 to 0 | 0.621 | right arm, at 0.73 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.129 | PASS |
| A | 250.45 to 254.60 | 3.75, 3.88 | 0 to -90 | 0.621 | right arm, at 0.73 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.129 | PASS |
| A | 267.90 to 272.10 | 7.50, 1.65 | 0 to -90 | 0.621 | left arm, at 0.73 m height | 0.750 | packing bench | 0.129 | PASS |
| B | 13.55 to 17.75 | 3.75, 7.45 | 180 to 90 | 0.621 | left arm, at 0.77 m height | 0.850 | roll cage | 0.229 | PASS |
| B | 50.50 to 58.85 | 3.75, 7.45 | 90 to -90 | 0.528 | carried: case, oats, at 0.35 m height | 0.850 | roll cage | 0.322 | PASS |
| B | 65.55 to 69.75 | 3.75, 4.61 | -90 to 0 | 0.528 | carried: case, oats, at 0.35 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.222 | PASS |
| B | 168.60 to 172.75 | 3.75, 4.61 | 0 to 90 | 0.528 | carried: empty tray, at 0.35 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.222 | PASS |
| B | 226.15 to 230.35 | 5.35, 7.46 | 90 to 180 | 0.621 | right arm, at 0.72 m height | 0.865 | shelf row 3 shelf at 0.16 | 0.244 | PASS |
| C | 5.30 to 9.50 | 3.75, 2.90 | 90 to 0 | 0.621 | right arm, at 0.72 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.129 | PASS |
| C | 58.60 to 62.80 | 3.75, 2.90 | 0 to 90 | 0.621 | right arm, at 0.73 m height | 0.750 | shelf row 2 shelf at 0.16 | 0.129 | PASS |
| C | 66.95 to 71.15 | 3.75, 4.44 | 90 to 0 | 0.621 | right arm, at 0.73 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.129 | PASS |
| C | 131.55 to 135.75 | 3.75, 4.44 | 0 to 90 | 0.622 | left arm, at 0.72 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.128 | PASS |
| C | 140.15 to 144.35 | 3.75, 6.08 | 90 to 0 | 0.622 | left arm, at 0.72 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.128 | PASS |

18 turns checked, 0 with less than 0.05 m margin; largest swept radius 0.622 m, smallest margin 0.128 m. Raw output: `scene-a-turns.json`, `scene-b-turns.json`, `scene-c-turns.json`.

In scene B the two cases on the carrier stay inside a radius of 0.528 m; the arms stay inside that radius during the turns with load.
This is a geometric check of the animation, not a navigation or safety assessment of the robot.
