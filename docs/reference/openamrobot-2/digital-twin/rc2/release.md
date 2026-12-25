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
| Gazebo Digital Twin, Baseline 1 mission | **Passed in simulation**: ten first-try starts, each 8 of 8 phases, and three completed scene regressions | L2 | R1 snapshot, manifest `45b2f2f`, with operator UI `1195aac` | [qualification ledger](https://github.com/openAMRobot/openamrobot-release/pull/26/commits/804ecfc) | the later operator UI pin `283169c`; PENDING: the owners' statement on whether any R1 rerun is needed |
| Navigation (platform-sw `19c62eb`) | **Partly met.** Station alignment and single `/cmd_vel` publisher: passed. Speed and deceleration limits across layers, and station approach: **not met**. Docking: limitation. Localization: synthetic evidence only. Link loss of a running goal: **not met** | L2 | `19c62eb` | [navigation dispositions of 22 Dec](https://github.com/openAMRobot/openamrobot-release/pull/26#issuecomment-7934116199) | real hardware rates; the bench fixes (platform-sw #255, #257, #259, #260, #262) are for after rc.2 |
| Operator UI | accepted with four listed limits; **PENDING:** the link-loss test of [UI #113](https://github.com/openAMRobot/openamrobot-ui/pull/113) must pass in CI on `283169c` before publishing | L1 | `283169c` | PENDING | copy the four limits from the owners; behaviour on the robot |
| Firmware, Option A (CANopen) and Option B (PWM and encoder) | **Not met, moved to after rc.2.** rc.2 contains the Teensy source and a skeleton for the new controller without drive or safety logic | L1 | platform-fw `bb03151`, upperbody-fw `8f60a4e` | 14 Python host tests, run 43949950566 (repository to be confirmed by Evans) | any firmware on a drive; the later run 47718168699 executed no tests and is not evidence |
| Manipulation: ArmStatus and STOWED contract tests | **Deferred to after rc.2.** Physical base motion with arms fitted stays inhibited | none | upperbody-sw `a2426e0` | none claimed | the contract tests; interfaces #49 is a draft |
| MuJoCo | parity checks passed: 175 passed, 2 expected failures | L1 | upperbody-sw `a2426e0` | [run 50097635485](https://github.com/openAMRobot/openamr-upperbody-sw/actions/runs/50097635485) | |
| Isaac Sim | rc.2 claims only the **import and USD checks** with overlay `1723230` (636 checks, 0 failures). **No physics result.** Physics validation moves to after rc.2 | L1 | `a2426e0` with overlay `1723230` | [run H](https://github.com/openAMRobot/openamr-upperbody-sw/issues/180#issuecomment-7896642599) | any physics in Isaac Sim |
| Hardware design files in the archive | **For reference only: not for purchase and not for build.** A current package follows after rc.2 | none | | | everything physical |
| Clean install on a fresh Ubuntu 24.04 machine | earlier run on manifest `73df76d` passed to install; two of the `scn01_drive` runs failed and are reported as they are. **PENDING:** one more independent run on manifest `52ac8f3`, because the installer changed | L2 | | [first receipt](https://github.com/openAMRobot/openamrobot-release/pull/26#issuecomment-7921495187) | the run on `52ac8f3` |
| Whole archive | **PENDING:** independent acceptance of the final ZIP and its SHA-256 | | | | |

## Archive

- File name and tag: PENDING.
- SHA-256: PENDING. A hosted build of the packaging head recorded `e531c89d06b717e686b1cedc2b6c5e5cd738a91626631a57823ebd5af48ca9e5` with 3,458 files ([packaging pull request 28](https://github.com/openAMRobot/openamrobot-release/pull/28)). It is not final: the release owner asked for one more exclusion (a supplier-model archive in the mechanical CAD folder), so the archive is rebuilt and a new SHA-256 is recorded here only after the independent acceptance.
- Nine internal Drive links in the pinned sources were accepted for rc.2 and are removed on main.

## Known limitations

- The operator UI link-loss behaviour: a running navigation goal is not cancelled when the UI link is lost. In simulation on the frozen candidate the robot drove on and reached the goal 12.8 s later. The proposed contract is in [interfaces #51](https://github.com/openAMRobot/openamrobot-interfaces/issues/51) and is not accepted. The initial target is 1.0 s at 5 Hz.
- A Stop during the forward stage of the retreat stops the base at once, but the goal ends ABORTED after about 12 s and Resume is refused until then ([platform-sw #253](https://github.com/openAMRobot/openamr-platform-sw/issues/253)).
- Station approach can stop about 4 cm short of the 0.025 m tolerance ([#201](https://github.com/openAMRobot/openamr-platform-sw/issues/201)); a cart gap of 1.00 m can make the base cut a corner ([#203](https://github.com/openAMRobot/openamr-platform-sw/issues/203)); a drive resumed after a cancel ended ABORTED in 3 of 12 launches ([#207](https://github.com/openAMRobot/openamr-platform-sw/issues/207)). The rates were measured on rc.1 candidates, not on `19c62eb`.
- Isaac Sim: the import needs the overlay ([#183](https://github.com/openAMRobot/openamr-upperbody-sw/pull/183)); finger limits are wider ([#187](https://github.com/openAMRobot/openamr-upperbody-sw/issues/187)); friction and damping in the USD do not yet match the model ([#195](https://github.com/openAMRobot/openamr-upperbody-sw/issues/195)); base friction in Gazebo ([#218](https://github.com/openAMRobot/openamr-platform-sw/issues/218)).
- Known operator UI issues carried over from the bench revision: [#100 to #110](https://github.com/openAMRobot/openamrobot-ui/issues/100) (for example the top bar keeps showing Connected during link loss, and the UI shows Navigating after a reconnect for a goal that already succeeded).
- Installation: the three pinned Gazebo builds were removed from the ROS package server between 20 and 22 December. The rc.2 installer takes them from a dated ROS snapshot ([manifest #41](https://github.com/openAMRobot/openamrobot-manifest/pull/41)). A machine with an existing ROS install was not tested.
- The bench findings on the existing Release 1 robot are not rc.2 qualification: see the page "What was tested on hardware, what is simulated, what is planned" (docs PR #148, not merged yet).

## Hardware hold points

PENDING from the hardware owner. The release owner asked for all six hold points with their status. They are listed here only in the form the hardware owner and the release owner agree is public.

## Why rc.2 did not ship on 18 December

PENDING: Karthikeyan and the release owner. Facts with receipts that I can cite: the operator UI link-loss check did not pass on the frozen candidate; the first Isaac GPU import failed; the archive contained supplier models and had to be rebuilt; and the installer broke on 22 December when the Gazebo builds left the ROS package server.

## Licences, contribute and report

PENDING: copy from the [rc.1 page](../rc1/release.md) and check the OpenArm and MuJoCo attributions at the final commit.
