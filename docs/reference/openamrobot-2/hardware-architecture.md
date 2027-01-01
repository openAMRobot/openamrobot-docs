---
title: Hardware architecture (BOM Issue 7.14 reference snapshot)
tags: [builder, integrator, developer]
status: planned
description: The OpenAMRobot 2.0 electronics, compute, base controller, drives, power, sensors and arms in one table, as a BOM Issue 7.14 reference snapshot (P-03 revision 20.4), superseded in part; the parts lists in force are the procurement BOM of 7 December 2026 and the row record BOM 7.17-F of 3 December 2026, a design issue, on the Hardware roadmap page.
---

# Hardware architecture (BOM Issue 7.14 reference snapshot)

![Rendering of the OpenAMRobot 2.0 design from the front](../../assets/robot/openamrobot-2-front-three-quarter.png){ width="300" }

![Rendering of the OpenAMRobot 2.0 design from the rear, showing the lift column and its cable chain](../../assets/robot/openamrobot-2-rear-three-quarter.png){ width="300" }

*Renderings of the OpenAMRobot 2.0 design (14 December 2026), front and rear: mobile base, lift column with its cable chain, and two OpenArm 2.0 arms. They are renderings of the design, not photographs; the robot is not built yet. For the parts in 3D, with numbered components and build stages, open the [exploded view](/assets/roadmap/exploded.html).*

**Canonical source:** the OpenAMRobot 2.0 development BOM and evidence register maintained by the platform lead. It is an internal working document that is not yet committed to a repository; it will be published in [openamr-platform-hw](https://github.com/openAMRobot/openamr-platform-hw) with the electrical release. This page follows BOM Issue 7.7 of 12 October 2026 and P-03 revision 19.0 items 13 to 19; the rows for the safety chain, power, IMU and operator panel are updated to the plan set of 1 November 2026 (P-03 revision 20.2, E-01 revision 1.6, M-01 revision 19.7, BOM Issue 7.14). E-01 revision 1.8 of 8 November 2026 is now the baseline in force: since revision 1.6 it moves the second E-stop to the top of the moving adapter plate, keeps K1/K2 to the GX11CAC only and changes design text (fuse blocks, compute, cable slot, CTL-017 and a part of the wireless charging, which is superseded); precharge, the regen clamp, the ZLAC8015D boot configuration, brake gating, fuse blocks FB-A and F-CHG and the W09 cable stay pending with the electrical and firmware owner (P-03 rev20.6 D-22 to D-25, D-28, D-33). BOM Issue 7.15 of 9 November 2026 adds the lift foot screws LFT-008 and the arch backing plate MEC-022 and changes 21 rows; this table was not re-checked against it. A revision number is not evidence: the safety chain is not built or physically accepted. Components follow the availability rule: in stock at two or more suppliers.

**Applies to:** OpenAMRobot 2.0, development cycle 2. For the robot that has been built and driven, see the [current hardware architecture](../openamr-platform-hw/concepts.md).

!!! warning "Hardware rev 4.6 issue 8 (30 December 2026): interim release, PRELIMINARY, not for build"
    CAD and documents. Nothing was cut, printed, built, wired, powered or measured by the design team. The stop circuit is not approved, so no powered work is allowed. The arms have no holding brakes: both stay supported and without power until the electrical lead has confirmed their joint limits and they are set; no voltage goes on the lift plug before its motor pins are measured. The six warnings of issue 8 are in the [release statement](https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/RELEASE.md). Compute: configuration A1, the standard build, is the Seeed reComputer Robotics J4011 with Jetson Orin NX 8 GB on the carrier CAR-01; configuration B1 is the Jetson AGX Thor Developer Kit with an RSD-300B-24 converter; never both in one robot. Host link: Ethernet, cable C106. All field buses are CAN. Charging is manual only, through the SB50 inlet; there is no wireless charging now or later (owner ruling of 27 December 2026). The Thor option kit (rear USB, Ethernet, DisplayPort, external Wi-Fi antennas) is a separate option on B1 and is on hold. The release status table and the payload limits are on the [Hardware roadmap page](/assets/roadmap/hardware.html#rev46), devices and wiring on [Electronics and wiring, rev 4.6 issue 7 (PRELIMINARY)](electronics-and-wiring.md); the table below is history.

**Current state (1 January 2027)**

| Area | State | Next |
|---|---|---|
| Software | v2.0.0-rc.2 was published on 28 December 2026 as a [pre-release](https://github.com/openAMRobot/openamrobot-release/releases/tag/v2.0.0-rc.2) in openamrobot-release | v2.0.0 |
| Hardware | rev 4.6 issue 8 of 30 December 2026, interim release, PRELIMINARY, not for build | the next issue with the answers of the electrical lead (joint limits, lift plug, SB50 colours, energy chain, breaker access) and of the makers |

Milestones (owner plan of 30 November 2026; the plan of 5 December 2026 has the same dates): M1, 8 January 2027: first physical drive of the base. M2, 15 January 2027: whole robot with arms and lift. v2.0.0 target: 22 January 2027 (at the latest 29 January 2027). OpenAMRobot 2.0 Pro with four-wheel swerve drive: planned, ready by mid-April 2027.

**Where it is on the robot:** see the parts in 3D in the [exploded view](/assets/roadmap/exploded.html) of the interactive roadmap (numbered parts and the build stages), and the parts lists and power distribution on its [Hardware page](/assets/roadmap/hardware.html). The roadmap shows an illustrative model built from CAD and tables.

!!! warning "Superseded in part since the 7 December 2026 snapshot"
    State of 8 December 2026: this page is a reference snapshot of BOM Issue 7.14 and is kept as history. Hardware rev 4.6 issue 7 lists a safety relay PNOZ s3 and the contactors K1 and K2; the electrical lead decides the open points (OP-478). As of 8 December 2026 the newest BOM document was the procurement BOM of 7 December 2026, a purchasing list for both drive options. The row and drawing record is BOM 7.17-F of 3 December 2026, a design issue that is not final (no harness cut, power-on or motion release); both are on the Hardware page of the [roadmap](roadmap.md). Changed by the owner decisions of 26 November to 7 December 2026 and not edited into the table below: a stop removes power from traction, both arms and the lift, a 24 V DC-DC converter supplies the hub-motor brakes, the lift is supplied directly from the battery bus and references on the Hall sensors inside its column and its limit switches at the top and bottom positions, and the upper body follows the full-robot CAD of 6 December 2026 with a 60 x 60 mm arm post (owner decisions of 7 December 2026; BOM 7.17-F and its drawings are to follow); the retracted lift is 520 mm with the 10 mm plate that carries the arm post on its top, and the lift has no fixed stop points: its position comes from the Hall sensors, with limit switches at the top and bottom end positions (owner decisions of 8 December 2026); the Pilz safety relay and the K1/K2 contactors are removed (now two emergency-stop buttons and two normally open relays in series, hardwired coil control without the microcontroller, precharge kept; there is no approved start, latch, stop and release sequence yet); the external 24 V DC-DC converters are removed; the inductive lift stop sensors and the flag rod are removed; the ultrasonic sensors are MaxBotix MB1240; charging is manual only, through the SB50 connector at the rear, and there is no wireless charging now or later (owner ruling of 27 December 2026); the 2.0 firmware moves fully to STM32, with Option A (ZLAC8015D and hub motors) as the main layout and Option B (the existing lab robot with its ZD motors and drives) as the bench path (M1-Legacy); the version 1 robot is that lab robot on its current Teensy stack.

    State at the audit cutoff of 8 December 2026 (03:52 UTC). The procurement BOM of 7 December 2026 is submitted by the electrical owner and is not reviewed or approved by the project lead; BOM 7.17-G of 7 December 2026 is an engineering candidate with the same 146 rows as BOM 7.17-F and no new drawing. The wheel geometry follows the full-robot CAD (owner decision of 7 December 2026: track 401.2 mm, tyre diameter 199.8 mm). The CAD of 6 December 2026 still shows the 60 x 120 mm arm post, and no updated CAD was published. The base controller firmware for both drive options is merged into an integration branch of openamr-platform-fw and host-tested in CI; it is not on the default branch. In that firmware the link to the host is micro-ROS over the board serial port, a bench link that is superseded in the hardware: rev 4.6 issue 7 connects the board to the Jetson by Ethernet (cable C106). Ethernet with micro-ROS over UDP was planned and not implemented in the firmware when it was read. The Option B image has no physical output. No bench result, unpowered or powered, exists for the version 1 robot, Option B or Option A.

!!! note "Interactive diagram withdrawn"
    The interactive connection diagram generated from BOM Issue 7 (27 September 2026) is superseded by BOM Issue 7.14 and is no longer embedded here. A new diagram is regenerated with the electrical release (F7), which also provides the schematics and harness drawings. Do not wire hardware from this page.

## The architecture in one table

| Subsystem | Selection | Notes |
|---|---|---|
| Compute | History (BOM Issue 7.14): Seeed carrier with NVIDIA Jetson Orin NX 8 GB (900-13767-0010-000); rev23 of 14 December 2026: variant A Orin on the J401 carrier, option B Jetson AGX Thor Developer Kit and an NVMe SSD; rev 4.6 issue 7 of 28 December 2026 (interim): configuration A1 Jetson Orin on the J401 carrier (Seeed reComputer Robotics J4011 in the model; D-01 named the Orin NX 8 GB), configuration B1 Jetson AGX Thor Developer Kit; module and carrier SKU to be confirmed | ROS 2 Jazzy, Nav2, perception and the arm stack |
| Base controller | Gate A: the existing Teensy 4.0 on the legacy robot (PWM drivetrain, MPU6500). Gate B: STM32H723ZG on a NUCLEO-H723ZG bench board (replaces the STM32H743 / NUCLEO-H743ZI2, P-03 rev18.5 item 14) with the ZLAC8015D over CANopen | Portable C core, same firmware contract on both targets; release path decided 6 November, Teensy behind the I8 contract is the documented fallback |
| Drive bus | CAN1, 500 kbit/s, CANopen to the ZLAC8015D V4.2 driver | Two ZLLG80ASM250-L-B hub motors with integrated holding brakes (spring-applied function and ratings pending the supplier evidence, F2A) |
| Battery bus | CAN2, 250 kbit/s, isolated, Daly 150 A BMS | 8S1P EVE LF105 LiFePO4, 25.6 V, 105 Ah: eight upright cells, cell-group envelope 314 x 140 x 210 mm (provisional) on the rear deck (25 October 2026; supersedes the 340 x 250 x 230 mm allocation). Proposed (2 November 2026, pending the battery owner's B-02 update): 4 + 4 cells in two removable side trays joined by the keyed connector PWR-018 |
| Auxiliary bus | CAN3 on the third FDCAN, reserved for upper-body actuators | CAN mapping on the STM32H723: CAN1 traction, CAN2 BMS, CAN3 reserved for upper-body actuators; no CAN3 node is assigned yet |
| Safety chain | Dual-channel E-stops (base front, and the second one on top of the moving adapter plate behind the arm post, button up, cable through the lift cable chain (owner decision of 2 November 2026, register SAFETY-PROCUREMENT), both Schneider XB4BS8445 with ZBE-102; P-03 revision 20.0 item 24), two monitored series contactors K1/K2 (Gigavac GX11CAC, selected under a sourcing exception, P-03 revision 20.3 item 27; option B does not fit the plate height, P-03 revision 20.4 item 28; LEV100H is superseded), precharge included in the design with sequencing pending, fuse and disconnect; SAFE 24 V converter MEAN WELL DDR-240B-24 for the lift and brake release | Hardware chain; firmware observes it and applies a secondary inhibit only |
| IMU | TDK EV_ICM-42688-P board on SPI4 of the STM32, no click shield (CTL-002 removed 1 November 2026, P-03 revision 20.2); `imu_link` (0.0544, 0, 0.1210) m from `base_link`, yaw -90 degrees (chip +Y forward); WHO_AM_I 0x47 at boot | Raw data published by firmware on /imu/data_raw, filtered data by the host EKF on /imu/data. The conditional adoption after a same-robot comparison on 20 November is superseded by P-03 rev19.0 |
| IMU, Gate A unit | MPU6500 on the Teensy 4.0 over I2C, on the legacy robot with the Jetson | Gate A only; not part of the OpenAMRobot 2.0 build |
| Navigation LiDAR | SLAMTEC RPLIDAR S3 (S3M1-R2) on USB, regulated 5 V rail; `lidar_link` (0.330, 0, 0.124) from `base_link`, yaw pi, beam 222.0 mm above the floor | Functional sensing, not a safety device. The Hokuyo UST-10LX is superseded |
| Base camera | Orbbec Gemini 336L, housing centre on the old camera centre, 142.5 mm above the floor; `base_camera_link` (0.387, 0, 0.046) from `base_link` (CAD Rev B, P-03 revision 19.4); front-panel opening about 126 x 36 mm | Up-tilt configurations `bt05`, `bt10` (baseline) and `bt15`; shared with docking |
| Near-field sensors | Four MaxBotix MB7060 ultrasonic sensors in the front and rear panel edge holes (27.5 mm, y = ±0.130 m, 91.4 mm above the floor), each on its own STM32 UART; two Benewake TF-Luna ToF cliff sensors in the front and rear panel centre holes (22.0 mm; the rear hole is new), one UART each | Frames `us_front_left`, `us_front_right`, `us_rear_left`, `us_rear_right`, `tof_front`, `tof_rear` |
| Head and wrist cameras | Stereolabs ZED Mini on the lift carriage, pitch 15 to 35 degrees down (exact interface pending the supplier mapping), one camera per gripper | Calibrated as a set with the base camera |
| Arms | Two OpenArm 2.0 arms with grippers, CAN-FD | On the lift carriage; shoulder 1000 to 1350 mm at the OpenArm arm mount point, 180 mm ahead of the lift-column axis on a two-position base plate. The column axis is 330 mm behind the 780 mm chassis front edge: x = +0.060 m from `base_link` at `bp000` and +0.110 m at `bp050`, so the OpenArm J1_A mount points are at x = +0.240 m and +0.290 m. The complete robot must remain at or below the 1700 mm assembled-height envelope |
| Operator panel | Getac ZX80 tablet (8 inch, 234 x 149.8 x 17.6 mm, 590 g, IP67, USB-C PD), on a fixed portrait mount on the chest, portrait only (owner decision of 2 November 2026); powered from F-PANEL with the Falcon FLDL-i150x15-W head light below it (P-03 revision 20.0 item 24; the Getac ZX10 is superseded 28 October 2026) | Non-authoritative; no actuation path |

## Navigation LiDAR (P-03 revision 19.0, items 13 and 19)

The OpenAMRobot 2.0 navigation LiDAR is the SLAMTEC RPLIDAR S3 (model S3M1-R2). It replaces the RPLIDAR A1 of the existing robot. Its pose, beam height and role are in the table above.

| Item | Value |
|---|---|
| Data link | USB to the Jetson through a USB to UART adapter |
| Driver | `sllidar_ros2` at 1,000,000 baud; publishes `/scan` in frame `lidar_link` |
| Supply | Regulated 5 V rail: 4.9 to 5.2 V, ripple at most 150 mV, start current 1.2 A, running current 0.45 A typical. There is no 12 V rail and no separate 24 V LiDAR branch |
| Mounting | Existing MMP.07 A1 bracket and its 10 mm standoffs plus a 7.1 mm spacer plate. The S3 scan plane is 30.55 mm above its bottom face, so the beam sits at the same height as the A1 beam. 4 x M2.5 mounting, screw engagement at most 4 mm |
| Frame | `base_link` is at the drive-axle midpoint, 98.0 mm above the floor. Gate A unit (RPLIDAR A1 on the existing robot): x 0.335, z 0.18 |
| Body filter | `scan_body_filter_real.yaml` from v0.0.1, kept unchanged for the S3 |
| Scan window | Fully open, no translucent cover |
| Backup | RPLIDAR S2E, only if the S3 is unavailable |

## What changes when the BOM changes

The table follows BOM Issue 7.14. When a later BOM issue or P-03 revision changes a value, this page is updated in the same pull request as the other pages that state it. A page carrying an older BOM issue than the register is out of date; report it through the feedback link rather than editing values by hand.

## Next

[General arrangement](general-arrangement.md) shows where these components sit on the robot.
