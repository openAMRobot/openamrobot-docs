# Grocery workflow videos and still pictures

Date: 28 December 2026. Media files only. Repository `openAMRobot/openamrobot-docs`, branch `media/grocery-videos`, parent
`c7a2f49bc08b8fb0d70903912b448e6a492a7d30` (`main`).

Three videos, their posters and 21 still pictures of OpenAMRobot 2.0 in generic grocery sites, in
`evidence/2026-12-28-grocery-videos/media/`: 27 files, 66,668,275 bytes. They are copied without change from pull request 157
(https://github.com/openAMRobot/openamrobot-docs/pull/157, commit `6302c0fb315173432b595b49c4d98ad461a56df8`), so that they do not wait for the roadmap
update of pull request 155. The scene code, the robot model, the render commands, the checks and the review record stay in
pull request 157.

Not included: the combined video (57,031,777 bytes). It repeats the three scenes, and a file of that size stays in the Git
history for good. It is meant for a video platform; the documentation reviewer asked for this decision in pull request 157.

The media lives outside the MkDocs source tree. Public use awaits a recorded human playback check and docs-owner approval of the context below.

## Videos

1920 x 1080, 24 frames per second, H.264 (yuv420p), no audio. Every frame carries the caption "OpenAMRobot 2.0, simulation
visualization".

| File | What it shows | Length | Bytes | SHA-256 |
|---|---|---|---|---|
| `grocery-01-hub-replenish-and-pick.mp4` | Hub: the robot refills a pick face from the reserve rack, then picks two orders and brings them to the packing bench | 59.88 s, 1437 frames | 19,108,961 | `6de1ee58a15dd8e9e3ec37f9b185b5642c667ff4958ff14d04489e9c4ebcd52b` |
| `grocery-02-store-case-exchange.mp4` | Store: the robot takes an empty shelf-ready tray out of the shelf and puts a full case in its place | 58.12 s, 1395 frames | 19,075,596 | `7f4a1a2c9a7456977ce4675064a7803dfb589dc9b21f02cee9251e18fab31598` |
| `grocery-03-store-morning-readiness.mp4` | Store before opening: the robot fills gaps, sets a bottle straight and reports an empty facing | 51.58 s, 1238 frames | 18,927,103 | `a0dab2e54ead3ab4014a68a987d76ef60f64d3237e6aadc4d4cc0d0ffd6ed76a` |

| Poster | Bytes | SHA-256 |
|---|---|---|
| `grocery-01-hub-replenish-and-pick-poster.png` | 540,340 | `342f851936cc374140047fed8f9067fe1c922210f1f23db0557be5666f510601` |
| `grocery-02-store-case-exchange-poster.png` | 512,430 | `0b75035069e56be8eaa71e8b496026d56b9116ef4360b4c6202bff079b8af9ba` |
| `grocery-03-store-morning-readiness-poster.png` | 508,881 | `276e5d690061ace13f41c098a47252cd9a8bdb32c20323c60db179c5b106fee0` |

## Still pictures

Folder `stills/`, 21 JPEG files, 1920 x 1080, 7,994,964 bytes in total. Each shows the state of one frame of its video from a
camera position that the video does not use, with the same caption.

| Picture | Scene, video frame | What it shows |
|---|---|---|
| `grocery-01-still-01-stock-tote-from-the-reserve-rack.jpg` | A, 270 | At the reserve rack: the left arm draws the stock tote onto its riser on the robot. |
| `grocery-01-still-02-drive-to-the-pick-face.jpg` | A, 385 | The robot drives along the aisle to the pick face with the stock tote; the reserve rack stands behind it. |
| `grocery-01-still-03-carton-into-the-pick-face.jpg` | A, 540 | Replenishing the pick face: a carton is set into its facing, the stock tote stands on the robot. |
| `grocery-01-still-04-hub-at-lunch-peak.jpg` | A, 800 | The hub from above at lunch peak: the robot in its aisle, the picker in the next one. |
| `grocery-01-still-05-order-picking-at-lunch-peak.jpg` | A, 1010 | Order picking at lunch peak: one arm reaches into the shelf, the order totes stand on the robot. |
| `grocery-01-still-06-bottle-into-the-order-tote.jpg` | A, 1150 | A PET bottle goes from the shelf into the order tote. |
| `grocery-01-still-07-order-totes-to-the-packing-bench.jpg` | A, 1262 | Consolidation: the robot turns to the packing bench with the order totes; the picker stands at the trolley behind it. |
| `grocery-02-still-01-case-grasp-seen-from-the-roll-cage.jpg` | B, 333 | Seen from inside the roll cage: both grippers take the shelf-ready case. |
| `grocery-02-still-02-case-onto-the-carrier.jpg` | B, 420 | Both arms set the case on the carrier; the roll cage stands on the left. |
| `grocery-02-still-03-drive-to-the-shelf.jpg` | B, 500 | The robot drives to the product zone with the case on the carrier. |
| `grocery-02-still-04-empty-tray-out-of-the-shelf.jpg` | B, 640 | Preparing the shelf: both arms pull the empty tray out of its position. |
| `grocery-02-still-05-new-case-to-the-shelf.jpg` | B, 800 | Both grippers lift the new case from the carrier towards the free shelf position; the empty tray stands on the carrier. |
| `grocery-02-still-06-verify-at-the-shelf.jpg` | B, 940 | Verify: the robot stands at the shelf with its head camera towards the row of cases, one arm lowered in front of it; the empty tray is on the carrier. |
| `grocery-02-still-07-tray-to-the-collection-container.jpg` | B, 1130 | The empty tray goes to the collection container; the staff figure carries the damaged case away. |
| `grocery-03-still-01-arrival-in-the-aisle.jpg` | C, 100 | Before opening: the robot arrives in the aisle with the stock tote and an empty tote. |
| `grocery-03-still-02-carton-to-the-muesli-facing.jpg` | C, 290 | First gap: one gripper holds a muesli carton at the muesli facing, about to set it into the free place at the front of the row. |
| `grocery-03-still-03-bottle-above-the-stock-tote.jpg` | C, 556 | One gripper is at the water facing on the shelf while the other holds a PET bottle above the stock tote. |
| `grocery-03-still-04-bottle-set-straight.jpg` | C, 700 | Recover: the open gripper is around the front bottle of the water facing, about to set it straight. |
| `grocery-03-still-05-misplaced-item-from-above.jpg` | C, 850 | Seen from above: the right arm reaches for a misplaced item on the third shelf. |
| `grocery-03-still-06-stockout-found.jpg` | C, 980 | The facing between the soup and the peas is empty, a true stockout; the robot stands next to it with the stock tote. |
| `grocery-03-still-07-aisle-near-the-end-of-the-round.jpg` | C, 1090 | The aisle seen along its length near the end of the round; one arm is at the shelf. |

## What a page that shows them has to say

- They are simulation visualizations made with the renderer of the roadmap pages. They are not recordings of the robot, not
  captures of the robot software (Gazebo, MuJoCo, Isaac) and not tests.
- The robot steps shown are development targets. Nothing in them was tested on hardware.
- The motion is illustrative. The speed factor of each shot is on the screen; no cycle time can be read from the videos.
- In scenes A and C small contacts of the fingers with products and shelf boards remain, up to about 1 cm.
- The robot is hardware rev 4.6 issue 6, configuration A1, an interim state of the hardware package. The pages of the site
  show the state of 14 December 2026 (rev23) until pull request 155 is merged.
- The frames under the totes (scenes A and C) and the case carrier (scene B) are concepts for the pictures, not designed parts.
- The page for captures of the robot software (`reference/openamrobot-2/digital-twin/media.md`) stays separate: it says that
  no rendered material stands in for a capture.

## Not verified

- No viewing by a person is recorded for the videos as they are here or for the still pictures. The owner watched the first renders and
  reported hands and products passing through products and shelves; the scenes were corrected and rendered again after that.
- Independent AI reviewer runs looked at sampled frames of each final video and at the still pictures. The record is in pull
  request 157.
- The files were checked with ffprobe and by checksum. They were not played in browsers or on phones.
- Physical robot behaviour, payload, grasp force, stability and cycle times: nothing of this is shown or checked.

## AI disclosure

Tool: Claude Code (Anthropic), on the instruction of the repository owner. It produced the videos, the posters, the pictures and
this text.
