# Review checklist for one grocery workflow video (frames at 1920 x 1080)

You review rendered frames of a simulation visualization video of a mobile two-arm robot (OpenAMRobot 2.0) working in a grocery site.
Look at every frame listed for your scene at full size (Read tool on each PNG; do not skip frames) and report defects. Be strict but only report what you can actually see.

## What every frame must satisfy

1. Corner caption bottom left on every frame: "OpenAMRobot 2.0, simulation visualization, Nx speed" (N is a number such as 1, 2.5, 4.4). Missing, cut off or covered caption is a defect.
2. No overlay is cut off by the frame edge. No two overlays overlap each other (clock and chip top left, event overlay under it, step chip lower left, lower third above the caption, head camera inset top right with its label "Head camera view, simulated", the row of status chips Perceive / Decide / Act / Verify (and Recover) under the inset, green tick lines under the chips, small note boxes with a leader line, panels).
3. Text is readable, spelled correctly, British English, no em dashes, no prices, no retailer or product brand names (invented plain labels such as OATS, RICE, PASTA, TEA, COCOA, MUESLI, BEANS, CORN, SOUP, PEAS, WATER, APPLE are fine), no cycle time figures, nothing described as tested, certified or deployed.
4. The robot: at a grasp or a placement the grippers, the product and the robot's head are in frame (in close shots the base may be cut by the frame edge; say so if the head, a gripper or the product is cut off or hidden).
5. Objects never pass through each other in a visible way (gripper through a shelf board, product through a tote wall, arm through the robot body or a shelf, robot through furniture). Carried objects look level and sit between the gripper jaws, not floating beside them.
6. No object floats in the air or is visibly sunk into the floor or a shelf.
7. People appear only as simple neutral figures without faces, not close to the camera and not cut off by the frame edge in a distracting way; an overlay must not cover a figure's head.
8. Camera: no frame where the main subject is hidden behind a shelf or another object, no camera inside an object (large flat clipped surfaces filling part of the frame), no black or empty frames (title and roadmap cards are dark by design).
9. The head camera inset (top right, orange frame) shows a plausible view from the robot's head; a detection frame in it sits on the object it names.
10. Title card (dark background, orange accent) and roadmap card (dark background, heading "Next on the roadmap, in design", two bullet lines and one small line) are complete and not cut off.

## What to write

Write your result as a markdown table to the output file named in your task, one row per defect:

| Frame | Where in the frame | Defect | Severity (high, medium, low) |

- Frame is the file name number (for example 00444).
- If the same defect covers a run of frames, give the range (for example 00444 to 00516).
- High: breaks one of the rules clearly (cut-off or overlapping text, wrong text, object passing through another, subject hidden).
- Medium: visible composition or plausibility problem a viewer would notice.
- Low: cosmetic.
- After the table add one line: "Frames viewed: N" with the number of frames you actually opened, and a short list of the on-screen texts you read (so they can be compared with the script).
- If you find nothing in a frame, do not list it. If you find no defect at all, write "No defects found" above the "Frames viewed" line.
- Do not edit any other file. Do not render anything. Do not commit or push.
