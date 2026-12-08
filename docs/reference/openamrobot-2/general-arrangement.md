---
title: General arrangement
tags: [builder, integrator]
status: planned
description: Upper-body arrangement of OpenAMRobot 2.0, option B, lift column on a two-position base plate, arm profile and arm mount point, height stack, configuration IDs and the decisions behind the layout.
---

# General arrangement

**Canonical source:** the platform CAD in [openamr-platform-hw](https://github.com/openAMRobot/openamr-platform-hw) and the upper-body CAD in [openamr-upperbody-hw](https://github.com/openAMRobot/openamr-upperbody-hw). Drawings are derived from the platform STEP model, the supplier CAD of the lift column and the official [OpenArm 2.0 CAD](https://docs.openarm.dev/hardware/openarm-2.0/general/); when any of them changes, the drawings are regenerated.

**Applies to:** OpenAMRobot 2.0, upper-body mounting option B, decided on 9 October 2026 and recorded in P-03 revision 18.9 item 18; column position and base sensor layout from P-03 revision 19.0 (12 October 2026). Dimensions in millimetres, heights from the floor (Z = 0); x forward, y left, z up.

!!! note "Owner decisions of 7 and 8 December 2026"
    This page records the option B values of P-03 (October 2026). Newer owner decisions differ and are shown on the [roadmap pages](roadmap.md): the upper body follows the full-robot CAD of 6 December 2026 with a 60 x 60 mm arm post; the retracted lift is 520 mm and the 10 mm plate on its top carries the arm post, so the arm axis is 990 mm above the floor with the lift retracted and 1340 mm with the lift extended, at x 270 mm; the lift has no fixed stop points, its position comes from the Hall sensors, and limit switches sit at the top and bottom end positions. The stops `L1000`, `L1175` and `L1350` named below are names of the software datums, not hardware stops. P-03 and the software datums are to follow.

!!! warning "Design decision, drawings pending"
    The values below are decided, but the supplier CAD for the lift column hole patterns, the OpenArm J1_A plate outline and the chassis deck pattern orientation is still pending. The drawing set of 28 September 2026 has been withdrawn from this page; it will be regenerated from the option B CAD. Battery and electronics outlines remain placeholders until the mechanical work package (M-01) fixes them.

## Upper-body layout

| Element | Value | Why |
|---|---|---|
| Lift column | DOLD Hexalift V4, 350 mm stroke, 530 mm retracted and 880 mm extended, mounted with its 240 mm side fore-aft | Moves the shoulder between 1000 and 1350 mm for low and high work heights |
| Base plate | 10 mm aluminium on the 294 mm chassis deck, top face 304 mm; two fore-aft column positions, centre (`bp000`) and +50 mm (`bp050`). The column axis is 330 mm behind the 780 mm chassis front edge: x = +0.060 m from `base_link` at `bp000` and +0.110 m at `bp050` (P-03 revision 19.0) | The 304 mm top face is the height reference; the second position moves the arms forward for reach |
| Arm profile | MISUMI HFS6-60120 (60 mm lateral, 120 mm fore-aft), 340 mm long, on a 10 mm adapter plate on the column top, 120 mm ahead of the column front face; 844 to 1184 mm at the retracted lift | Same 6-series T-slots as the OpenArm pillar, so the J1_A plates bolt on unchanged and the official arm kinematics stay exact |
| Arm mount point | OpenArm J1_A, frame `openarm_{side}_base_link`: 180 mm ahead of the column axis, so x = +0.240 m from `base_link` at `bp000` and +0.290 m at `bp050`; y = ±31 mm, no rotation | The upstream OpenArm body (`openarm_body_link0`) is not used |
| Shoulder height | 1000 mm at the retracted lift, 1350 mm fully extended, measured at the OpenArm arm mount point | Lift height is joint state; calibrated stops `L1000`, `L1175` and `L1350` |
| Head camera | Stereolabs ZED Mini on the lift carriage, lens 60 mm ahead of and 223 mm above the arm mount point, centred at y = 0, pitch 15 to 35 degrees down in 5 degree steps (baseline 30 degrees) (P-03 revision 20.0, 28 October 2026; lens position 60 mm by owner decision of 8 November 2026; 57 mm on 2 November, 42 mm before) | Moves with the arms; the pitch bracket pivots on the lens line |
| Maximum height | At most 1700 mm for the complete assembled robot at full lift extension, including the head camera; the robot may be lower | Door and rack envelope of the target sites |
| Battery | Two removable trays of 4 EVE LF105 cells in the rear side pockets, joined by the series link PWR-018 (P-03 revision 20.4 item 28; the earlier 25 percent position is superseded) | Keeps the cells low and lets each tray come out on its own for service |
| Electronics | All inside the mobile platform; the lift carriage carries the arms and the head camera | Shorter harnesses, protected enclosure, no control electronics on the lift |
| Chest equipment | On the moving part, from the bottom up: Falcon FLDL-i150x15-W head light (158 x 17 x 20 mm, 0.32 A at 24 V), a 10 mm gap, Getac ZX80 tablet (8 inch, 234 x 149.8 x 17.6 mm, 590 g, IP67, USB-C PD) in portrait only on a fixed portrait mount, 40 mm lower than in revision 20.0 (owner decision of 2 November 2026, register TABLET-MOUNT); positions are placeholders until M-09 (P-03 revision 20.0, 28 October 2026) | The ZX80 replaces the wider ZX10, which blocked both arms during picking |
| Second E-stop | Schneider XB4BS8445 with ZBE-102, the same as the base button, on top of the moving adapter plate behind the arm post, centred in y, button up; it replaces the OpenArm kit button (owner decision of 2 November 2026, register SAFETY-PROCUREMENT; supersedes the static-column position of P-03 revision 20.0). The button cable runs through the lift cable chain; mounting and cable route to be confirmed by the electrical and platform safety owners | Reachable by a standing adult without bending at every lift position; the E-stop logic is unchanged |
| Drive and castors | Hub motors on the centre axle, four swivel castors, 52 mm total castor height | Existing platform geometry, no change to track or wheelbase |

## Height stack

| Level | Retracted lift (mm) | Extended lift (mm) |
|---|---|---|
| Chassis deck top | 294 | 294 |
| Base-plate top face (height reference) | 304 | 304 |
| Column top (304 + column length) | 834 | 1184 |
| Arm profile, on the 10 mm adapter plate | 844 to 1184 | 1194 to 1534 |
| Shoulder at the arm mount point (304 + column length + 166) | 1000 | 1350 |
| Head-camera lens line (shoulder + 223) | 1223 | 1573 |

## Configuration IDs

Every configuration ID propagates to the robot description, TF, MoveIt, camera calibration, the configuration hash and the dataset metadata. The canonical list and the model live in [openamr-upperbody-sw](https://github.com/openAMRobot/openamr-upperbody-sw).

| Axis | IDs |
|---|---|
| Column | `dold_v4_350`, `tl3_400` (fallback; lengths pending supplier data) |
| Base plate | `bp000` (centre), `bp050` (+50 mm) |
| Head-camera pitch | `hp15`, `hp20`, `hp25`, `hp30` (baseline since 28 October 2026, was `hp25`; recorded in the register, CONFIG-IDS and HEAD-CAMERA-IDENTITY), `hp35` |
| Base-camera tilt | `bt05`, `bt10`, `bt15` |

The lift stops `L1000`, `L1175` and `L1350` are calibration IDs; the current lift height is joint state, not a configuration ID.

## Next

[Mass and stability](mass-and-stability.md) explains the stability model and the rerun that option B requires.
