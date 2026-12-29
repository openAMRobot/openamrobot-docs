---
title: OpenAMRobot 2.0 design
tags: [builder, integrator, developer]
status: planned
description: The OpenAMRobot 2.0 development cycle in one place, hardware architecture, general arrangement, stability model, decisions taken and inputs still open.
---

<section class="oamr-hero oamr-hero--compact"><div><span class="oamr-status oamr-status--planned">Design in progress · development cycle 2</span><h1>OpenAMRobot 2.0 design</h1><p>Hardware architecture, general arrangement and stability model of the dual-arm mobile manipulator in design since 21 September 2026. Current dates and status: the roadmap, snapshot 29 December 2026.</p><div class="oamr-actions"><a class="oamr-button oamr-button--primary" href="hardware-architecture/">Hardware architecture</a><a class="oamr-button" href="general-arrangement/">General arrangement</a><a class="oamr-button" href="mass-and-stability/">Mass and stability</a><a class="oamr-button" href="dark-store-simulation/">Dark-store simulation</a><a class="oamr-button" href="digital-twin/">Digital twin</a></div></div><img src="https://avatars.githubusercontent.com/u/175850144?v=4" alt="OpenAMRobot logo"></section>

**For:** builders, integrators and developers who need to know what the next robot looks like before the hardware exists.

**Canonical source:** the owning repositories listed below and the OpenAMRobot 2.0 plan set kept by the project leads. This section explains the design and records its status; it does not replace repository files, supplier evidence or the manufacturing release.

!!! warning "Design proposal, not a released robot"
    Every drawing and number in this section is a design proposal awaiting measured inputs. Nothing here is a build instruction, and no safety claim follows from a diagram being published.

!!! tip "Run it: the Digital Twin rc.1"
    The whole 2.0 robot runs in simulation today: [Start here with the Digital Twin rc.1](digital-twin/rc1/index.md).

## What OpenAMRobot 2.0 is

OpenAMRobot 2.0 keeps the existing differential-drive mobile platform and adds a lift column carrying two [OpenArm 2.0](https://docs.openarm.dev/) arms, an NVIDIA Jetson compute module (hardware rev 4.6 issue 7 of 28 December 2026, an interim release, PRELIMINARY, not for build: configuration A1, the standard build, is the Seeed reComputer Robotics J4011 with a Jetson Orin NX (module and carrier SKU to be confirmed); configuration B1 is the Jetson AGX Thor Developer Kit; never both) and an STM32-based base controller. The lift column stands on a two-position base plate and moves the arm axis between 990 and 1340 mm above the floor (owner decisions of 7 and 8 December 2026 with the full-robot CAD of 6 December 2026; the earlier design value was 1000 to 1350 mm). Three configurations are kept apart: Option A, the production configuration described here; Option B, the existing lab robot with its ZD motors and drives on the STM32 controller (the bench path); and the version 1 robot, that lab robot on its current Teensy stack. No 2.0 robot is built, and no bench result exists for any configuration at the audit cutoff of 8 December 2026.

| Area | What this section documents | Owning repository |
|---|---|---|
| Hardware architecture | Connection model of compute, base controller, drives, power, sensors and arms (BOM Issue 7.14 reference snapshot, superseded in part; parts lists in force: the procurement BOM of 7 December 2026 and the row record BOM 7.17-F of 3 December 2026, a design issue, on the Hardware roadmap page) | [openamr-platform-hw](https://github.com/openAMRobot/openamr-platform-hw) (BOM to be published with the electrical release) |
| General arrangement | Upper-body layout, height stack and configuration IDs; drawings regenerated from the option B CAD | [openamr-platform-hw](https://github.com/openAMRobot/openamr-platform-hw) and [openamr-upperbody-hw](https://github.com/openAMRobot/openamr-upperbody-hw) |
| Mass and stability | The F2S stability and stopping model: mass budget, centre of gravity, tipping margins, stopping distance | [openamr-platform-hw](https://github.com/openAMRobot/openamr-platform-hw) |
| Arms and manipulation | OpenArm 2.0 integration, device packages, fake-hardware baseline | [openamrobot-manipulation](https://github.com/openAMRobot/openamrobot-manipulation) |

## Decisions recorded so far

Recorded means written in the decision addendum of the plan set (P-03); the revision is given with each decision.

| Decision | Value | Date |
|---|---|---|
| Drivetrain | Two ZLTECH ZLLG80ASM250-L-B hub motors with brakes, one ZLAC8015D V4.2 driver, 200 mm wheels | 21 September 2026 |
| Battery | 8S1P EVE LF105 LiFePO4, 25.6 V, 105 Ah, in two removable trays of 4 cells in the rear side pockets, joined by the series link PWR-018; Daly 150 A BMS on edge in the right side gap; Daly 20 A charger through SB50 | 2 and 3 November 2026, recorded in P-03 revision 20.4 item 28 (the earlier 25 percent position of revision 18.2 is superseded) |
| Base camera | Orbbec Gemini 336L, housing centre on the old camera centre, 142.5 mm above the floor, `base_camera_link` (0.387, 0, 0.046) from `base_link`, front-panel opening about 126 x 36 mm; up-tilt `bt05`, `bt10` (baseline) or `bt15`; two wrist cameras | 16 October 2026, recorded in P-03 revision 19.4 (CAD Rev B) (front-mounted camera first decided 23 September 2026) |
| Upper-body mounting (option B) | DOLD Hexalift V4 lift column, 350 mm stroke (530 mm retracted, 880 mm extended), 240 mm side fore-aft, on a 10 mm aluminium base plate on the 294 mm deck (top face 304 mm) with two column positions, centre (`bp000`) and +50 mm (`bp050`); MISUMI HFS6-60120 arm profile, 340 mm, on a 10 mm adapter plate on the column top; OpenArm arm mount point 180 mm ahead of the column axis, y = ±31 mm | 9 October 2026, recorded in P-03 revision 18.9 item 18 |
| Column position | Column axis 330 mm behind the 780 mm chassis front edge: x = +0.060 m from `base_link` at `bp000` and +0.110 m at `bp050`; OpenArm J1_A mount points at x = +0.240 m and +0.290 m | 12 October 2026, recorded in P-03 revision 19.0 |
| Navigation LiDAR | SLAMTEC RPLIDAR S3 (S3M1-R2) on the existing MMP.07 A1 bracket with the 17.5 mm printed spacer MMP.07.00.00.002, no standoffs; beam 222.05 mm above the floor; `lidar_link` (0.330, 0, 0.124) from `base_link`, yaw pi | 12 October 2026, recorded in P-03 revision 19.0 items 13 and 19 |
| Near-field sensors | Four MaxBotix MB7060 ultrasonic sensors in the front and rear edge holes (27.5 mm, y = ±0.130 m, 91.4 mm above the floor); two TF-Luna ToF cliff sensors in the front and rear centre holes (22.0 mm; new rear hole); frames `us_front_left`, `us_front_right`, `us_rear_left`, `us_rear_right`, `tof_front`, `tof_rear` | 12 October 2026, recorded in P-03 revision 19.0 |
| IMU | ICM-42688-P at `imu_link` (0.0544, 0, 0.1210) m from `base_link`, yaw -90 degrees, WHO_AM_I 0x47; the MPU6500 is the Gate A unit only. Board: TDK EV_ICM-42688-P on SPI4, no click shield | 12 October 2026, recorded in P-03 revision 19.0; board and SPI4 from P-03 revision 20.2, 1 November 2026 |
| BOM issue | The procurement BOM of 7 December 2026, a purchasing list for both drive options (submitted by the electrical owner; not reviewed or approved by the project lead; two rows contradict owner decisions; questions on it are open since 8 December 2026), with the row and drawing record OpenAMRobot 2.0 hardware BOM 7.17-F, a design issue that is not final: no harness cut, power-on or motion release. BOM 7.17-G of 7 December 2026 is an engineering candidate with the same 146 rows and no new drawing. It carries Option A (the main layout) and Option B (the existing lab robot, the M1-Legacy bench path), and removes the safety relay and contactors, the inductive lift stop sensors with the flag rod and the external 24 V DC-DC converters; the ultrasonic sensors are MaxBotix MB1240, the hub motors are ZLLG80ASM250-L-B2, and the E-stop and RESET operators have open order codes in BOM 7.17-F (the procurement BOM names 22 mm units; the full-robot CAD has 19 mm operator placeholders). Owner decisions of 7 December 2026, not in this BOM issue yet: a 24 V DC-DC converter supplies the hub-motor brakes (the part is to be named in the BOM); a stop removes power from traction, both arms and the lift (the drawings still show a traction-only stop and are under correction); the lift is supplied directly from the battery bus and references on the Hall sensors inside its column and its limit switches at the top and bottom positions; the upper body follows the full-robot CAD of 6 December 2026 with a 60 x 60 mm arm post, which supersedes the upper-body mounting, shoulder height, head camera and chest rows of this table where they differ (530 mm is the retracted lift, 520 mm, plus the 10 mm plate that carries the arm post, confirmed by the owner decision of 8 December 2026; arm axis 990 mm above the floor with the lift retracted and 1340 mm extended; the lift has no fixed stop points, its position comes from the Hall sensors, with limit switches at the top and bottom end positions, owner decision of 8 December 2026; the software datums and their named stops are to follow). Wheel geometry (owner decision of 7 December 2026): the full-robot CAD is the source, with tyre centres at +200.6 and -200.6 mm, track 401.2 mm and tyre diameter 199.8 mm; the software models are to follow. Rows of this table that state earlier values are dated and kept as the record. Earlier issue: 7.15 of 9 November 2026 | 3 December 2026, with the owner decisions of 26 November to 8 December 2026 |
| Shoulder height | 1000 mm at the retracted lift (304 + 530 + 166) to 1350 mm fully extended (304 + 880 + 166), at the OpenArm arm mount point; lift height is joint state, calibrated stops `L1000`, `L1175`, `L1350`; maximum assembled height 1700 mm (the robot may be lower, never higher; this is not shoulder height) | 9 October 2026, recorded in P-03 revision 18.9 item 18 |
| Head camera | Stereolabs ZED Mini on the lift carriage, lens 60 mm ahead of and 223 mm above the arm mount point, pitch 15 to 35 degrees down in 5 degree steps, baseline 30 degrees (`hp30`) | 9 October 2026, recorded in P-03 revision 18.9 item 18; lens position and baseline pitch changed 28 October 2026, P-03 revision 20.0 items 15, 17 and 18; lens 60 mm by owner decision of 8 November 2026, P-03 revision 20.4 item 28 |
| Chest and second E-stop | Chest, from the bottom up: Falcon FLDL-i150x15-W head light, a 10 mm gap, Getac ZX80 tablet in portrait only on a fixed portrait mount (positions are placeholders until M-09; owner decision of 2 November 2026); second E-stop, the same Schneider XB4BS8445 with ZBE-102 as the base button, on top of the moving adapter plate behind the arm post, button up, cable through the lift cable chain (owner decision of 2 November 2026, register SAFETY-PROCUREMENT; E-01 revision 1.8 wires its two NC channels and the spare NO through the lift energy chain on continuous-flex cable; the W09 cable is pending with the electrical owner, P-03 rev20.6 D-33); panel fuse F-PANEL feeds the Getac and the head light | 28 October 2026, P-03 revision 20.0 item 24; gap and E-stop position changed 2 November 2026; E-01 revision 1.8 (8 November 2026); not built or accepted |
| Configuration IDs | Column `dold_v4_350`, `tl3_400`; base plate `bp000`, `bp050`; head pitch `hp15` to `hp35`; base tilt `bt05`, `bt10`, `bt15` | 9 October 2026, recorded in P-03 revision 18.9 item 18 |
| Speed | Base speed ceiling 0.5 m/s until the measured stop acceptance (stop tests at 0.2, 0.3 and 0.5 m/s, limit 0.15 m; designed, not measured); 1.5 m/s stays the analytical command ceiling | 8 November 2026, P-03 revision 20.5 item 29 (decision D-07); 1.5 m/s: 28 September 2026, P-03 revision 18.2 |

## Inputs still open

- Weighed mass of the existing chassis (the model uses steel volume from CAD).
- ZLTECH data: allowable radial load per motor and the dynamic rating of the brake.
- Hub-motor bracket design. The track is decided from the full-robot CAD (401.2 mm, owner decision of 7 December 2026); open: the confirmation of the values against the CAD by the mechanical owner and the update of the software models.
- Supplier CAD: lift-column hole patterns, OpenArm J1_A plate outline and the orientation of the chassis deck pattern.
- The stability (F2S) rerun for option B at full lift on both base-plate positions.
- Confirmation that the arms can be supplied without the OpenArm body.

When an input closes, the page that depends on it is updated and its verification date changes.

## How to comment

Open a thread in [GitHub Discussions](https://github.com/orgs/openAMRobot/discussions) or use the feedback link at the bottom of any page. Design decisions are taken by the project leads and recorded in the plan set; a merged documentation page is not itself a decision.
