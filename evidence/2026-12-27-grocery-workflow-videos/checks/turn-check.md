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
| A | 20.05 to 24.25 | 3.75, 7.50 | 0 to 90 | 0.621 | right arm, stowed, at 0.72 m height | 0.900 | reserve rack shelf at 0.42 | 0.279 | PASS |
| A | 42.85 to 50.15 | 3.75, 7.50 | 90 to -90 | 0.621 | left arm, stowed, at 0.72 m height | 0.900 | reserve rack shelf at 0.42 | 0.279 | PASS |
| A | 55.85 to 60.00 | 3.75, 5.40 | -90 to 0 | 0.621 | left arm, stowed, at 0.72 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.129 | PASS |
| A | 176.05 to 180.20 | 3.75, 5.70 | -90 to -180 | 0.621 | left arm, stowed, at 0.72 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.129 | PASS |
| A | 211.75 to 215.95 | 3.75, 5.70 | -180 to -90 | 0.621 | right arm, stowed, at 0.72 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.129 | PASS |
| A | 221.65 to 225.85 | 3.75, 3.88 | -90 to 0 | 0.621 | right arm, stowed, at 0.72 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.129 | PASS |
| A | 248.85 to 253.05 | 3.75, 3.88 | 0 to -90 | 0.621 | left arm, stowed, at 0.73 m height | 0.750 | shelf row 2 shelf at 0.16 | 0.129 | PASS |
| A | 268.00 to 272.15 | 8.20, 1.65 | 0 to -90 | 0.621 | left arm, stowed, at 0.73 m height | 0.750 | packing bench | 0.129 | PASS |
| B | 10.65 to 14.85 | 3.75, 7.45 | 180 to 90 | 0.621 | right arm, stowed, at 0.76 m height | 0.850 | roll cage | 0.229 | PASS |
| B | 47.60 to 55.95 | 3.75, 7.45 | 90 to -90 | 0.528 | carried: case, oats, at 0.35 m height | 0.850 | roll cage | 0.322 | PASS |
| B | 62.70 to 66.85 | 3.75, 4.61 | -90 to 0 | 0.528 | carried: case, oats, at 0.35 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.222 | PASS |
| B | 165.70 to 169.90 | 3.75, 4.61 | 0 to 90 | 0.528 | carried: empty tray, at 0.35 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.222 | PASS |
| C | 5.30 to 9.50 | 3.75, 2.90 | 90 to 0 | 0.621 | right arm, stowed, at 0.72 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.129 | PASS |
| C | 58.60 to 62.80 | 3.75, 2.90 | 0 to 90 | 0.621 | left arm, stowed, at 0.72 m height | 0.750 | shelf row 2 shelf at 0.16 | 0.129 | PASS |
| C | 66.95 to 71.15 | 3.75, 4.44 | 90 to 0 | 0.621 | left arm, stowed, at 0.72 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.129 | PASS |
| C | 131.55 to 135.75 | 3.75, 4.44 | 0 to 90 | 0.621 | right arm, stowed, at 0.72 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.129 | PASS |
| C | 140.15 to 144.35 | 3.75, 6.08 | 90 to 0 | 0.621 | right arm, stowed, at 0.72 m height | 0.750 | shelf row 1 shelf at 0.16 | 0.129 | PASS |

17 turns checked, 0 with less than 0.05 m margin; smallest margin 0.129 m. Raw output: `scene-a-turns.json`, `scene-b-turns.json`, `scene-c-turns.json`.

In scene B the two cases on the carrier stay inside a radius of 0.528 m; the arms stay inside that radius during the turns with load.
This is a geometric check of the animation, not a navigation or safety assessment of the robot.
