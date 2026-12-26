---
title: rc.2 release information
tags: [developer, integrator]
status: experimental
description: What the OpenAMRobot 2.0 rc.2 software and simulation release contains, the evidence level of each function, the known limitations and the hardware hold points.
---

# rc.2 release information

!!! danger "DRAFT: not for publication"
    This is the first draft of 25 December 2026. Every line marked **PENDING** needs a receipt or an owner's answer
    before the page is published. Nothing here is a release decision: the decision is the release owner's, recorded in
    [openamrobot-release pull request 26](https://github.com/openAMRobot/openamrobot-release/pull/26).

**For:** anyone who needs the exact content, the evidence and the limits of rc.2.

**Canonical source:** `releases/v2.0.0-rc.2.repos` in
[openamrobot-manifest](https://github.com/openAMRobot/openamrobot-manifest), manifest commit
`52ac8f3fe0a8253654a8bff381a5fa369ff7ad24`, and the GitHub Actions runs linked below.

**rc.2 is a software and simulation release.** Physical hardware acceptance is a separate milestone. No function on this
page is accepted on a built 2.0 robot.

!!! warning "Simulation and software evidence only"
    Results here come from simulation, host tests and hosted CI. They are development evidence. They are not physical,
    electrical or safety acceptance. Failed, skipped and blocked results are listed and are not counted as passes.

## Evidence levels

| Level | Evidence required |
|---|---|
| L0 | code merged at the recorded commit |
| L1 | passing host tests |
| L2 | passing SIL or Renode results |
| L3 | signed bench record with outputs connected and no load |
| L4 | signed powered bench record with load, under the electrical owner's written session approval |
| L5 | on-robot evidence |

A function is listed at the highest level that has a receipt. "Pending" means no receipt exists.

## What is in rc.2, function by function

| Function | Result | Highest level | Exact candidate | Receipt | Not verified |
|---|---|---|---|---|---|
| Gazebo Digital Twin, Baseline 1 mission | **Passed in simulation**: ten first-try starts, each 8 of 8 phases, and three completed scene regressions | L2 | R1 snapshot, manifest `45b2f2f`, with operator UI `1195aac` | [qualification ledger](https://github.com/openAMRobot/openamrobot-release/pull/26/commits/804ecfc) | the later operator UI pin `283169c` was not in these runs. No rerun is needed for it: the test workflows do not use the operator UI, and the Platform and Upperbody pins did not change |
| Navigation (platform-sw `19c62eb`) | **Partly met.** Station alignment and single `/cmd_vel` publisher: passed. Speed and deceleration limits across layers, and station approach: **not met**. Docking: limitation. Localization: synthetic evidence only. Link loss of a running goal: **not met** | L2 | `19c62eb` | [navigation dispositions of 22 Dec](https://github.com/openAMRobot/openamrobot-release/pull/26#issuecomment-7934116199) | real hardware rates; the bench fixes (platform-sw #255, #257, #259, #260, #262) are for after rc.2 |
| Operator UI | **Accepted with known limits**, listed below. The link-loss tests for manual drive passed in CI | L1 | `283169c` | [final check with two clients](https://github.com/openAMRobot/openamrobot-interfaces/issues/51#issuecomment-7957394456), [link-loss tests, run 51701533951](https://github.com/openAMRobot/openamrobot-ui/actions/runs/51701533951) | behaviour on the robot; a running navigation goal is not cancelled when the UI link is lost |
| Firmware, Option A (CANopen) and Option B (PWM and encoder) | **Not met, moved to after rc.2.** rc.2 contains the Teensy source and a skeleton for the new controller without drive or safety logic | L1 | platform-fw `bb03151`, upperbody-fw `8f60a4e` | 14 Python host tests of the encoder calibration tool, [run 43949950566](https://github.com/openAMRobot/openamr-platform-fw/actions/runs/43949950566). The tested files are the same in the pin `bb03151` | any firmware on a drive; the later run 47718168699 executed no tests and is not evidence |
| Manipulation: ArmStatus and STOWED contract tests | **Deferred to after rc.2.** Physical base motion with arms fitted stays inhibited | none | upperbody-sw `a2426e0` | none claimed | the contract tests; interfaces #49 is a draft |
| MuJoCo | parity checks passed: 175 passed, 2 expected failures | L1 | upperbody-sw `a2426e0` | [run 50097635485](https://github.com/openAMRobot/openamr-upperbody-sw/actions/runs/50097635485) | |
| Isaac Sim | rc.2 claims only the **import and USD checks** with overlay `1723230` (636 checks, 0 failures). **No physics result.** Physics validation moves to after rc.2 | L1 | `a2426e0` with overlay `1723230` | [run H](https://github.com/openAMRobot/openamr-upperbody-sw/issues/180#issuecomment-7896642599) | any physics in Isaac Sim |
| Hardware design files in the archive | **For reference only: not for purchase and not for build.** A current package follows after rc.2 | none | | | everything physical |
| Clean install on a fresh Ubuntu 24.04 machine | **Passed** on manifest `52ac8f3`: one independent install in strict mode on a fresh virtual machine, one launch, and `scn01_drive` once (2.01 m, allowed 1.85 to 2.15 m). Two hosted strict installs passed too. Earlier runs on manifest `73df76d`: the install passed, two `scn01_drive` runs failed and are reported as they are | L2 | manifest `52ac8f3` | [install and launch](https://github.com/openAMRobot/openamrobot-release/pull/26#issuecomment-8073129732), [scn01_drive](https://github.com/openAMRobot/openamrobot-release/pull/26#issuecomment-8074251673), [hosted run 51573822789](https://github.com/openAMRobot/openamrobot-manifest/actions/runs/51573822789), [earlier runs](https://github.com/openAMRobot/openamrobot-release/pull/26#issuecomment-7921495187) | the other scenarios on the independent machine; a machine with an existing ROS install. The virtual machine ran the simulation at about 2% of real time, so `scn01_drive` took about 30 minutes |
| Whole archive | Local builds on two machines and a hosted double build gave the same SHA-256. Independent check by Nimish on 26 December: checksum, validation of 3,458 files, an identical rebuild, licences and secrets all passed, and he **accepted this archive** ([receipt](https://github.com/openAMRobot/openamrobot-release/pull/26#issuecomment-8091541008)). **PENDING:** the release owner's decision on two pictures in the operator UI that have no stated source or licence; if one is left out, the SHA-256 changes and the check is repeated | | packaging `15d1804` | [hosted build, run 51782419392](https://github.com/openAMRobot/openamrobot-release/actions/runs/51782419392) | |
| Robot learning | **Not part of rc.2.** The archive has only skeletons and a dataset check. It has no trained policy, no dataset and no training code | L0 | embodied-ai `5a08ccd` | none claimed | |

## Archive

- File name: `OpenAMRobot-v2.0.0-rc.2-source.zip`, 274,190,715 bytes, 3,458 files. Tag: `v2.0.0-rc.2`, set at publication.
- SHA-256: `e531c89d06b717e686b1cedc2b6c5e5cd738a91626631a57823ebd5af48ca9e5` ([packaging pull request 28](https://github.com/openAMRobot/openamrobot-release/pull/28) at `15d1804`). Accepted by the independent reviewer for this value (see above). **PENDING:** the release owner's decision on the two pictures. Until it is written in [manifest #43](https://github.com/openAMRobot/openamrobot-manifest/issues/43), this value is not final.
- Left out on purpose: supplier datasheets and drawings, and the old CAD assemblies of the mobile platform that contain models of bought parts (36 files in openamr-platform-hw).
- Nine internal Drive links in the pinned sources were accepted for rc.2. They will be removed on main.

## Known limitations

- The operator UI link-loss behaviour: a running navigation goal is not cancelled when the UI link is lost. In simulation on the frozen candidate the robot drove on and reached the goal 12.8 s later. The proposed contract is in [interfaces #51](https://github.com/openAMRobot/openamrobot-interfaces/issues/51) and is not accepted. The initial target is 1.0 s at 5 Hz.
- After a page reload during a goal, the operator UI does not know that a goal is running. A new goal then replaces it without a question ([UI #136](https://github.com/openAMRobot/openamrobot-ui/issues/136)). Check the robot before you send a goal after a reload.
- After a long browser freeze during a goal, the Navigation card can show "Unknown" while the robot still drives.
- Goal counters, the event log and the notifications can show several goals with the same result as one ([UI #137](https://github.com/openAMRobot/openamrobot-ui/issues/137)).
- When the simulation is stopped, `move_group` can end with a crash (exit code -11). It happens after the work is done, and the tests accept only this one crash ([upperbody-sw #147](https://github.com/openAMRobot/openamr-upperbody-sw/issues/147)).
- A Stop during the forward stage of the retreat stops the base at once, but the goal ends ABORTED after about 12 s and Resume is refused until then ([platform-sw #253](https://github.com/openAMRobot/openamr-platform-sw/issues/253)).
- **The operator UI has no authentication.** Everybody who can reach the UI port (5050) or the rosbridge port (9090) can use it: send goals, release the software stop and change Nav2 parameters. `/cmd_vel` is blocked. Use it only in a trusted, isolated network, and never open these ports to the internet ([UI #71](https://github.com/openAMRobot/openamrobot-ui/issues/71)).
- The Baseline 1 mission takes the object poses and the planning poses from simulator ground truth (`sim-oracle` profile). A pass shows that the parts work together. It is not a perception result.
- When a new navigation goal replaces a running one, Nav2 can end the new goal too, and the robot stops. Send the goal again. Seen in simulation on `19c62eb`, with operator UI commits older than the pin ([platform-sw #266](https://github.com/openAMRobot/openamr-platform-sw/issues/266)).
- Two start-up problems from rc.1 are still open: Gazebo can stop right after the start ([upperbody-sw #135](https://github.com/openAMRobot/openamr-upperbody-sw/issues/135)), and in the `firmware_sil` profile the emulated drive can stand still after a clock stall ([upperbody-sw #142](https://github.com/openAMRobot/openamr-upperbody-sw/issues/142)). If this happens, stop the launch and start it again.
- Station approach can stop about 4 cm short of the 0.025 m tolerance ([#201](https://github.com/openAMRobot/openamr-platform-sw/issues/201)); a cart gap of 1.00 m can make the base cut a corner ([#203](https://github.com/openAMRobot/openamr-platform-sw/issues/203)); a drive resumed after a cancel ended ABORTED in 3 of 12 launches ([#207](https://github.com/openAMRobot/openamr-platform-sw/issues/207)). The rates were measured on rc.1 candidates, not on `19c62eb`.
- Isaac Sim: the import needs the overlay ([#183](https://github.com/openAMRobot/openamr-upperbody-sw/pull/183)); finger limits are wider ([#187](https://github.com/openAMRobot/openamr-upperbody-sw/issues/187)); friction and damping in the USD do not yet match the model ([#195](https://github.com/openAMRobot/openamr-upperbody-sw/issues/195)); base friction in Gazebo ([#218](https://github.com/openAMRobot/openamr-platform-sw/issues/218)).
- Known operator UI issues that are still in the rc.2 pin: laser layer ([#100](https://github.com/openAMRobot/openamrobot-ui/issues/100)), joystick reverse limit ([#101](https://github.com/openAMRobot/openamrobot-ui/issues/101)), route editing ([#104](https://github.com/openAMRobot/openamrobot-ui/issues/104)), Dock button with docking disabled ([#105](https://github.com/openAMRobot/openamrobot-ui/issues/105)), rates in the Health Centre ([#108](https://github.com/openAMRobot/openamrobot-ui/issues/108)), position shown without localization ([#109](https://github.com/openAMRobot/openamrobot-ui/issues/109)), camera source and battery display ([#110](https://github.com/openAMRobot/openamrobot-ui/issues/110)), gamepad not detected ([#122](https://github.com/openAMRobot/openamrobot-ui/issues/122)).
- Fixed in the rc.2 pin, but the issues stay open until `main` has the fix: [#102](https://github.com/openAMRobot/openamrobot-ui/issues/102), [#103](https://github.com/openAMRobot/openamrobot-ui/issues/103), [#106](https://github.com/openAMRobot/openamrobot-ui/issues/106), [#107](https://github.com/openAMRobot/openamrobot-ui/issues/107).
- Installation: the three pinned Gazebo builds were removed from the ROS package server between 20 and 22 December. The rc.2 installer takes them from a dated ROS snapshot ([manifest #41](https://github.com/openAMRobot/openamrobot-manifest/pull/41)). A machine with an existing ROS install was not tested.
- The bench findings on the existing Release 1 robot are not rc.2 qualification: see the page "What was tested on hardware, what is simulated, what is planned" (docs PR #148, not merged yet).

## Hardware hold points

Status on 25 December 2026. None of the six is fully closed. The electrical design has changed since they were written, so each line says where the point stands in the current design. rc.2 is a software and simulation release: it does not release any powered motion of the base, the lift or the arms.

| # | Hold point | Status | What is still open |
|---|---|---|---|
| 1 | Stop and power drawing | Open | Redesigned in December and drawn again. Needs one more revision before anything is built from it. |
| 2 | Second fuse block and its protection | Replaced, layout open | Circuit breakers behind one main fuse are used instead. The breaker layout and its feed are not final. |
| 3 | Precharge | Open | The earlier circuit was removed. Direct switch-on is not qualified yet. Space for a precharge circuit stays reserved. |
| 4 | Charging connection | Open | Breaker position, wire protection and socket cover are not final. |
| 5 | Brake outputs of the wheel driver | Partly closed | Pin-out and voltage are documented. Brake release time and output current limit are not confirmed. |
| 6 | Wiring list and harness measurement | Open | The wiring list is a draft. No cable has been measured or released for cutting. |

## Why rc.2 did not ship on 18 December

We held rc.2 past the 18 December target because the frozen candidate still needed operator UI link-loss qualification and the source archive needed independent acceptance. The initial Isaac Sim import failed, so qualification was narrowed to import and USD checks with a simulation-tools overlay. During follow-up, the archive was rebuilt to remove supplier CAD, and a 22 December ROS package sync interrupted clean installs until the installer could fetch the tested Gazebo builds from the 16 November snapshot.

## Licences, contribute and report

| Material | Licence |
|---|---|
| OpenAMRobot software and firmware | MIT |
| OpenAMRobot hardware design sources | CERN-OHL-P-2.0 |
| OpenAMRobot documentation, including this site | CC BY 4.0 |

Third-party material keeps its own licence and notices:

- **In the archive:** [sllidar_ros2](https://github.com/Slamtec/sllidar_ros2) (BSD-2-Clause) and [micro-ROS-Agent](https://github.com/micro-ROS/micro-ROS-Agent) (Apache-2.0). A small number of configuration files in openamr-upperbody-sw are derived from Enactic OpenArm (Apache-2.0); its `NOTICE.md` lists each file.
- **Fetched by the installer, not in the archive:** [enactic/openarm_description](https://github.com/enactic/openarm_description), [enactic/openarm_ros2](https://github.com/enactic/openarm_ros2) and [enactic/openarm_can](https://github.com/enactic/openarm_can), Apache-2.0, at the same commits as in rc.1.
- **MuJoCo model:** the generator loads 16 collision meshes from [enactic/openarm_mujoco](https://github.com/enactic/openarm_mujoco) (Apache-2.0). They are not stored in our repositories.
- **ROS 2, Gazebo, Nav2 and MoveIt 2** are installed as packages under their own licences, as described on the [rc.1 page](../rc1/release.md).

The `NOTICE.md` and `LICENSING.md` files of each repository are the record.

To report a problem or to contribute, see [the rc.1 page](../rc1/release.md#contribute-and-report-issues). For rc.2, name the manifest commit `52ac8f3` in the report.
