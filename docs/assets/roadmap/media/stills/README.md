# High-resolution stills (stills 01 to 08: 14 Dec 2026, hardware rev23; 09 and 10: 4 Nov 2026)

Ten stills of the OpenAMRobot 2.0 roadmap model for the pitch deck and the site, 2560 x 1440 JPEG (quality 90), full look,
with the caption line "OpenAMRobot 2.0, roadmap model, simulation visualization" burned in at the bottom. They are renders of
the shared roadmap model (`docs/assets/roadmap/model/`), not photographs or footage of the real robot. The store scenes
are a visualization of a grocery store, not a deployment. They are not linked from the roadmap pages (page budget).

Hardware rev23 (snapshot of 14 Dec 2026): stills 01 to 08 were rendered again on 14 Dec 2026 from the regenerated model: the base
from the rev23 issue 2 CAD boxes (bridge ELB-01 rev L with the LiDAR on its tongue, cartridges ELP-L and ELP-R, deck content 4.2 mm
higher, rear tower, battery trays), compute variant A (Orin on the J401 carrier; option B is not shown), the lift foot cover and the
chest cover UPR-F01 with the orange logo of the Product Owner (word above the two lower screws, emblem below). The harness in stills
04 to 06 is PRELIMINARY: rev22 cable numbers, per variant, not confirmed by the electrical lead. Status: CAD and documents. Nothing is
cut, printed, assembled, powered or measured. The stop circuit is not approved by the electrical lead, so no powered work is allowed.
The text below that is not marked rev23 is as of the earlier renders.

Colour scheme (14 Dec 2026): stills 01 to 08 were rendered again on 14 Dec 2026 with the colour scheme of the Product Owner decision of 14 Dec 2026 (side panels black, cover with its flanges and the front and rear panels satin aluminium, printed outside parts black, every sheet metal and printed part under the cover in the brand orange; colours from the part-class rules of `model/finish.json`). Geometry is that of the 8 Dec 2026 renders. This is the target look of the robot: it is not yet in the hardware package; the drawings and the BOM of rev23 still carry the old finishes, the next hardware run brings them in line. The orange logo on the chest is not drawn (the model has no chest cover part and the repository holds no logo mark file). Stills 09 and 10 keep the colours of 4 Nov 2026. Record: `evidence/2026-12-14-colour-scheme/`.

State at the 8 Dec 2026 snapshot (the audit of 8 Dec 2026 rendered no still; stills 02 to 08 were rendered again later on 8 Dec 2026, with the on/off switch on the rear panel): the column "Model date" gives, for each file, the date of the roadmap model it was rendered
from. Stills 01 to 08 were rendered again on 7 Dec 2026 from the updated model: Option A, chassis from the full-robot CAD of
6 Dec 2026, upper body from the same CAD (own designed parts as meshes, 60 x 60 mm arm post, arms at the CAD mount, tablet and cameras as envelopes), component envelopes inside the base of the 9 Nov 2026 model, without the parts removed since (the inductive lift stop
sensors with the flag rod and its guide, the safety relay and contactors of the earlier safety chain, the external 24 V DC-DC
converters). The upper body follows the full-robot CAD of 6 Dec 2026 with a 60 x 60 mm arm post (owner decisions of 7 Dec 2026); the cable chain is a simplified shape at its CAD position, and the lift and upper-body cables are not drawn. Stills 01 to 03, 07 and 08 were rendered again on 8 Dec 2026, after the junction box on the adapter plate was lengthened by 60 mm to the arm post (owner decision of 8 Dec 2026; the CAD of 6 Dec 2026 shows the shorter box). Stills 04 to 06 do not show the upper body; a first new render of them on 8 Dec 2026 was identical to the files of 7 Dec 2026. Stills 02 to 08 were rendered again later on 8 Dec 2026 with the on/off switch of the robot (the lockable battery disconnect QS1, BOM 7.17-F PWR-004) at the horizontal centre of the rear panel (owner statement of 8 Dec 2026; the CAD of 6 Dec 2026 has it 26 mm to the left of the centre line); a new render of still 01 is identical to its file. The file names of stills 01 and 02 keep the stop names of the software datums, which are not hardware stops (the lift has no fixed stop points, owner decision of 8 Dec 2026): the lift is retracted in 01 (arm axis 990 mm) and extended in 02 (arm axis 1340 mm). Stills 09 and 10 are the store renders of 4 Nov 2026 and were not rendered again: the robot in them is the model of
that date, which still has the lift stop sensors and the flag rod. Do not use stills 09 and 10 as pictures of the current design.

What the stills do not show, state at the audit cutoff of 8 Dec 2026 (03:52 UTC). The robot in them is Option A and is not built: they are renders, and no bench
result exists for any configuration. The arm post is drawn 60 x 60 mm as decided; the full-robot CAD of 6 Dec 2026 still shows 60 x 120 mm and no updated CAD was
published at the cutoff. The wheel track is drawn at the earlier 0.400 m placeholder; the decided source is the full-robot CAD (owner decision of 7 Dec 2026: track
401.2 mm, tyre diameter 199.8 mm), a difference of 0.6 mm per side that the next model build takes over. The E-stop and RESET operators are placeholders: BOM 7.17-F
has a 19.2 mm panel design and the procurement BOM of 7 Dec 2026 (submitted, not approved) names 22 mm units. The 24 V DC-DC converter for the hub-motor brakes is
decided and has no part yet, so it is not drawn. The cable routes in stills 04 to 06 are the routing study of the roadmap model (22 of its 47 cables routed), not the
harness register of BOM 7.17-F, which is not a cut list.

| File | View | Model date |
|---|---|---|
| `01_robot_front_three_quarter_L1000.jpg` | Robot, front three-quarter, lift retracted (arm axis 990 mm) | 14 Dec 2026 (rev23, colours of 14 Dec 2026) |
| `02_robot_rear_three_quarter_L1350.jpg` | Robot, rear three-quarter, lift extended (arm axis 1340 mm): cable chain at the rear, cable duct and screen pockets with the tablet on the rear face of the post; the junction box runs under the duct to the post; the on/off switch at the centre of the rear panel | 14 Dec 2026 (rev23, colours of 14 Dec 2026) |
| `03_robot_side.jpg` | Robot, side view: second E-stop in the junction box lid on the adapter plate; the junction box runs to the arm post | 14 Dec 2026 (rev23, colours of 14 Dec 2026) |
| `04_base_cover_off_harness.jpg` | Base with the cover off, top three-quarter: side corridors, central channels, tie points | 14 Dec 2026 (rev23, colours of 14 Dec 2026) |
| `05_rear_power_module.jpg` | Rear power module close-up, as placed in the updated model (the safety relay unit and the contactors are gone; the relays that replace them have no confirmed outline and are not drawn); the on/off switch in the rear panel | 14 Dec 2026 (rev23, colours of 14 Dec 2026) |
| `06_front_bay_side_zones.jpg` | Front bay with the side zones (power left, signal right) | 14 Dec 2026 (rev23, colours of 14 Dec 2026) |
| `07_lift_column_rear.jpg` | Lift column, rear close-up: cable chain and chain supports at the rear, no cable channel beside the lift | 14 Dec 2026 (rev23, colours of 14 Dec 2026) |
| `08_exploded_view.jpg` | Exploded view by subsystem | 14 Dec 2026 (rev23, colours of 14 Dec 2026) |
| `09_store_picking_from_shelf.jpg` | Robot in the store, picking from a shelf (sim time 15.6 s) | 4 Nov 2026 |
| `10_store_at_dock.jpg` | Robot at the dock (sim time 255.9 s) | 4 Nov 2026 |

Made by `stills.js` (render modes of exploded.html and robot.html) and `stills_caption.py`: the runs of 7 and 8 Dec 2026 are recorded in
`evidence/2026-12-07-roadmap-refresh/`, the 9 Nov 2026 run in `evidence/2026-11-09-media/`, the store stills in
`evidence/2026-11-04-media/`.
