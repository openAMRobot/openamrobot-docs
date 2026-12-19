---
title: "What was tested on hardware, what is simulated, what is planned"
tags: [builder, integrator, developer]
status: experimental
description: A dated status table for the existing Release 1 bench robot and the 2.0 design: which functions were tested on the robot, which only in simulation or SIL, and which are planned. Not safety evidence.
---

# What was tested on hardware, what is simulated, what is planned

**Status as of 18 December 2026.** This page changes as the bench sessions go on; the date above is the last time it was checked against the bench reports and the project's decisions.

**For:** anyone who needs to know what has actually run on a robot, as opposed to in simulation or on paper.

!!! warning "Not safety evidence"
    "Tested on the Release 1 robot" means: run on one existing bench robot (Raspberry Pi 5, Teensy base, existing motors and drives) in a supervised session. It is not acceptance of anything, and not a safety result. The software Stop is not an emergency stop. **The OpenAMRobot 2.0 robot is not built yet:** nothing on this page has been tested on a 2.0 robot.

The sources are the operator's report of the 15 December 2026 bench session and the project's decisions in the bench channel up to 18 December 2026. Details and issue numbers: the page "Bring up rc.1 on a real robot (Release 1)", which is still in review. Simulation results: [rc.1 release information](digital-twin/rc1/release.md) and [Known issues and limitations](digital-twin/rc1/limitations.md).

## Base, navigation and operator UI

| Function | Tested on the Release 1 robot | Simulation or SIL only | Planned or open |
|---|---|---|---|
| rc.1 navigation stack and operator UI start on the robot | **Yes** (10 Dec, wheels off the ground; 15 Dec) | the same stack runs in the Gazebo twin | a stack that waits for scans and a start pose instead of aborting (project decision, not done) |
| Manual drive, software Stop, Resume, cancel, click-to-goal | **Yes**, on the floor, 15 Dec, with the software stop only. Stop and cancel set `/cmd_vel` to zero within about 0.1 s; the robot stopped in 0.12 to 0.16 m at 0.20 m/s | scn01_drive and the Baseline 1 mission | Resume is refused the first time ([platform-sw #236](https://github.com/openAMRobot/openamr-platform-sw/issues/236)) |
| Obstacle in the path (box, 0.20 m/s) | **Yes**: no contact in any of the test runs | scene tests | a failed goal does not stop the controller: a contact with a whiteboard happened (C4, [platform-sw #251](https://github.com/openAMRobot/openamr-platform-sw/issues/251)); first navigation fix after rc.2 |
| Waypoint queue | **Failed** at the hand-over to waypoint 2, twice | not covered | The navigator used a 20 ms action acknowledgement timeout. CPU load is a possible contributor. Acknowledgement latency was not measured ([platform-sw #254](https://github.com/openAMRobot/openamr-platform-sw/issues/254)) |
| Link loss while a goal runs (C7) | **Failed:** the robot finished the goal after disconnect | **Failed** on the frozen rc.2 candidate: autonomous navigation continued after disconnect ([simulation receipt](https://github.com/openAMRobot/openamrobot-manifest/pull/30#issuecomment-7819951821)) | [Interfaces #51](https://github.com/openAMRobot/openamrobot-interfaces/issues/51) proposes an explicit controlling-session claim and heartbeat. The initial bench target is 1.0 s at 5 Hz. The register value remains 2 s. Implementation and bench evidence are pending |
| Hardware stop button | **Fitted on 18 Dec**, according to the project lead. Test result pending | not simulated | Bench and hardware owners still need to verify the test receipt and public operating guidance |
| RPLIDAR A1 and S3 | **Yes**; the S3 needs its own power and a Standard scan mode on this Pi; its scan includes the robot's own body at some angles ([platform-sw #252](https://github.com/openAMRobot/openamr-platform-sw/issues/252)) | simulated lidar | the A1 is to be replaced by the S3 |
| New Teensy base firmware (platform-fw #95) | not yet: the bench plan for wheels-up checks and a limited floor run exists; the project lead cleared it to proceed on 18 Dec after the agreed pre-motion checks. No result reported | Renode and host tests | firmware changes one small patch at a time with a known-good fallback |
| Docking | not reported | simulated docking approach | docking server was only added after rc.1 |

## Lift

| Function | Tested on hardware | Simulation or SIL only | Planned or open |
|---|---|---|---|
| Lift actuator (Hexalift V4) | **Received.** Plug pinout being identified with a multimeter; not yet powered with the project's own controller. No motion test reported | the three stops L1000, L1175 and L1350 are simulated (scn16_lift_stops) | control by an STM32 with an H-bridge and PWM; no external proprietary controller is planned; limits, load holding and feedback to be verified before power |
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
