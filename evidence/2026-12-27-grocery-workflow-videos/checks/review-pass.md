# Review pass: defect lists and fixes

Method: for every scene one frame per second of video was looked at in full size (1920 x 1080), plus the first, middle and
last frame of every title card, chip, overlay, lower third, note, inset state and roadmap card (frame lists from
`tools/review_frames.py`, which reads the text timeline of the scene). The checklist is `review-checklist.md`.

Who looked: the AI tool that built the scenes (pass 1, contact sheets and single frames) and, from pass 2 on, two
independent AI reviewer runs per scene (three in passes 8 and 9) that were given only the frames, the checklist and the scene
specification, not the scene code. After pass 7 the owner of the repository watched the videos and reported the
intersections that pass 8 deals with, and then asked for the same correction of scene B (pass 9). No person has watched the renders made after that (see "Not verified" in the README).

Frame numbers are those of the render that was reviewed in that pass. Times in the fix column are video seconds of the
final render.

## Passes

| Pass | Scene | Frames looked at | Defects listed | Result |
|---|---|---|---|---|
| 1 | A | one frame per second on contact sheets, single frames in full size | 3 | fixed, the changed shots rendered again |
| 1 | B | one frame per second on contact sheets, single frames in full size | 4 | fixed, the changed shots rendered again |
| 1 | C | 89 in full size (two reviewers) | 25 | fixed or accepted with a reason, see the table |
| 2 | A | 94 in full size (two reviewers) | 37 | fixed or accepted with a reason, see the table |
| 2 | B | 86 in full size (two reviewers) | 27 | fixed or accepted with a reason, see the table |
| 3 | A | 90 in full size (two reviewers) | 19 (2 high, 5 medium, 12 low) | fixed or accepted with a reason, scene rendered again in full |
| 3 | B | 84 in full size (two reviewers) | 14 (0 high, 3 medium, 11 low) | fixed or accepted with a reason, scene rendered again in full |
| 3 | C | 87 in full size (two reviewers) | 20 (0 high, 4 medium, 16 low) | fixed or accepted with a reason, scene rendered again in full |
| 4 | A | 89 in full size (two reviewers) | 6 (1 high, 1 medium, 4 low) | fixed or accepted with a reason; frames 1180 to 1436 rendered again |
| 4 | B | 84 in full size (two reviewers) | 9 (0 high, 1 medium, 8 low) | fixed or accepted with a reason; frames 552 to 699 rendered again |
| 4 | C | 86 in full size (two reviewers) | 7 (0 high, 1 medium, 6 low) | fixed or accepted with a reason; frames 130 to 227 and 930 to 1145 rendered again |
| 5 | A | 38 in full size (one reviewer, re-rendered range only) | 3 (0 high, 0 medium, 2 low, 1 remark) | fixed or accepted with a reason; frames 1180 to 1436 rendered again |
| 5 | B | 17 in full size (one reviewer, re-rendered range only) | 3 (0 high, 1 medium, 2 low) | fixed or accepted with a reason; frames 552 to 699 rendered again |
| 5 | C | 48 in full size (one reviewer, re-rendered ranges only) | 7 (0 high, 1 medium, 6 low) | fixed or accepted with a reason; frames 930 to 1025 rendered again |
| 6 | A | 38 in full size (one reviewer, re-rendered range only) | 5 (0 high, 1 medium, 4 low) | accepted with reasons, nothing changed |
| 6 | B | 17 in full size (one reviewer, re-rendered range only) | 2 (0 high, 0 medium, 2 low) | accepted with reasons, nothing changed |
| 6 | C | 14 in full size (one reviewer, re-rendered range only) | 1 (0 high, 0 medium, 1 low) | accepted with a reason, nothing changed |
| 7 | A | 89 in full size (two reviewers), second full pass | 6 (0 high, 1 medium, 5 low) | accepted with reasons, nothing changed |
| 7 | B | 84 in full size (two reviewers), second full pass | 9 (0 high, 1 medium, 8 low) | the medium and one low item already fixed after pass 5, the rest accepted with reasons |
| 7 | C | 86 in full size (two reviewers), second full pass | 6 (0 high, 1 medium, 5 low) | accepted with reasons, nothing changed |
| 8 | A | 121 in full size (three reviewers), new full render after the owner's finding | 7 (0 high, 0 medium, 7 low) | accepted with reasons or not fixed, nothing changed |
| 8 | C | 128 in full size (three reviewers), new full render after the owner's finding | 6 (0 high, 0 medium, 6 low) | accepted with reasons, one item checked with a new tool, nothing changed |

Rows of the reviewers that describe the same defect are merged in the tables below.

After pass 2 (pass 1 for scene C) the fixes touched almost every frame (status chips, gripper opening, riser frame,
detection frames), so all three scenes were rendered again in full instead of in frame ranges.

## Fixes that apply to all three scenes

| Defect (found in) | Fix |
|---|---|
| Jaws stand wider than the product, the product hangs under the finger tips (A 492 to 516, 924, 1020; C 252, 348) | The finger opening was drawn from a wrong scale. The tip gap of the arm model was measured (144 mm fully open, linear in the joint angle) and the opening is now drawn from that, so the jaws close on the product |
| Outer riser legs stand beyond the bevelled edge of the cover and look as if they hang in the air (A 252 to 300, 348) | The flat part of the cover was measured by ray casting on the STEP mesh. The riser frame now has its legs on the flat part, the tote overhangs on rails |
| Inactive status chips are translucent, product lettering shows through (A 396 to 431; C 131 to 156, 504 to 516, 785 to 1145) | Inactive chips are opaque (alpha 0.96) |
| Detection frame covered by the inset label bar or cut by the inset border; a frame on the shelf edge with no object in it (A 217 to 228, 889 to 911, 1020; B 276 to 324, 900 to 948; C 804 to 1025) | Frames are clipped to the free part of the view, kept clear of the label bar and drawn only while at least 35 % of the frame is in view. Equal labels that touch are drawn once |
| A detection label under a tick line (C 657 to 665) | In the full-screen head camera view a label that would lie under the status panel moves below its frame |
| The robot's own arm is cut open by the near plane of the head camera (A 601 to 612) | Near plane of the head camera 12 mm instead of 40 mm |
| Tick lines disappear at once without a cut (B 948 to 950) | Tick lines fade out in 0.25 s. Lines with the same end leave together |
| Texts shown for under 3 s (timeline list: A event 2.3 s and tick 1.5 s; B panel 2.75 s and three ticks; C three ticks; several detection labels) | Every event, tick, panel, note and lower third now stays for at least 3 s (tick lines by rule in the engine). Detection labels start earlier or follow the product in the gripper so that their span is 3 s where the shot allows it. The timeline list of the final scenes has no text under 3 s |
| Speed factor of the previous shot in the caption of title and roadmap cards (A, B, C) | Cards show "1x speed" |

## Scene A

| Frame | Defect | Fix |
|---|---|---|
| Pass 1: 896 to 1055 | Close shot of the picks too low, totes cut by the frame edge | Camera changed (changed again in pass 2) |
| Pass 1: 1184 to 1314 | Final shot shows the bench from too far away | Camera moved nearer (sequence rebuilt in pass 2) |
| Pass 1: 180 to 228 | Note box partly outside the frame | Box kept inside the frame by the engine |
| 180 to 228 | The leader of the note "Differential drive today." ends in empty air; the box touches the robot's head | The note points to the base (drive axle height), the box stands left of the robot. Checked at 7.2, 8.4 and 9.6 s |
| 323 | The inset covers the robot's head at the end of the rack shot | End position of the camera changed, the head stays left of the inset |
| 433 to 468 | Lower third 1 covers the first grasp from the stock tote | Lower third 1 runs for 4.0 s in the tracking shot and ends before the close shot |
| 440, 583 | Expected "carton" frames not visible | The frame is drawn only while the carton is in the head camera view. The shot list says so |
| 660 to 684 | The camera stands behind the robot, the hand-over and the placement are hidden | The camera stands on the open side of the aisle, both arms and the facing are in view. The shot is 5 s |
| 49 to 155, 156 | A white ball (top of the picker's head) above the shelf; the inset over the trolley | The picker's shift starts with part 2. Figure and trolley are not in the hub at 06:00 |
| 84 to 108 | The robot enters the establishing shot behind the corner caption | The shot starts 5.5 s later in the run, the robot is in the frame and beside the caption from the first frame |
| 708 to 743 | A gripper is parked at the cans of the shelf below during "Verify" | Both arms stow and the robot backs off 0.25 m. "Verify" and the tick start when the arm has left the shelf |
| 745 to 887 | The picker stands still | The picker stops six times, turns to the shelves on both sides and puts products into the trolley tote |
| 889 to 1055 | Rice grasp seen edge-on; lower third 2 covers the placement in the tote; tote label cut; the right gripper is hidden at the BEANS can | The camera looks from above and behind: both arms, both totes and the shelf faces are in view. Lower third 2 moved to the next shot |
| 900 to 1055 | The picks for the second order are not on the order panel | Two tick lines at the bench: "Order A: 3 of 3 robot items", "Order B: 3 of 3 robot items". The panel shows the split of Order A (listed as a simplification) |
| 1068 to 1092 | Possible finger through the tote wall while driving | Collision check on every frame of the final scene: no contact in the drive. Not a defect |
| 1164, 1236 to 1284 | "An order is picked" starts while the bottle is still being placed; "Robot: move the tote to consolidation" appears when the robot already stands at the bench | The first event starts 0.6 s before the cut to the bench, the second while the robot drives in |
| 1184 to 1314 | Bench shot: the picker's head under the overlays, the trolley passes directly in front of the robot, the picker's hand at the robot's arm, the picker within arm's length, bare composition | The sequence is rebuilt. The robot stops at the near end of the bench. The picker parks the trolley at the far end and sets two bags on the bench top, 1.6 m and more from the robot (centre to centre). No path of the picker crosses in front of the robot |
| 659 | A finger over the neighbouring carton at release | Jaws are narrower with the measured opening. Looked at again in pass 3 |
| 49 to 155 (accepted) | Blank wall on the left 40 % of the establishing shot | Accepted: the shot shows dock side, reserve rack and both aisles; a wider view would show less of the shelves |
| 372 to 396 (accepted) | The lower third lies across the base while the robot drives towards the camera | Accepted: head, cameras, arms and totes are free; the shot is the one that shows both cameras |
| 601 to 659 (accepted) | Shelf edge tags behind the clock and the label in the full-screen head camera shot | Accepted: the overlays are opaque and complete |
| 745 to 887 (accepted) | Bare lower shelves at the near end of the picker's shelf row | Accepted: not every pick face of a hub is stocked |
| 1236 (accepted) | The picker is the largest object in the frame for a moment | Accepted in the old shot; in the new shot the picker stands at the far end of the bench |

## Scene B

| Frame | Defect | Fix |
|---|---|---|
| Pass 1: 492 to 545 | Note box partly outside the frame | Box kept inside the frame by the engine (moved again in pass 2) |
| Pass 1: 950 to 1018 | Hard cut inside the drive back from the shelf | Verify and drive-off are one camera move |
| Pass 1: 1020 to 1155 | The robot at the container is at the frame edge | Camera target moved (camera changed again in pass 2) |
| Pass 1: whole scene | Ten cuts | Steps 1 and 2 share one establishing move: nine cuts |
| 492 to 545 | The note "Differential drive today." lies over the "Before opening" chip; its leader ends on the roll cage or in empty air | The note points to the base and stands left of the robot, clear of the clock row. Checked at 20.6 and 22.2 s |
| 193 to 300 | The roll cage stands in the foreground, the reach is seen through its bars; the staff figure is behind the inset | The camera stands on the open side, above and behind the robot. The staff figure at the door is clear of the overlays |
| 60 to 84 | The staff figure works about half a metre from the robot's grippers | The robot waits 0.75 m further back, 1.7 m from where the team stages the last case |
| 314 to 324 | Only the near gripper is visible at the case | Camera 0.65 m higher, both arms and the carrier are in view |
| 132 to 191 | The clock lies on the dark door | New establishing move, the door is left of the clock |
| 1044 to 1155 | Side-on view at the container, only one gripper visible on the tray | The camera looks from above and behind, both arms and the tray are in view |
| 1116 to 1155 | The hand-over of the damaged case cannot be read; the figure stands about one robot length behind the robot | The figure takes the case from the roll cage, turns towards the camera and holds it until the cut. It stands 1.4 m from the robot (centre to centre) |
| 1044 to 1116 | (found on the new stills) The event text covers the head of the figure at the door | The event starts when the figure stands at the roll cage and ends with the shot |
| 1202 to 1212 | "Verify" and "Empty tray: cleared" while the grippers are still at the tray; the grippers leave within 8 frames | The grippers wait 0.7 s and move back at 0.1 m/s. "Verify" and the tick start 1.5 s after the drop |
| 1260 to 1298 | The robot is small at the far left under the clock in the final shot | Final shot reframed, the robot is left of centre and clear of the clock. Both arms are stowed |
| 314 to 372 | The leader of the note "Case carrier for two cases: concept." ends beside the plate | Checked with the new camera at 13.2 and 15 s: the leader ends on the plate |
| 545 to 564, 636 to 696 (accepted) | The frames "empty tray" and "free space" are taller than the visible object | Accepted: a frame is the outline of the whole object from scene ground truth, including the part hidden by the robot's own body. Listed as a simplification |
| 252 to 696 (accepted) | A black bar along the bottom of the inset | Accepted: it is the robot's own cover and the carrier lip in the head camera view |
| 780 to 876 (accepted) | The inset does not show the case while the lift raises it | Accepted: the head camera looks at the shelf position; the case comes into view from below |
| 446 to 492 (accepted) | The staff figure shows between shelf boards without its head in the tracking shot | Accepted: far background, no overlay on it |
| 556 to 612 (accepted) | Slivers of the neighbouring shelf at the left frame edge | Accepted |
| 193 to 444, 1020 to 1214 (accepted) | The wire mesh of the roll cage looks grainy | Accepted: bars of 8 mm at this distance are near one pixel wide. Listed as a simplification |
| 444 (accepted) | The folded right arm looks close to the stop button on the lift | Collision check on every frame: no contact |

## Scene C

| Frame | Defect | Fix |
|---|---|---|
| 156 to 204 | The leader of the note "Differential drive today." ends in empty air above the robot; the box lies on the head | The note points to the base, the box stands beside the robot |
| 232, 315 | Expected "carton" frames never visible (the tote is outside the head camera view) | Removed from the timeline |
| 228 to 396 | "gap" frames stay over the robot's own gripper and on a facing that is already filled; two labels read "gap gap" | A gap frame ends 0.8 s before the product is set down. Equal labels that touch are drawn once |
| 657 to 665 | The label "crooked: recover" under a tick line | See "all three scenes" |
| 972 to 1020 | The handheld card says 06:52 while the clock shows 06:15 | The card says "Reported by the robot just now" |
| 972 to 1020 | The card names sweetcorn while CORN cans stand fully stocked in the frame | The stockout is "lentils, can" |
| 804 to 1025 | The "true stockout" frame is cut by the inset border | See "all three scenes" |
| 756 to 783, 972 to 1025 | Overlays touch the robot's head in two shots | Both cameras moved, the head is clear of the chip panel |
| 804 to 900 | The lower third covers the lower part of the base | Camera moved back and up, the base is above the lower third |
| 785 to 804 | Very large cans of the opposite shelf at the left frame edge | Camera moved |
| 1027 to 1145 | The staff figure stands about one robot length behind the robot in the final shot | The figure stops at the end of the aisle, 2.6 m from the robot (centre to centre; robot at (3.75, 6.08), figure at (4.05, 8.70)) |
| 1146 to 1241 | "4x speed" on the roadmap card | See "all three scenes" |
| 252, 348 | The carton is pinched at its top edge only | See "all three scenes" |
| 227, 489 (accepted) | Time skips at two cuts | Accepted: cuts between shots skip repeated motion; the caption states the speed factor inside a shot |
| 636 to 684 (accepted) | The lean of the crooked bottle is hard to see | Accepted: the bottle leans 6.4 degrees, a larger lean would let it fall against its neighbour; the red frame and the "Recover" chip mark it. Listed as a simplification |
| 667 to 783 (accepted) | The arm that is not working is cut by the bottom frame edge in the regrip close shot | Accepted: the close shot is framed on the working gripper, the bottle and the head |
| 828 to 1025, 599 to 665 (accepted) | Cans at the edge of the head camera view lean (wide-angle view) | Accepted: property of the simulated wide-angle camera |
| 599 to 665 (accepted) | A shelf label card lies behind the clock in the full-screen head camera shot | Accepted: the overlays are opaque and complete |
| 564 (accepted) | The bottle is carried by a gripper that is hidden behind the other arm | Accepted: one sampled frame of a hand-over, both grippers are visible before and after |
| 876 (accepted) | The moving right arm looks half transparent | Checked on the frame: normal rendering of the arm in front of the shelf, not a fault |
| 204 to 516 (accepted) | A gripper hovers near the shelf level below | Collision check on every frame: no contact |

## Pass 3

Third full pass, on the full renders made after pass 2: scene C 87 frames, scene A 90 frames, scene B 84 frames, two
independent reviewers per scene, every frame opened at full size. High findings: scene A 2, scene B 0, scene C 0. Every row
below has a fix or a reason. The fixes moved cameras, figures and parts of the base path in many shots, so each scene was
rendered again in full after its fixes (no new arm solution was needed: the recorded arm solutions replay unchanged).

### Scene C (87 frames, two reviewers; 0 high, 4 medium, 16 low)

| Frame | Defect | Fix |
|---|---|---|
| 540 to 597 | Medium, two rows: the camera stands on the robot's right side, so the pick from the stock tote is hidden; the bottle seems to hang from the shoulder of the near arm | New camera over the left shoulder: stock tote, pick and handover are in view. Scene C rendered again in full |
| 667 to 783 | Medium: in the regrip close shot the inset corner, a chip and the Recover bar cover part of the robot's head | Camera target moved; the head is clear of all overlays. Scene C rendered again in full |
| 252, 276, 348, 372 | Medium: a carton is held at its top edge only and hangs below the finger tips | Accepted, by design: the first arm takes a product at its top because only the top is free in a tote and because the second arm takes it at the body for the placement. The jaws touch both sides. Stated under "Simplified" |
| 491, 564, 588, 852 to 900 | Low: bottle held at the neck, can held at its top third | Accepted, same reason as above |
| 156 | Low: the leader line of the note ends on the stock tote, not on the base | Anchor moved to the side of the base that faces the camera. Scene C rendered again in full |
| 228 to 232 | Low: chip "Decide" while the left gripper is already in the stock tote | "Act" starts at the cut. Scene C rendered again in full |
| 924 to 929 | Low: tick "Misplaced item: in the right tote" while the chip is still "Act" | "Verify" starts with the tick. Scene C rendered again in full |
| 324 to 372, 540 to 597 | Low: tick lines of a restored facing stay while the chip shows "Act" | Accepted: a tick line stays 3 s (review rule) and the other arm is already working on the next facing |
| 204 to 276, 444, 486 to 492 | Low: the two "gap" frames overlap by about 20 px; in 444 the frame sits at the edge of the inset | Accepted: two neighbouring facings are empty, each has its frame; at 444 the robot is still turning and the gap comes into view |
| 657 to 708 | Low: the "crooked: recover" frame is about twice as wide as the bottle | Accepted: the frame is the outline of the leaning bottle's box seen at close range by the wide-angle camera |
| 657 to 665 | Low: three equal frames at the end of the head camera shot | Accepted: the robot holds still while it checks; nothing else moves in this view |
| 732 to 756 | Low: the gripper body hides the bottle it corrects in the main picture | Accepted: the inset shows the bottle; with the new camera target the bottle row is in view left of the gripper |
| 804 | Low: the "true stockout" frame takes in two cans of the neighbouring facing | Accepted: the frame is the outline of the whole empty facing; from 828 on it lies on the empty space only |
| 804 to 900 | Low: the lower third covers about 30 px of the base skirt | Accepted: head, arms, totes and products are clear |
| 785 to 1140 | Low: tick line boxes are slightly see-through, the chips are opaque | Accepted: the tick text stays readable; the same style in all three scenes |
| 972 | Low: the second tick line ends directly above the robot's head, without a gap | Accepted: the head is not covered |
| 1020 to 1025, 1145 | Low: the clock and the heading chip fade out on the last frames before a cut while the inset stays | Accepted: overlays with a time span fade in and out over 0.25 s in all three scenes; inset and chips belong to the shot |
| 49 to 129 | Low: no dock, roll cage or packing bench in the establishing shot | Fixed for the dock: none of the three scenes showed the robot's charging dock (scene A had one outside every picture). Scene C now has it at the end of the aisle (establishing shot and final pan), scene B at the north wall of the back area (establishing shot), scene A beside the packing bench (final wide shot). The staff figure of scene C now stops beside the dock. Roll cages are in scenes A and B and outside the aisle in C; the packing bench belongs to the hub (scene A) |

### Scene A (90 frames, two reviewers; 2 high, 5 medium, 12 low)

| Frame | Defect | Fix |
|---|---|---|
| 132 to 155 | High: in the establishing shot the robot is hidden behind the first shelf row while "Robot: refill it from reserve stock" is on screen | The establishing shot now shows the drive up the side aisle at 1x speed (2.0 to 6.5 s); the robot is in view on every frame. The drive along the rack front is skipped by the cut. Scene A rendered again in full |
| 49 to 60 | Low: the robot enters the establishing shot from the bottom edge and the corner caption lies across its base | Same fix: the shot starts with the robot fully in the frame and clear of the caption |
| 1186 to 1188 | High: at the start of the bench shot the picker makes a quarter turn with the trolley within three frames; trolley and arms jump | The picker is parked before the shot begins, the turns of the figure at the bench take at least 1.2 s of simulation time and the bench shot runs at 2.5x instead of 4x |
| 1186 to 1340 | Medium: the picker figure is the largest object in the bench shot | New camera above the shelf ends: the robot is in the foreground; the bench, the picker and the charging dock are behind it |
| 1186 to 1212 | Low: the robot is not in the frame for the first two seconds of the bench shot | Same fix: the robot is in the frame from the first frame of the shot |
| 1186 to 1340 | Low: a plain shelf back panel fills the right quarter of the frame | Same fix (new camera) |
| 1236 to 1308 | Medium: "An order is picked" and "Robot: move the tote to consolidation" lag the action | "An order is picked" and the two tick lines appear when the last bottle stands in its tote (47.9 s); the instruction follows 3.1 s later, while the robot is still on its way to the bench |
| 876 to 924 | Low: the cut from the wide shot to the picking shot steps back in time, the same reach is seen twice | The wide shot ends where the next shot begins (1.9x instead of 3x) |
| 972 to 1044 | Medium: the frame "carton" lies on the bottom border of the inset, the carton is cut by the inset edge and the rice row lies under the inset label | The head camera looks further down at this stop (46 degrees instead of 33): the cartons and their frames are inside the inset |
| 217 to 228 | Low: the lower edge of the frame "stock tote" lies flush on the inset label | The head camera looks further down at the rack (52 degrees instead of 42): the frame is clear of the label |
| 204 to 228 | Low: the note box covers a corner of the empty riser | Box moved 140 px to the left |
| 228 to 276 | Medium: the stock tote is drawn onto the robot by one gripper alone | Accepted: frames 228 to 290 looked at again in full size. The tote slides level from the rack board onto the riser at the same height and is supported from below all the way; the gripper hooks the rim. Grasp force and friction are not modelled (stated under Simplified) |
| 924 to 948 | Medium: a rice carton appears in the left tote within one second | No defect: frames 924 to 984 looked at in full size. The rice row is directly beside the tote; the left arm takes the carton and sets it down in about 3 s of simulation time while the right arm reaches the shelf above. Nothing pops in |
| 444, 587 | Low: the gripper hides the carton at the grasp in the stock tote; the carton seems to shift in the gripper | Accepted: seen from above the gripper covers the carton; the carton is held at its top edge (by design, see scene C) |
| 409 to 426 | Low: no detection frame on the pick face while the chip shows "Decide" | Accepted: the frames mark the objects the robot takes; the frame "carton" appears with the first grasp |
| 1044 | Low: the grasp of the pasta carton is hidden by the forearm in the rear view | Accepted for the main view; with the head camera fix the grasp is in the inset |
| 1164 to 1177 | Low: the far arm is hidden behind the lift while the near arm places a bottle | Accepted: the tracking camera is on the near side; both arms are in view before and after |
| 1066 to 1072, 1236 | Low: the arms seem stretched out when the robot turns away and arrives at the bench | No defect: this is the rest pose (forearms forward over the totes), the same in all shots |
| 1140 | Low: the two "PET bottle" frames lie close to the inset edges | Accepted: the two bottles stand at the edges of the 90 degree view; both frames are complete |

### Scene B (84 frames, two reviewers; 0 high, 3 medium, 11 low)

| Frame | Defect | Fix |
|---|---|---|
| 60 to 84 | Medium: the staff figure is close to the robot in the establishing shot; in the head camera inset it fills the view and its head is cut off | The robot waits 0.4 m further away (2.26 m centre to centre from where the last case is staged) with a level head camera; new establishing camera from the other side. The figure is complete in the inset. Scene B rendered again in full |
| 49 to 132 | Low: the rear half of the robot is hidden behind a shelf end in the establishing shot | Same fix (new establishing camera): the robot is in the foreground and complete |
| 324 to 348 | Medium: at the grasp of the case only the left arm is seen, the right arm is hidden behind the body | New camera from the robot's left side, higher: both grippers are seen on the case |
| 564 to 588 | Low: while both arms reach for the empty tray the left arm is hidden behind the body | Camera 0.7 m higher and more to the side: both arms are seen |
| 1044 to 1092 | Medium: the staff figure walks from the back room door to the roll cage straight across the pallet | The figure walks round the pallet on every leg and stands in front of the door, not on the pallet. Checked every 0.1 s: the centre of the figure stays at least 0.21 m from the pallet (`checks/clearance.json`) |
| 1092 to 1155 | Low: the staff figure stands about 0.7 to 0.9 m behind the robot while both arms move the tray | The collection container stands 0.5 m further from the roll cage. Checked every 0.1 s: the centre of the figure stays at least 1.62 m from the outline of the base |
| 866 to 950 | Low: the front leg of the carrier plate seems to stand beyond the corner of the cover | Measured on the model: the flat top of the cover ends 0.32 m ahead of the centre and 0.22 m to each side, the outer legs stood over the bevel. All eight legs moved onto the flat top; plate and case positions unchanged |
| 1216 to 1298 | Low: in the final wide shot nothing moves, the inset shows a still and the robot seems to keep its arms in the container | After the drop the robot stows both arms, backs off, turns and returns to the head of the aisle; the final shot shows it arrive (1.4x) |
| 1020 | Low: first frame of the hand-over shot, the robot is partly covered by a shelf end | New camera for the shot; the robot is clear of the shelves from the first frame, and its base is clear of the lower third |
| 193 | Low: first frame of the shot at the roll cage, the base is cut by the bottom frame edge | The camera starts aimed at the robot; the base is complete |
| 204 | Low: the head of the staff figure is cut by the top edge of the inset | The head camera is level while the robot drives to the roll cage; the figure at the door is complete in the inset |
| 300 to 324 | Low: the "damaged" frame and the "case: oats" frame overlap by a few pixels | The damaged case stands 50 mm further from its neighbour |
| 372 | Low: the leader line of "Case carrier for two cases: concept." runs across the carried case | The note points at the outer lip of the plate from below; the case arrives from above and does not cross the line |
| 49 to 191 (accepted) | Low: both forearms point forward while the robot waits and drives | Accepted: the stow pose of the arm model, the same in all three scenes and in the roadmap page (upper arms down, forearms forward over the cover) |

Open point of pass 2, scene A, frame 659 (a finger over the neighbouring carton at release): looked at again on the final render, where the same release is at frames 630 to 647 (full-screen head camera
shot; crops of frames 630, 640 and 647 at full size). The finger of the right gripper goes down in the gap between the carton
and its neighbour and stands in front of the neighbour's edge as seen from the head camera; no part of the finger is seen
inside the neighbouring carton. Fingers against neighbouring products on a shelf are not in the collision model (see "Not
verified" in the README).

## Pass 4: full pass on the renders made after pass 3

Fourth full pass, on the full renders made after pass 3: scene C 86 frames, scene A 89 frames, scene B 84 frames, two
independent reviewers per scene, every frame opened at full size, with the list of accepted items of the earlier passes. High
findings: scene A 1, scene B 0, scene C 0. Every row below has a fix or a reason. The fixes of this pass changed single
shots, so only the affected frame ranges were rendered again and each changed scene was encoded again from its frame folder
(no new arm solution: the recorded arm solutions replay unchanged).

### Scene C (86 frames of the final render, two reviewers; 0 high, 1 medium, 6 low)

| Frame | Defect | Fix |
|---|---|---|
| 1027 to 1145 | Medium: the staff figure stands in line behind the robot for the whole final pan; no floor is seen between them, so it reads as standing at the robot's back (it stood 2.6 m behind it) | The figure no longer comes back into the aisle; the final pan shows the robot, the restored shelves and the charging dock. Frames 1020 to 1145 rendered again. Smallest distance between figure and base outline in the scene: 2.76 m |
| 156 to 204 | Low: the note box "Differential drive today. Four-wheel steering is in development." lies on the corner of the base | The box stands 180 px further to the side, beside the robot; the leader line still ends on the base. Frames 130 to 211 rendered again |
| 131 to 134 (accepted) | Low: in the frontal view the tote rims reach 13 to 15 px beyond the side edges of the base skirt | Checked on the model. The tote walls end 286 mm from the centre line, inside the half width of the base (291.2 mm). The rim lip of the tote model ends at 294 mm, 2.8 mm outside on each side; this is now stated under Simplified. The rest of what the frame shows is perspective: the totes are nearer to the camera than the skirt. Moving the totes would need new arm solutions for every pick |
| 204 to 276, 486 to 516 (accepted) | Low: of two "gap" frames side by side, sometimes one label is drawn and sometimes two | Accepted, by design since pass 1: two equal labels that touch are drawn once; they are drawn twice when the frames stand apart |
| 828 to 852 (accepted) | Low: the "misplaced item" frame is pressed against the right border of the inset while the can is carried away | Accepted: the frame follows the can; the can leaves the head camera view on its way to the right tote, and the label has to stay for 3 seconds |
| 605 to 828, 972 to 1140 (accepted) | Low: tick lines stay longer than 3 s | Accepted: 3 s is the minimum. The tick lines of one shelf stay together until the last one has been shown for 3 s; "Exception reported" stays to the end of the scene |
| 605 to 665 (accepted) | Low: a second shelf label card lies behind the inset label and the chip row in the full-screen head camera shot | Accepted, as for the card behind the clock: the overlays are opaque and complete |

Reviewer notes that are not defects, checked: the right gripper is empty in every sampled frame of shots 4 and 6 (frames 234 to
318 looked at in steps of 6: the left arm takes the carton from the tote, hands it over, and the right arm sets it into the
facing at frames 282 to 294); note box and second lower third could not be timed from the samples (the text check of the scene
finds no text under 3 s).

### Scene A (89 frames of the final render, two reviewers; 1 high, 1 medium, 4 low)

| Frame | Defect | Fix |
|---|---|---|
| 1236 to 1284 | High: in the bench shot the event box "Robot: move the tote to consolidation" covers the head of the picker | New camera move for the shot: it starts lower and tilts up within the first three seconds, so the picker's head stays below the box. Frames 1180 to 1436 rendered again |
| 1260 to 1340 | Medium: the grippers reach under the edge of the bench and the near gripper is drawn across the front bench leg | Confirmed with a check against the bench legs, the lower bench shelf and the cardboard stack: the right gripper cut 15 mm into the front leg in frames 1290 to 1340. The robot now stops with the front of its base 0.21 m from the bench edge (0.06 m before); the same check finds no contact. Same frame range |
| 1186 to 1188 (accepted) | Low: the robot enters the final shot with its base cut by the lower frame edge | Reduced by the lower start of the new camera move; the robot drives into the shot from below the camera and is whole after about half a second |
| 876 to 1064 (accepted) | Low: a black band along the bottom of the head camera inset at the first pick stop | Accepted: with the head pitched down 52 degrees at this stop the lower edge of the view shows the robot's own black body below the camera. It is absent at the other stops, where the head looks down less |
| 1084 (accepted) | Low: the "Act" chip looks see-through in one frame | Accepted: the frame lies in the 0.25 s change of the active chip |
| 516 (accepted) | Low, uncertain: the carton does not look closed in by both jaws | Looked at in full size on frames 492 to 528: the gripper is seen at an angle while the wrist turns; the jaw opening does not change between the grasp (frames 468 to 492, no gap) and the release |

### Scene B (84 frames of the final render, two reviewers; 0 high, 1 medium, 8 low)

| Frame | Defect | Fix |
|---|---|---|
| 612 to 696 | Medium: while the empty tray is pulled out and carried to the carrier, only the right arm and its gripper are seen; the left arm is hidden behind head, lift and right arm, so the tray reads as held by one gripper | New camera for the shot "5 Prepare the shelf": from above and behind the robot, so both arms and both grippers on the tray stay in view from the reach to the set-down. Frames 552 to 699 rendered again |
| 540 to 564 | Low: the status chip reads "Perceive" while both grippers are already at the tray | "Act" starts with the cut to the shot (1.2 s earlier). Same frames. The frames before the cut are accepted: the arms are held ready in front of the body while the robot turns to the shelf |
| 252 to 300 (accepted) | Low: the chip reads "Perceive" and "Decide" while a gripper is already near the cases of the roll cage | Accepted: the arms are held ready in front of the body while the robot turns and docks; the grasp starts after the cut, with "Act" |
| 372 (accepted) | Low: while the case is carried from the roll cage to the carrier, the far arm is hidden behind the near arm in one sampled frame | Accepted: both grippers are seen at the grasp (frames 324 to 348) and the far arm shows again from frame 396 |
| 180 to 191 (accepted) | Low: at the end of the establishing shot the robot is partly hidden behind the end of the shelf row | Accepted: the robot drives behind the shelf end on its way to the roll cage; the next shot shows it whole |
| 540 (accepted) | Low: the step chip still reads "4 Bring it to the shelf" when the robot has turned to the shelf | Accepted: step chips change with the cut to the shot of the next step |
| 540 to 588, 636 to 696 (accepted) | Low: the bottom edge of the "empty tray" and "free space" frames is hard to see | Accepted: looked at on an enlarged crop. The lower edge of the frame lies on the robot's own body and the orange lip of the carrier, which fill the lower edge of the head camera view |
| 1018 (accepted) | Low: in the last frame of the drive shot the robot is seen through the end of the shelf row | Accepted: the robot turns behind the shelf end as seen from the aisle camera; the next shot shows it from the other side |
| 950 to 1018 (accepted) | Low: the camera of the drive shot looks like a fast sweep on stills one second apart | Accepted: the camera moves 0.6 m and rises 0.65 m in the shot and pans with the robot, which is shown at 4.6x speed |

Reviewer note that is not a defect: the staff figure at the back wall is cut by the upper frame edge in frames 193 to 252 (on the
list of accepted items since pass 3: a figure in the far background can be cut by the frame edge).

## Pass 5: confirmation on the frame ranges rendered again after pass 4

One independent reviewer per changed scene looked at the re-rendered ranges only (scene C frames 130 to 227 and 930 to 1145,
48 frames; scene A frames 1180 to 1436, 38 frames), again at full size and with the list of accepted items. Scene B was looked at
in the same way after its tray shot was rendered again (frames 552 to 699, 17 frames).

### Scene C, re-rendered ranges (48 frames; 0 high, 1 medium, 6 low)

| Frame | Defect | Fix |
|---|---|---|
| 966 to 1020 | Medium: the staff handheld panel (five lines) is at full strength for under 3 s | The panel starts 0.65 s earlier: 3.65 s on screen, about 3.05 s of that at full strength. Frames 930 to 1025 rendered again |
| 978 to 990 | Low: the tick line "Misplaced item: in the right tote" leaves about one second after "Exception reported" comes in, and the remaining line jumps up one row | The first line stays to the end of the shot; the change of row falls on the cut. Same frames |
| 966 to 978 (accepted) | Low: the box of the second tick line ends directly above the robot's head | Accepted: the box ends above the head and covers no part of the robot |
| 930 to 1025 (accepted) | Low: the left side of the "true stockout" frame lies on the inset border | Accepted: the frame is the outline of the whole empty facing, which reaches the left edge of the head camera view |
| 1092 to 1145 (accepted) | Low: faint lettering shows inside the inactive chip "Act" | Checked on an enlarged crop: inactive chips are drawn at 96 % opacity, so bold lettering behind them shows faintly; the chip text stays readable. Changing the value would mean rendering every frame of the three scenes again |
| 142 to 227 (accepted) | Low: in the close shot of the turn the lower part of the base is below the frame edge | Accepted: the close shot is framed on the head camera, the arms and the totes; the front of the base with its camera is in view at the start of the shot, and the whole base in the shots before and after |
| 930 to 1014 (accepted) | Low: "BEANS" lettering of the top shelf runs on after the heading chip | Accepted: product lettering in the background beside an opaque chip; the overlay text is readable |

### Scene A, re-rendered range (38 frames; 0 high, 0 medium, 2 low and one remark)

| Frame | Defect | Fix |
|---|---|---|
| 1228 | Low: the corner of the event box touches the top of the picker's head while the box fades in | The camera tilts up a little earlier and further, so the head is clear of the box from its first frame. Frames 1180 to 1436 rendered again |
| 1252 to 1336 | Remark: the lower third "The same robot changes role by the hour." is at full strength for just under 3 s | On screen 3.8 s now (3.5 s before), about 3.2 s of that at full strength. Same frames |
| 1300 to 1340 (accepted) | Low: the chip "Act" stays lit while the robot stands at the bench; no "Verify" for the delivery | Accepted: the scene ends with the totes at the bench; this last step has no verification of its own in the scene |

### Scene B, re-rendered range (17 frames; 0 high, 1 medium, 2 low)

The frames of this look showed the tray shot from above and behind the robot (the fix of pass 4).

| Frame | Defect | Fix |
|---|---|---|
| 564 to 612 | Medium: seen from above and behind, the grasp and the first part of the pull-out are hidden under the robot's own head and shoulders; only the head camera inset shows the grippers at the tray | New camera for the shot: a slow quarter orbit from the robot's right side (the reach into the shelf is seen from the side) to above and behind it (both arms and both grippers on the tray from the pull-out to the set-down). Frames 552 to 699 rendered again. Not solved by any outside camera: the grasp inside the shelf bay with both grippers; it is seen in the head camera inset (frames 564 to 588) |
| 624 to 696 | Low: seen from above and behind, the left gripper and the left tray wall are hidden under the torso | Same camera change: from the rear quarter both grippers are seen on the tray walls |
| 636 to 696 (accepted) | Low: the tick line "Free space: checked" comes while the status chip stays on "Act" | Accepted: the free space is checked by the head camera while the arms carry the tray; the chip shows the phase of the arms |

## Pass 6: confirmation on the frame ranges rendered again after pass 5

One independent reviewer per scene looked at the ranges rendered again after pass 5 (scene C frames 930 to 1025, 14 frames;
scene A frames 1180 to 1436, 38 frames; scene B frames 552 to 699 with the quarter orbit, 17 frames). Nothing was changed
after this pass.

### Scene C, frames 930 to 1025 (14 frames; 0 high, 0 medium, 1 low)

| Frame | Defect | Fix |
|---|---|---|
| 930 to 1025 (accepted) | Low: fine speckle in the soft shadows along product edges on the shelves, the same in every frame | Accepted: a property of the soft shadows of the look, seen only when looking closely at a full-size frame |

Confirmed by the reviewer: the handheld panel and the event box are clear of the caption, the clock and each other; both tick
lines stay to the end of the shot; inactive chips are opaque.

### Scene A, frames 1180 to 1436 (38 frames; 0 high, 1 medium, 4 low)

| Frame | Defect | Fix |
|---|---|---|
| 1308 to 1340 (accepted) | Medium: the picker stands beside the parked robot at the bench; the reviewer estimates the figure's centre at about 0.9 m from the robot's side (error about 0.2 m) | Accepted with the measured value: `checks/clearance.json` gives 1.31 m from the centre of the figure to the outline of the base as the smallest distance of the scene, reached in exactly these frames (figure at x 9.1 m, robot at x 7.5 m). The robot stands still while the picker walks up |
| 1204 to 1216 (accepted) | Low: the robot drives towards the picker and stops with the figure ahead before it turns to the bench | Accepted: the distance stays above the 1.31 m of the row above; the robot turns to the bench there |
| 1216 (accepted) | Low: both forearms of the picker point up for a moment while the figure turns from the bench to the trolley | Accepted: the staff figures have simple two-part arms; with the hands held close to the chest the forearms point up for a few frames. Listed under Simplified |
| 1236 to 1240 (accepted) | Low: in the head camera inset the picker's head is cut by the upper edge while the robot turns to the bench | Accepted: the inset is the view of the head camera, which looks down at the bench |
| 1300 (accepted) | Low: in mid-stride the picker's leg is drawn across the near upright of the trolley | Accepted: seen from this camera the figure walks in front of the trolley; no intersection can be made out on the full-size frame |

Confirmed by the reviewer: no overlay covers the picker's head (the event box ends about 30 px above it), the lower third
is on screen from frame 1252 to 1336 and sits clear of the caption.

### Scene B, frames 552 to 699 with the quarter orbit (17 frames; 0 high, 0 medium, 2 low)

| Frame | Defect | Fix |
|---|---|---|
| 588 to 636 (accepted) | Low: in the head camera inset the frames "empty tray" and "free space" are larger than the visible part of the bay while the lift moves the head; their upper part lies on the shelf board above | Accepted since pass 2: detection frames come from scene ground truth and outline the whole object or bay, also where the board above or the robot's own body hides part of it |
| 636 to 699 (accepted) | Low: the tick line "Free space: checked" comes while the status chip stays on "Act" | Accepted as in pass 5: the head camera checks the free space while the arms carry the tray; the chip shows the phase of the arms |

Confirmed by the reviewer: both grippers are seen at the tray in the inset (frames 564 to 576), both arms are seen in the
main view from frame 612 to the end of the shot, the tray is carried level and set on the right position of the carrier.

## Pass 7: second full pass, on the final renders

A second full pass, started when the renders of pass 5 were done: scene A 89 frames, scene B 84 frames, scene C 86 frames,
two independent reviewers per scene, every frame opened at full size, with the list of accepted items of the earlier passes.
High findings: 0 in all three scenes. Medium findings: 1 per scene. The medium findings of scenes A and C are single frames
of a handover or of a carton coming into the head camera view; they were looked at on enlarged crops and accepted with the
reason in the table. The medium finding of scene B is the tray shot, which pass 5 had already found and which was rendered
again with a new camera. No other frame was changed after this pass.

### Scene C (86 frames, two reviewers; 0 high, 1 medium, 5 low; nothing changed)

| Frame | Defect | Fix |
|---|---|---|
| 588 (accepted) | Medium: the bottle at the shelf sits between the two grippers and it cannot be read which one holds it | Accepted: the frame lies in the handover between the arms. Looked at on enlarged crops of frames 576 to 592: the left gripper holds the bottle at the neck, opens at frame 588, and the right gripper holds the body of the bottle, which it covers in the head camera view |
| 402 to 406 (accepted) | Low: the chip "Verify" is lit only for about 0.4 s at the end of the shot | Accepted: the chip follows the phase of the motion; the check of the second facing falls on the last frames before the cut. The tick line of the check stays for 3 s |
| 131 to 156 (accepted) | Low: while the robot drives, the parked gripper sits over the front corner of the empty tote and reads as hooked over its rim | Accepted: stow pose of the arm, the fingers are above the rim; the collision check on every 10th frame reports no contact in scene C |
| 204 to 276, 486 (accepted) | Low: two "gap" frames with one label, later with two labels | Accepted since pass 4: the label of a frame is drawn while its frame is the active target |
| 605 to 612 (accepted) | Low: in the full-screen head camera shot the gripper is seen from behind and covers the middle of the bottle at the release | Accepted: the head camera looks at the gripper from behind; cap and base of the bottle are in view |
| 1027 to 1145 (accepted) | Low: in the final pan the robot stands still with both arms held towards the shelf and "Verify" lit | Accepted: the scene ends at the third shelf with the report; the robot holds its last pose while the camera pans |

### Scene A (89 frames, two reviewers; 0 high, 1 medium, 5 low; nothing changed)

| Frame | Defect | Fix |
|---|---|---|
| 588 to 589 (accepted) | Medium: the full-screen head camera shot opens on a carried carton with no jaws seen on it; the carton is cut by the lower edge | Accepted: looked at on frames 586 to 612. The carton comes into the head camera view from below, held by the right gripper, whose jaws are behind the carton as the head camera sees it in the first two frames; from frame 594 the jaws are seen on the carton |
| 649 to 660 (accepted) | Low: in the wide shot of the full pick face the base is cut by the lower frame edge | Accepted: the shot is framed on the pick face, the head and both arms; no grasp or placement is cut |
| 142 to 155 (accepted) | Low: at 1x speed the robot yaws quickly just before the cut | Accepted: not a turn on the spot. The robot drives a 0.75 m arc into the rack aisle at the 0.8 m/s of this drive, which is about 61 degrees per second |
| 311 to 313 (accepted) | Low: the chips go from "Act" to "Perceive" at the cut; no "Verify" for the stock tote step | Accepted: the scene shows "Verify" for the pick face ("Pick face full") and for the orders; the tote draw has no check of its own |
| 684 to 767 (no defect) | Low: the reviewer reads the grey tote on the camera side as the stock tote and so sees it on the right position | No defect: the stock tote is the blue tote labelled "Stock" on the left position, drawn there by the left arm; the grey tote on the right position is the empty second tote |
| 1236 (accepted) | Low: in the head camera inset the picker's head is cut by the upper edge | Accepted as in pass 6: the inset is the view of the head camera, which looks down at the bench |

Not settled from one frame per second, checked with the text timeline instead: the lower third "The robot picks eligible
products; people handle the rest and the exceptions." is on screen for more than 3 s (text check: no text under 3 s).

### Scene B (84 frames, two reviewers; 0 high, 1 medium, 8 low)

The frames of this pass still showed the tray shot from above and behind the robot. The medium row and the first low row
repeat the finding of pass 5 and are covered by its fix (the quarter orbit, frames 552 to 699 rendered again).

| Frame | Defect | Fix |
|---|---|---|
| 564 to 612 | Medium: seen from above and behind, both grippers and the tray are hidden under the robot's head and shoulders at the grasp | Fixed with the camera change of pass 5 (quarter orbit); the grasp inside the shelf bay is seen with both grippers only in the head camera inset |
| 636 to 696 | Low: only the right gripper is seen on a tray wall while the tray is set on the carrier | Same camera change: from the rear quarter both grippers are seen on the tray walls |
| 193 to 252 (accepted) | Low: the staff figure behind the pallet is cut by the upper frame edge | Accepted since pass 3: the shot is framed on the robot and the roll cage; the figure stands at the back wall |
| 446 to 516, 972 to 996 (accepted) | Low: while the robot drives with a case or the tray on the carrier, both arms are held at the sides, elbows outside the outline of the base | Accepted: with a load on the carrier the forearms cannot lie forward over the cover. The collision checks of scene B (every 10th frame and every frame) report no contact with a shelf; the aisle is 1.50 m wide |
| 193 to 300, 446 to 492 (accepted) | Low: a white board on the pallet reaches past the end of the pallet | Accepted: a layer pad lying on the pallet; it overhangs the end of the pallet |
| 49 to 696 (accepted) | Low: the "lights at reduced level" of the task cannot be recognised, the store is lit evenly | Accepted and listed under Simplified: every second ceiling lamp is off and the exposure is lower than in the other scenes; the picture is kept bright enough to read the dark parts of the robot |
| 866 to 950 (accepted) | Low: during "7 Verify" the right arm stays stretched towards the shelf while the left arm is folded back | Accepted: the right arm holds its pose beside the placed case while the head camera checks product, quantity and position; it touches nothing |
| 1210 to 1212 (accepted) | Low: the chip "Verify" and the tick "Empty tray: cleared" come about 0.2 s before the grippers open over the container | Accepted, not changed: the tick comes when the tray is inside the container; the grippers open on the last frame of the shot |

## Pass 8: the owner's finding, hands and products passing through products and shelves

The owner of the repository watched the videos of the first version and reported that a product that is put on a shelf
nearly passes through the product already standing there, and that the hands catch products and the shelves. Passes 1 to 7
had not reported this. Two reasons: the reviewers saw one frame per second and the moments are short, and the collision check
of the engine does not know products, a carried product or the shape of the fingers. It had been described more broadly than
that; the README now carries the correction.

Measured on the first version with the intersection measure that was written for this pass (`tools/intersect.js`, every
frame, depth above 4 mm; results in `scene-a-intersections-before.json`, `scene-c-intersections-before.json`,
`scene-b-intersections.json`):

| Scene | Frames with a contact | Deepest | Largest items |
|---|---|---|---|
| A | 193 of 1293 | 63.2 mm | Carried carton inside the neighbouring cartons of the oats facing, in the close head camera shot (frames 599 to 610 and 652 to 658, 57 to 63 mm); fingers and the last arm link inside cans (frames 912 to 950, up to 29 mm) and bottles (frames 1104 to 1119, up to 25 mm); carried carton, fingers and gripper inside the shelf board at 0.86 m (up to 17 mm) |
| C | 117 of 1098 | 49.5 mm | Carried carton inside its neighbours (frames 287 to 289 and 385 to 388, up to 50 mm); fingers inside the restocked bottles (up to 26 mm) and, for 51 frames, inside the bottle beside the leaning one (13 mm); fingers inside cans (16 mm) |
| B | 186 of 1251 | 57.2 mm | See the README ("Intersection measure, note"); scene B is not changed in this pass |

Causes and fixes in scenes A and C:

| Cause | Fix |
|---|---|
| The route of a carried product ended 3 cm in front of its place with the hand still turning, so the product swung through its neighbours | The product is turned and lifted at a point 15 cm in front of the shelf, then it moves straight in and down; the hand leaves the same way |
| A joint move between the stowed pose and the shelf, or from the handover to the tote, swung the hand forward through the shelf front | The arm first goes to a point in front of the shelf and reaches the product on a line; it folds back in two joint steps, chosen so that the finger tips reach least far forward |
| 17 mm between facings is less than the thickness of a finger (22 mm beside the product) | 35 mm between the products of the facings in which the arms work (38 mm for the water bottles of scene A); the place behind a product that an arm takes is empty. Stated under Simplified in the README, because the task asks for about 17 mm |
| The gripper opened 24 mm wider than the product before a grasp | 18 mm wider |
| Scene C: a finger does not fit between a leaning bottle and the bottle it leans on | The crooked bottle is set down turned by 32 degrees and 30 mm short of its place; the arm takes it again from the front and turns it straight |

After the fixes (`scene-a-intersections.json`, `scene-c-intersections.json`): scene A 41 frames with a contact, deepest
9.0 mm; scene C 20 frames, deepest 9.7 mm; no carried product inside another product. The remaining contacts are listed in
the README and are accepted, not fixed. Engine errors 0; the recorded arm solutions replay without a new solution (A 3360,
C 2278 calls); collision check, turn check, clearance check and bench check were run again. Scenes A and C were rendered
again in full (scene C is now 1238 frames, 4 fewer) and the combined video was built again (4094 frames).

Fingers against the walls of the totes (`tools/totewall.js`, every frame, written in this pass after a reviewer's remark on
the carry pose): scene C no cut; scene A no cut except in frames 295 to 297, the three frames after the left gripper lets go
of the rim of the stock tote (up to 39 mm below the rim). That rim hook is unchanged from the first renders; not fixed.

Superseded by this pass: the accepted row of scene C in passes 4 and 7 about the lean of the crooked bottle (6.4 degrees),
and the sentence in "Where the loop ended" that none of the accepted findings is a product or hand passing through an object.
That sentence was true of the reviewers' lists and not of the videos.

Review of the new renders (249 frames at full size, three independent AI reviewer runs per scene, frame lists from
`tools/review_frames.py` plus the shelf work frames named below): 0 high, 0 medium, 13 low. Nothing was changed after it.
Scene B was not rendered again and no reviewer looked at it again.

### Scene A (121 frames of the new render, three reviewers; 0 high, 0 medium, 7 low; nothing changed)

Frames: one per second, every on-screen text, the first and last frame of every shot, every 12th frame of the ranges in which
an arm works at a shelf or a tote (frames 420 to 704, 900 to 1064, 1100 to 1141) and the frames of the remaining contacts of
the measure. No reviewer reported a hand, finger or carried product passing through a product, a shelf board, a tote wall or
the robot. The reviewers note that contacts of a few millimetres cannot be judged at the size of the grippers in the wide shots.

| Frame | Defect | Fix |
|---|---|---|
| 528 (accepted) | Low: the grip on the carried carton cannot be read in this frame; the open left gripper lies beside the carton and the jaws of the right gripper are hidden behind the left forearm | Accepted, as in passes 6 and 7: the frame is the handover between the arms; the carton hangs between the jaws in the frames before and after it |
| 540 to 552 (accepted) | Low: the label "Stock" on the tote is cut by the lower frame edge | Accepted: the same framing as in the first renders; the shot is framed on the arms and the shelf, the label is read in the frames before |
| 756 to 767 (accepted) | Low: the corner caption lies across the rear corner of the robot's base after the robot has backed away | Accepted: the same framing as in the first renders; the caption is complete, the arms and the shelf are free |
| 898 to 972 (accepted) | Low: product tops of the shelf row behind the camera fill the lowest tenth of the frame | Accepted: the camera looks over the opposite shelf row, as in the first renders; the action is not hidden |
| 1068 | Low: a faint "PET bottle" label shows in the head camera inset for a single frame, about one second before the two detection frames appear | Not fixed. The same frame of the first renders shows it too (found by comparing the two renders after this report); it is not a result of the correction |
| 1092 to 1100, 1180 to 1184 (accepted) | Low: with both forearms pointing at the shelf, the finger tips end at the front of the carton row below the bottles with no visible gap; no finger is seen inside a carton | Accepted: these are the points in front of the shelf that the arms now go to before a grasp and after it; the measure on every frame reports no contact in these frames |
| 1308 to 1340 (accepted) | Low: the picker sets the second bag on the bench near the parked robot | Accepted since pass 6: the clearance check measures at least 1.31 m between the centre of the figure and the outline of the base |

### Scene C (128 frames of the new render, three reviewers; 0 high, 0 medium, 6 low; nothing changed)

Frames: as for scene A; the shelf work ranges are frames 226 to 403, 505 to 603, 620 to 791 and 834 to 851. No reviewer
reported a hand, finger or carried product passing through a product, a shelf board, a tote wall or the robot.

| Frame | Defect | Fix |
|---|---|---|
| 131 to 156 | Low: in the carry pose during the drive the open fingers hang at the front rims of the two totes; from the camera it cannot be told whether a finger is in front of a wall or in it | Checked with `tools/totewall.js` on every frame: no finger or arm link cuts a tote wall in scene C. The pose is the stow pose of the first renders |
| 286 (accepted) | Low: at the first handover the open left gripper covers the place where the right gripper holds the carton | Accepted, as in passes 6 and 7: one frame of the handover between the arms; at the second handover the grip is seen |
| 486 to 592 (accepted) | Low: the "gap" frames in the head camera inset enclose the whole facing, in which products stand further back; only the front place is empty | Accepted: the frame outlines the facing whose front place is empty, as in the first renders |
| 612 to 632 (accepted) | Low: the base of the bottle that was set down crooked reaches a little past the front edge of the shelf board | Accepted and stated under Simplified: the bottle stands 30 mm in front of its row, with 18 mm of its 66 mm base over the edge of the board; that is the fault the robot then corrects |
| 656 to 668 (accepted) | Low: when the frame "crooked: recover" appears, the wrist and forearm of the right arm hide the lower part of the bottle inside it | Accepted: the bottle is seen free and turned in frames 620 to 632 before the frame appears, and free inside the frame from frame 680 |
| 1142 (accepted) | Low: the first frame of the roadmap card shows the background and the caption only | Accepted: the card text fades in, as in the first renders and in scene A |

## Pass 9 (28 December 2026): scene B, cases through cases, the shelf board, the container and the roll cage wall

After pass 8 the owner of the repository asked for the same correction of scene B.

The measure was extended first, because a shelf-ready case is not a product box (`tools/intersect.js`): for the arms a case
is its four walls and its content (a finger that holds a wall between the jaws does not count, a finger through a wall does);
the cases on the shelves and on the roll cage are obstacles; a case that stands on the carrier is checked against the site
and the other cases while the robot moves; a carried object is checked against the base, the lift column and the chest
equipment of the robot. All six result files were written again with the extended tool. The counts of pass 8 above (193 and
41 frames for scene A, 117 for scene C, 186 for scene B) are those of the tool as it was then; with the extended tool scenes
A and C have one more item, one frame in which the carried carton touches the box of the chest equipment (scene A frame 481,
7.0 mm, before and after pass 8; scene C frame 262, 4.0 mm, before pass 8 only). Scene A now reads 194 frames before and 42
after pass 8, scene C 118 before and 20 after.

Measured on scene B as it was rendered until then (`scene-b-intersections-before.json`): contacts in 421 of 1251 frames,
deepest 80.7 mm.

| Frames | Contact | Deepest | Cause | Fix |
|---|---|---|---|---|
| 369 to 379 | The carried case and the damaged case on the roll cage | 57 mm | The case was moved sideways to its carrier position with its front still 7 cm inside the roll cage | The damaged case stands 0.16 m deeper on the roll cage; the hands pull the case back to 0.385 m in front of the centre of the base (0.42 m before) before the sideways move |
| 544 to 882 | The cases on the carrier and the front edge of the shelf board at 0.52 m | 14 mm | The robot stopped 2 cm in front of the shelf board, and the cases on the carrier reach 33 mm past the front of the base | The robot stops 8 cm in front of the shelf board; both arms reach 6 cm further, for which the lift stands 8 cm lower (the hands are then higher against the shoulders) |
| 612 to 621, 801 to 812 | The tray, then the new case, and the cases beside their place on the shelf | 81 mm | The sideways move between the shelf position and the carrier position was made with the front of the tray or case still 8 cm inside the row | The tray is pulled back until it is clear of the row and only then moved sideways; the new case is moved in front of its place and then straight in |
| 570 to 581, 851 to 864 | The outer finger of each gripper and the side wall of the case beside the worked position | 46 mm | 17 mm between the cases is less than the thickness of a finger (22 mm) | The two cases beside the worked position stand 45 mm from it; the hands go to a point in front of the shelf, then straight in, and come out the same way. Stated under Simplified in the README |
| 702, 703 | A finger and a wall of a case on the carrier | 9 mm | The hands went from the tray on the carrier to the new case on a joint move | The hands go on straight lines to a point 6 cm in front of the grasp and from there to the walls of the case |
| 1041 to 1111 | The tray on the carrier, then in the hands, and the front wall of the collection container | 24 mm | The robot stops 1 cm in front of the container and the tray reaches 33 mm past the front of the base | The front wall of the container is 0.33 m high, lower than the carrier plate (0.355 m) |
| 279 to 305 | The outer finger of the right gripper and the wire wall at the right side of the roll cage; the last arm link touches the wall | 5 mm through the wall | The roll cage stood with its 720 mm side to the aisle, its right wall 0.23 m from the centre line of the robot. The walls are drawn as bars and are not boxes of the collision check or of the measure, so neither saw the contact. Found with `tools/cagewall.js`, written after a reviewer of the first render of this pass could not tell whether the right gripper was in front of the corner post of the roll cage or in it | The roll cage stands with its 800 mm side to the aisle (800 x 720 mm), its right wall 0.31 m from the centre line of the robot. The left wall and the front are where they were. Scene B rendered once more |
| 399 to 444 | The case, in the hands and then on the carrier, and the lower level of the roll cage | 3.7 mm, under the 4 mm that the measure reports; found with the threshold lowered to 1 mm | The robot stopped 2 cm in front of the roll cage | The robot stops 4 cm in front of it; the arms reach 2 cm further with the lift 6 cm lower |

After the fixes (`scene-b-intersections.json`): no contact in 1252 frames, none at four samples per frame (5005 samples),
and none with the threshold lowered from 4 mm to 1 mm.
Walls of the roll cage and uprights of the shelf (`tools/cagewall.js`, every frame, `scene-b-roll-cage-walls-before.json`
and `scene-b-roll-cage-walls.json`): before, the contact of the table in 27 frames; after, none in 643 frames near the roll
cage. The nearest arm vertex is 56 mm from a wall (the outer finger of the right gripper, frame 444), the carried case stays
203 mm from the walls, and at the shelf the arms stay 125 mm in front of the uprights.
Engine errors 0; the 424 recorded arm solutions replay without a new solution. Collision check of the engine: 0 hits on every
10th frame and on every frame. Turn check: the five turns of scene B keep at least 0.222 m margin. On-screen texts: 35, none
under 3 s. Base clearance: no contact; 0.08 m to the shelf board, 0.04 m to the roll cage, 0.01 m to the collection container.
Staff figure: never nearer than 1.62 m to the outline of the base. Carrier check: the working arm stays at least 81 mm from
the neighbouring case or tray (74 mm before). Scene B was rendered again in full (1395 frames, as before; the speed factors
of the shots changed with the motions) and the combined video was built again (4094 frames). That was done twice in this
pass: after the correction of the case motions, and once more after the roll cage was turned. All values above are those
of the final state.

Corrected in this pass besides the scene: the carrier values said that the case fronts are 64 mm past the front of the base
outline. Measured on the drawn case they are 33 mm past it (0.46 m from the centre of the base); the old value was taken
from the hand position, which is 30 mm in front of the centre of the case. `tools/wrist.js` now reads the case position
from the scene, and it takes the width profile of the gripper from the fingers and the last two arm links only (with all
arm vertices the elbow of the folded arm fell into the slices; the largest widths stay 77 mm and 99 mm). The count of arm solutions in `reach/README.md` was that of the first renders and now gives the final state.

### Scene B, first render of the pass (139 frames, three reviewers; 0 high, 1 medium, 3 low)

Frames at full size, lists from `tools/review_frames.py` (one per second, every on-screen text, every card) plus every 12th
frame of the case work (frames 302 to 446, 555 to 865 and 1019 to 1214). Three independent AI reviewer runs, each with a
third of the frames, the checklist, the specification excerpt and the list of accepted items; none had seen the scene code.
No reviewer reported a visible intersection. One remark without a severity led to the last row of the table above: at
frames 276, 300 and 448 a reviewer could not tell whether the right gripper was in front of the corner post of the roll
cage or in it; the measurement written for it found the contact with the wire wall.
The other places that a reviewer could not decide from the frame are answered by the measure, which reports no contact in
them: the inner fingers over the cartons of the case (314 to 350), the rear top corner of the carried case near the
shoulder block (362 to 374) and near the lift column (396 to 446, 804 to 807), the finger tips of the left gripper above
the case on the carrier during the drive (492, 516), and the right gripper beside the empty tray (540 to 555).

| Frame | Defect | Fix |
|---|---|---|
| 866 to 948 | Medium: in "7 Verify" the robot's right arm lies between the camera and the case that was placed; the reviewer saw only fragments of that case at about x 940 to 1010 | Measured (`tools/visible.js`, `scene-b-verify-visibility.json`): the case is at x 1020 to 1208, y 455 to 626 of the picture, right of where the reviewer placed it. From frame 887 to the end of the shot 34 of 35 points on its open top and 15 of 20 points on its front are free of the robot; the right gripper hangs in front of its left front corner. Four other camera positions were tried in stills (in the aisle at the robot's right, and three from above); none shows the placed case more clearly in a row of like cases, so the camera stays. Not changed; kept as a low item: the main picture does not mark which case is checked, the inset does |
| 819 to 864 (accepted) | Low: in "6 Place the case" the far gripper is hidden behind the case and the near arm in the main picture | Accepted: the inset shows both grippers at the case in these frames |
| 1079 to 1151 | Low: the event box "1 open exception: damaged case, handed to the team" ends 8 to 12 px above the head of the staff figure | Fixed: the box starts 0.4 s later (frame 1081 instead of 1072), when the figure has walked on; it stays for 3.1 s |
| 1157 to 1164 (accepted) | Low: in the full-screen head camera shot the robot's own cover and the lip of the carrier hide the grippers in the first frames | Accepted: the head camera looks down past the cover; the grippers and the tray are in view from frame 1166 |

### Scene B, second render of the pass, the final one (147 frames, three reviewers; 0 high, 0 medium, 3 low; nothing changed)

After the roll cage was turned, scene B was rendered again in full and looked at again in full: frames at full size, lists
from `tools/review_frames.py` plus every 12th frame of the case work and the frames around the event box (1078 to 1098).
Three independent AI reviewer runs, each with a third of the frames (49 each: 1 to 555, 556 to 972, 996 to 1394), the
checklist, the specification excerpt and the list of accepted items; none had seen the scene code. No reviewer reported a
visible intersection of a finger, gripper, arm, case or tray with a case, the shelf, the roll cage, the carrier, the
container or the robot. All on-screen texts were read and match the specification word for word; the corner caption is on
every frame; the event box does not cover the head of the staff figure (13 px between them at the nearest).

| Frame | Defect | Fix |
|---|---|---|
| 193 to 264 (accepted) | Low: the staff figure behind the pallet is cut by the top edge of the frame (head and shoulders outside in 193 and 204, the head at the edge until 264); it is whole from 288 | Accepted: the camera of this shot frames the robot and the roll cage; the figure stands in the middle ground and is not the subject. Not changed in this pass |
| 723 to 735 (accepted) | Low: while both grippers close on the case on the carrier, the lower third "Prepared light cases first. Two-arm handling towards 10 to 12 kg is an engineering target." covers the lowest corner of the case and the carrier plate under it | Accepted: the inset shows both grippers at the case in these frames, and from frame 747 the case is above the lower third |
| 950 (checked, no defect) | Low: reported as the inset already showing the aisle while the robot in the main picture still faces the shelf | Checked on the frame: at 950 the inset still shows the shelf row, as in 948; the view along the aisle is that of frame 972, where the robot has turned. What changes at 950 is the step: caption 4.4x, status "Act", step chip "8 Clear and hand over". The camera goes on without a cut, as the shot list states for its entries 9 and 10 |

Places that a reviewer named as too close to decide from the frame, each answered by the measures, which report no contact
there: the tip of the left gripper beside the top corner of the damaged case (324 to 350); the tip of the right gripper on
the line of the front corner post of the roll cage (276 to 300; `tools/cagewall.js`: nearest distance of an arm to a wall
56 mm); the front of the case on the carrier at the lower level of the roll cage (420 to 446); the finger tips of the left
gripper above the carried case during the drive (492, 516); the right gripper beside the empty tray and its neighbour
(579 to 612); the tray beside the lift carriage (636 to 698); the outer finger of the left gripper in the gap beside the
new case (819 to 864); the right gripper above the side wall of the tray on the way to the container (1019, 1020). The
reviewers state that contacts of a centimetre or two cannot be judged at full-frame size; the numbers are those of
`tools/intersect.js` and `tools/cagewall.js`, with the limits given in the README.
The combined video was built again from the same frames; it was checked with ffprobe and not looked at again frame by frame.

### Still pictures of 28 December 2026

The owner asked for a set of pictures from each video. The 21 pictures (seven per scene, `stills.md`) show video frames
from free camera positions, so they were looked at as pictures of their own.

First look: one independent AI reviewer run opened the 21 pictures of the first version of the set at full size, each with
the sentence that is published with it; 0 high, 5 medium, 37 low. It found no certain intersection, no camera inside an
object, no object cut open by the near plane, and the corner caption complete and readable on every picture.

| Picture of the first version | Finding | What was done |
|---|---|---|
| Scene A, `two-arm-order-picking` (frame 1010) | Medium: the sentence said that both arms work at the shelf; one arm is at the shelf, the gripper of the other is hidden behind the robot | Sentence and file name corrected (`order-picking-at-lunch-peak`): one arm reaches into the shelf |
| Scene A, `totes-at-the-packing-bench` (frame 1300) | Medium: the right gripper appears under the worktop of the bench and over one of its legs, which reads as a collision; not decidable from the picture | The bench check on every frame (`scene-a-bench.json`) reports no contact of the arms with the legs, the lower shelf or the cardboard stack. The arm does hang in front of the bench below the height of the worktop in its carrying pose, so the picture was replaced by a frame in which the robot turns to the bench and the arm is in free space (`order-totes-to-the-packing-bench`; frame 1250, after the second look frame 1262) |
| Scene B, `new-case-into-the-shelf` (frame 830) | Medium: the weakest picture; only one arm and the lift column in view, cardboard backs fill the lower left | Taken again at frame 800 from the aisle at the robot's right (`new-case-to-the-shelf`): both grippers at the case, the free position on the shelf and the empty tray on the carrier are in view |
| Scene B, `verify-the-placed-case` (frame 940) | Medium: the sentence said that the robot has moved back and looks at the placed case; the head is cut by the top edge and the arm hides the place | Taken again from further back and higher, with the whole robot (`verify-at-the-shelf`); the sentence names what is in view and does not claim that the placed case can be told from its neighbours |
| Scene C, `bottle-handover-between-the-arms` (frame 556) | Medium: no handover in the picture; one gripper holds a bottle above the stock tote, the other is at the water facing | Sentence and file name corrected (`bottle-above-the-stock-tote`) |
| Scene A, `hub-overview` (frame 100) and `pick-face-full` (frame 690) | Low: a weak overview (small robot, the blank back of a shelf row in the middle); the sentence of the second said "stands in front" while both grippers are at the shelf | Both replaced: `drive-to-the-pick-face` (frame 385) and `hub-at-lunch-peak` (frame 800) |
| Scene B, `case-onto-the-carrier`; scene C, `carton-into-the-gap`, `crooked-bottle-corrected`, `stockout-found`, `aisle-ready` | Low: the sentence names something that the picture does not show clearly (the left carrier position, the stock tote, the bottle standing crooked, the robot in front of the empty facing, the end of the round) | Sentences corrected; two file names changed (`bottle-set-straight`, `aisle-near-the-end-of-the-round`) |
| Most pictures | Low: places where a finger or an arm overlaps an object in the view and the depth cannot be read (given as undecided), parts of the robot or of an object cut by the edge of the picture, converging verticals of the wide angles | Not changed. None of the 21 frames lies in a frame range in which the measure reports a contact; the pictures show video frames from another side, with the limits of the measure given in the README |
| Scene B, `case-grasp-seen-from-the-roll-cage` and two others | Low: the chest plate of the robot carries the marking "BOTSHARE" | Not changed: it is part of the robot model of the page and is in the videos as well |

A triangle-level check of the arm vertices against every drawn part of the site, bars and furniture legs included, was
tried for these pictures and dropped: it did not pass its own controls (with one version of its rule, points in free space
above the shelf boards read as inside a solid). It is not part of the evidence and no result of it is used. Drawn parts
without a box in the checks are covered only where a tool was written for them, as the README states.

Second look: another reviewer run opened the 13 pictures that were new or had a new sentence after the first look; 0 high,
4 medium, 33 low. No clear intersection in any picture, the caption complete on all.

| Picture | Finding | What was done |
|---|---|---|
| Scene A, `order-totes-to-the-packing-bench` (frame 1250) | Medium, two items: the packing bench named in the sentence is only a strip at the right edge; the head of the robot lies over the body of the picker, and a pick shelf fills the left third | Taken again at frame 1262 from the end of the bench: the worktop is in the foreground at the right, the picker stands apart from the robot, both grippers are in view |
| Scene C, `carton-into-the-gap` (frame 300) | Medium, two items: the camera is very close to the shelf, bottles and cans fill the left 40 % of the picture; neither a gap nor a held carton can be seen | Taken again from the other side of the robot and renamed `carton-to-the-muesli-facing`: first at frame 264, after the third look at frame 290 (see below) |
| Scene B, `verify-at-the-shelf`; scene C, `bottle-set-straight`, `stockout-found` | Low: the sentence could say more exactly what is in view (the lowered arm, the open gripper, where the empty facing is) | Sentences corrected |
| Scene A, `stock-tote-from-the-reserve-rack` | Low: the tote already stands on its riser, so the drawing motion cannot be seen | Not changed: the reviewer calls the sentence acceptable; in the video the tote reaches its place 20 frames after this frame |
| Most pictures | Low: 16 places given as undecided overlaps (a finger tip over a tote wall, a case corner at a board of the roll cage, a gripper at the front edge of a shelf) and parts cut by the edge of the picture | Not changed, for the reason given in the table of the first look |
| Whole set | Low: 10 of the 13 pictures show the robot from behind or from the rear quarter, and in most the base is cut by the bottom edge; little variety for a public page | Taken up in one picture: the one at the packing bench now shows the robot from the front quarter. Otherwise not changed: the robot faces the shelf it works on and the aisle is 1.5 m wide, so a camera in the aisle stands behind or beside the robot |

Third look: a reviewer run opened the five pictures changed after the second look (two taken again, three with a new
sentence); 0 high, 1 medium and 10 low rows in its table (the first line of its result file says 11). No cut line in any
place it calls undecided; caption complete on all five.

| Picture | Finding | What was done |
|---|---|---|
| Scene C, `carton-to-the-muesli-facing` (frame 264) | Medium: the carton on its way is in view, but the gripper that holds it is hidden behind the forearm of the other arm, so the carton reads as hanging under the forearm, and the grey spare tote in the foreground can be taken for the stock tote | Taken again at frame 290 from a nearer position on the same side: the carton is in the gripper of the placing arm in front of its facing, the free place at the front of the row is in view. In the video this is the moment after the handover: the left arm has brought the carton up from the stock tote, the right arm sets it into the facing |
| Scene A, `order-totes-to-the-packing-bench` (frame 1262) | Low: a gripper is drawn over the rim of the blue tote behind the green one (undecided); only the label "Order B" can be read; the robot is seen from behind and above | Not changed: frame 1262 is in no contact range of the intersection measure, and the reviewer keeps the picture and the sentence |
| Scene C, `bottle-set-straight` | Low: "closes" is motion that a still cannot show | Sentence corrected: "the open gripper is around the front bottle of the water facing, about to set it straight" |
| Scene B, `verify-at-the-shelf`; scene C, `stockout-found` | Low: undecided overlaps (finger tips at the front edge of a shelf board, a gripper in front of the cartons of the shelf below); a letter of a product label shows beside the caption box | Not changed |

Fourth look: a reviewer run opened the one picture taken again after the third look (`carton-to-the-muesli-facing`,
frame 290); 0 high, 0 medium, 9 low, verdict keep. The low rows are places where the depth cannot be read in a still (one
finger of the gripper is in view on the carton, the elbow stands in front of it), the robot parts in the foreground and a
note on the sentence, which was taken up ("at the muesli facing" in place of "in front of the muesli facing"). One row
asks whether the pale wrist housing of the arm is a transparency fault. An enlargement of the picture shows the shells
opaque: nothing behind them shows through, the pale look is light on their upper faces and the rings are the facets of
the mesh.

State of the picture set after the four looks: every picture was opened by a reviewer run in the image that is committed.
No look found a high item, and the last look at each changed picture found no medium item. Two sentences were changed
after the last look at their picture, following the notes of that look (`bottle-set-straight`,
`carton-to-the-muesli-facing`). The set was not looked at once more as a whole after the last changes, and no person has
looked at it.

## Where the loop ended

The task asks to repeat the pass until a full pass finds nothing. That point was not reached. The last full pass (pass 7,
259 frames) found no high defect, three medium findings and 18 low ones. Of these, the two findings on the tray shot of scene B
were fixed (pass 5); every other one was accepted with the reason given in its row. None of the accepted ones is a clipped or
overlapping text, a wrong caption or time overlay, a product or hand passing through an object, a missing robot part or a
missing deck step. Event overlays, lower thirds, notes and tick lines stay for at least 3 seconds by the text check; a status
chip can be lit for a shorter time when its phase is short. The accepted medium findings of passes 6 and 7 are two single
frames in which a grip cannot be read (a handover between the arms in scene C, a carton coming into the head camera view in
scene A) and the distance of the picker from the parked robot in scene A, which the clearance check measures as 1.31 m.
The work stopped here because of the time limit of the task, not because a pass came back empty. The reviewers are AI runs
on sampled frames.

Added with pass 8: the sentence above about a product or hand passing through an object was true of the reviewers' lists
and not of the videos. The owner of the repository saw such intersections in the first renders; pass 8 measures them,
corrects scenes A and C and lists what remains. Pass 8 looked at the new renders of scenes A and C only (0 high, 0 medium,
13 low). It is not a full pass over all three scenes, and it did not come back empty either. No person has watched the new
renders.

Added with pass 9: scene B was corrected, rendered twice and looked at in full after each render (139 and 147 frames, three
reviewer runs each). The look at the final render found 0 high, 0 medium and 3 low items and no visible intersection. It is
a look at scene B only: scenes A and C were not looked at again, and their contacts of up to about 1 cm remain. A pass over
all three scenes that finds nothing was not reached. No person has watched the new render of scene B, the rebuilt combined
video or the still pictures.
