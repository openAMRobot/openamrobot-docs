---
title: "What was tested on hardware, what is simulated, what is planned"
tags: [builder, integrator, developer]
status: experimental
description: A dated status table for the existing Release 1 bench robot and the 2.0 design: which functions were tested on the robot, which only in simulation or SIL, and which are planned. Not safety evidence.
---

# What was tested on hardware, what is simulated, what is planned

**Status as of 23 December 2026.** This page changes as the bench sessions go on; the date above is the last time it was checked against the bench reports and the project's decisions.

**For:** anyone who needs to know what has actually run on a robot, as opposed to in simulation or on paper.

!!! warning "Not safety evidence"
    "Tested on the Release 1 robot" means: run on one existing bench robot (Raspberry Pi 5, Teensy base, existing motors and drives) in a supervised session. It is not acceptance of anything, and not a safety result. The software Stop is not an emergency stop. **The OpenAMRobot 2.0 robot is not built yet:** nothing on this page has been tested on a 2.0 robot.

The sources are the operator's report of the 15 December 2026 bench session and the project's decisions in the bench channel, and the bench reports of 18 and 22 December 2026. Details and issue numbers: the page "Bring up rc.1 on a real robot (Release 1)", which is still in review. Simulation results: [rc.1 release information](digital-twin/rc1/release.md) and [Known issues and limitations](digital-twin/rc1/limitations.md).

## Base, navigation and operator UI

| Function | Tested on the Release 1 robot | Simulation or SIL only | Planned or open |
|---|---|---|---|
| rc.1 navigation stack and operator UI start on the robot | **Yes** (10 Dec, wheels off the ground; 15 Dec) | the same stack runs in the Gazebo twin | Late initial pose can abort startup ([Platform SW #261](https://github.com/openAMRobot/openamr-platform-sw/issues/261)). [PR #262](https://github.com/openAMRobot/openamr-platform-sw/pull/262) extends the wait to 600 s and is approved, awaiting merge |
| Manual drive, software Stop, Resume, cancel, click-to-goal | **Yes**, on the floor, 15 Dec, with the software stop only. Stop and cancel set `/cmd_vel` to zero within about 0.1 s; the robot stopped in 0.12 to 0.16 m at 0.20 m/s | scn01_drive and the Baseline 1 mission | Resume is refused the first time ([platform-sw #236](https://github.com/openAMRobot/openamr-platform-sw/issues/236)) |
| Obstacle in the path (box, 0.20 m/s) | **Yes**: no contact in any of the test runs | scene tests | a failed goal does not stop the controller: a contact with a whiteboard happened (C4, [platform-sw #251](https://github.com/openAMRobot/openamr-platform-sw/issues/251)); first navigation fix after rc.2 |
| Waypoint queue | **Failed** at the hand-over to waypoint 2, twice | not covered | The navigator used a 20 ms action acknowledgement timeout. CPU load is a possible contributor. The load average of 22 to 30 was observed on 17 Dec. In 720 wheels-up measurements on 18 Dec, six acknowledgements took over 20 ms, with a maximum of 42.5 ms. A goal failed with a 20 ms timeout and completed with 100 ms; one goal still failed at 100 ms (18 Dec, 00:06, NAV11 run 3). [Platform SW #259](https://github.com/openAMRobot/openamr-platform-sw/pull/259) proposes 200 ms for [#254](https://github.com/openAMRobot/openamr-platform-sw/issues/254) and is approved, awaiting merge |
| Link loss while a goal runs (C7) | **Failed:** the robot finished the goal after disconnect | **Failed** on the frozen rc.2 candidate: autonomous navigation continued after disconnect ([simulation receipt](https://github.com/openAMRobot/openamrobot-manifest/pull/30#issuecomment-7819951821)) | [Interfaces #51](https://github.com/openAMRobot/openamrobot-interfaces/issues/51) proposes an explicit controlling-session claim and heartbeat. The initial bench target is 1.0 s at 5 Hz. The register value remains 2 s. Implementation and bench evidence are pending |
| Hardware cut-off (stop button) | **Yes, on 17 Dec at 19:05: check P1 passed** (pressed: all power off including the Pi; released: back on; recorded on video). It cuts the whole robot. A separate DC cut-off for each drive is not fitted yet; it is ordered and required before powered base motion. The hardware owner has confirmed this row | not simulated | on 22 Dec the plan is to move the button to the 24 V feed of the drives, so the wheels stop while the Pi and Teensy stay on; the button's DC rating and the combined drive current (two drives of 7.5 A) must be agreed first, so it was not rewired yet |
| RPLIDAR A1 and S3 | **Yes**; the S3 works in Standard scan mode on this Pi; its scan includes the robot's own body at some angles ([platform-sw #252](https://github.com/openAMRobot/openamr-platform-sw/issues/252)) | simulated lidar | the A1 is to be replaced by the S3. On 17 Dec a mask edit on the Pi resolved the observed zero-velocity hold. The repository change is in review in [Platform SW #260](https://github.com/openAMRobot/openamr-platform-sw/pull/260) |
| New Teensy base firmware (platform-fw #95) | **Partly, 17 Dec (and 18 Dec, also at the office)**, with the base and rc.1 navigation: 7 checks passed, 2 failed, 1 pending; not run: FW2, FW4 to FW11, NAV9, NAV10. Image `a7ef1600` hung after setup (no serial bytes); two fixes connect to the agent. With the second fix (base image `0b2d6db`) the encoder counts stayed 0 on 18 Dec when the wheels were turned by hand with the motors unplugged from the drives. **On 22 Dec the encoders counted** in the same by-hand test: on `f7e52cbc` 985 to 1047 per turn on the left and 1019 to 1023 on the right; on `fix3.3` 1017 left and 1031 right. On the previous firmware (`f7e52cbc`) the left wheel turned in reverse with no command when its motor was connected, and the left COM wire came off twice. FW4 and later are held until the cause is found and the drives have their own DC cut-off. The Teensy was returned to `f7e52cbc`. **The gyro stuck once** on `f7e52cbc` (22 Dec, 21:14 CET): the IMU reported 0.18 to 0.19 rad/s with the robot standing still and the map pose kept turning; a Teensy USB replug cleared it. If it happens again, `/imu/data_raw` is recorded for 10 s before the replug to tell frozen from drifting. On 22 Dec (motors unplugged, no driving) the bench found that the drives hold their forward and reverse inputs high and treat 0 V as "run", the opposite of what the earlier firmware assumed; a firmware fix (input left open = off, pulled to 0 V = run) is prepared for a motors-unplugged check and has not been run on the robot yet. After a Teensy USB replug the left drive showed fault code 13 on the `fix3.3` image (2 of 2); to be rechecked | Renode and host tests | firmware changes one small patch at a time with a known-good fallback |
| Docking | not reported | simulated docking approach | docking server was only added after rc.1 |

## Lift

| Function | Tested on hardware | Simulation or SIL only | Planned or open |
|---|---|---|---|
| Lift actuator (Hexalift V4) | **Yes, powered on the bench, 18 Dec at about 19:14**, shown on video: out and in. Measured: +24 V on pin 1 and 0 V on pin 8 moves it up; full stroke 350 mm; the start and stop positions were found. It was supplied directly from a 24 V mains supply, not through a lift controller. No current or speed was measured on 18 Dec. **22 Dec, unloaded, on a 24 V supply, without the 10 A fuse:** 350 mm up in 21 s and down in 21 s (about 16.7 mm/s); stopped at mid-stroke with the power off, no drift after 5 min. To be repeated with the fuse fitted and under load. The hardware owner has confirmed the 18 Dec row | the three stops L1000, L1175 and L1350 are simulated (scn16_lift_stops) | control by an STM32 with an H-bridge and PWM; no external proprietary controller is planned; current, speed, limits and load holding to be measured |
| Lift permit and fault handling | no | simulated guard and fault cases | firmware and a safety proposal, human-written |

## Arms, grasp and the rest

| Function | Tested on hardware | Simulation or SIL only | Planned or open |
|---|---|---|---|
| OpenArm 2.0 arms | no | MoveIt 2 on fake hardware, Gazebo and MuJoCo models, parity tests | hardware bring-up after the build |
| Grasp and the Baseline 1 mission | no | **RC.2 R1 passed in simulation** on frozen Upperbody `a2426e0` and manifest `45b2f2f`: ten successful first-try starts, each 8/8 phases, and three completed scene regressions ([qualification ledger](https://github.com/openAMRobot/openamrobot-release/pull/26/commits/804ecfc)) | physical grasp only through the manipulation API after the safety gates |
| Option A (CANopen drives) and Option B (existing ZBLD drivers, motors, AS5040 encoders) firmware | no powered result reported | Renode and host tests, SIL | Option B on the existing lab robot is the next step after the Teensy base firmware; Option A needs the 2.0 hardware |
| 2.0 base, lift column, upper body | not built | the whole robot in Gazebo and MuJoCo | build after the hardware hold points are closed |

## How to read this table
- "Tested" needs a record of a run on the robot. A plan, a document or a simulation is never listed as tested.
- A failure is listed as a result, not hidden.
- Changes from one session to the next are expected; the date at the top says when this was last checked.
