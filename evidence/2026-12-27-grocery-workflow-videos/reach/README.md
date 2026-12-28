# Reach studies for the frontal working pose (page kinematics)

All studies use the arm kinematics, joint limits and collision spheres of the robot page (`model/model.js`, `model/openarm.js`)
through the headless page; nothing here is a measurement of the hardware. The text files are the raw output; the letters of each
grid are explained in the script of the same number (`.` is always a pose without a solution).

| File | Question | Used in the scenes as |
|---|---|---|
| `reach.txt` (`reach3.js` to `reach6.js`) | Where does each arm reach in front of the robot when it faces the shelf, hand pitched down, lift down (shoulder at 0.99 m)? | Shelf work with the robot origin 0.60 m in front of the shelf front; robot products on the middle shelf boards between 0.5 m and 1.4 m. |
| `reach7.txt` (`reach7.js`) | Hand poses over the floor of a tote on a 120 mm riser, for three hand directions, two pitches and two lift heights. | The riser stays at 120 mm: tote floor 0.420 m above the ground, rim at 0.616 m. Scenes A and C grasp and place products that stand on the tote floor with the lift down. |
| `reach8.txt` (`reach8.js`) | The robot's own boxes used for the check: chassis, lift column, chest, tote walls. | Totes of 380 x 228 x 200 mm, one left and one right of the lift, inside the base outline; the front of the cover stays free. |
| `reach9.txt` (`reach9.js`) | Scene B: at which height can both arms hold a case in front of the lift? | The carrier plate (concept) is at 0.355 m, 59 mm above the cover; lower positions are not reached with the lift down. |
| `reach10.txt` (`reach10.js`, `reach11.js`) | Scene B: straight moves of the grippers along the case rims between the carrier and the shelf. | Rim grasp on both side walls; one gripper passes through the 120 mm centre channel of the carrier. |

The studies were used to lay out the scenes. The check that counts is the one of the video engine: every grasp and placement of
the three scenes is solved with the same kinematics inside the joint limits, and a pose that cannot be reached, a straight
approach that is shorter than planned or a carried object that would jump is reported as an error. The storyboard runs of all
three scenes end with an empty error list (in the final state after review passes 8 and 9: scene A 3360, scene B 424, scene C 2278 solutions, recorded in
`docs/assets/roadmap/model/grocery_ik_a.bin`, `_b.bin`, `_c.bin`).
