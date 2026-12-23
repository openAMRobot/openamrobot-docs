---
title: "Bring up rc.1 on a real robot (Release 1)"
tags: [developer, integrator]
status: experimental
description: What was needed to run the rc.1 navigation stack and the operator UI on the Release 1 robot (Raspberry Pi 5, Teensy base, RPLIDAR A1): dependencies, LiDAR, CycloneDDS, the UI, the startup sequence, localization and troubleshooting.
---

# Bring up rc.1 on a real robot (Release 1)

**For:** developers who want to run the rc.1 navigation stack and the operator UI on the existing Release 1 robot instead of in simulation.

!!! warning "Read this first"
    - **Not an rc.1 result.** rc.1 is a simulation-first release. Running it on a robot is outside what rc.1 was qualified for. This page records what one operator needed on one unit; it is not a procedure that the project has accepted.
    - **Floor tests happened on 15 December 2026, with the software stop only.** The first bring-up (10 December) was checked with the wheels off the ground. On 15 December manual drive, Stop, Resume, cancel and click-to-goal were run on the floor; the robot has no power switch and no independent hardware cut-off: it is powered on and off by connecting and removing a metal battery terminal by hand, with the cover open, and a small spark has been seen when disconnecting. Do not rely on pulling a live terminal as an emergency stop, and do not try to hold back a moving robot by hand or foot. Every floor test relied on the software Stop, which is not an emergency stop. The bench rules were: limited speed, no payload (the prototype weighs under 40 kg), a small supervised area with a linoleum floor, several people present, and operator and observer roles agreed before each test. The project's decision of 16 December 2026: no more floor navigation until an independent hardware cut-off is installed, verified and staffed; wheels-up tests only until then. Powered tests follow the safety approvals of the project. **Update of 23 December 2026:** the hardware stop button was fitted and tested by 17 December (check P1 passed at 19:05; it cuts the whole robot, including the Pi). The project lead reports it is working on the bench robot, and has cleared supervised, speed-limited floor testing to continue after the agreed short pre-motion checks, with the cut-off staffed and people outside the travel area. Results with the cut-off are not part of this page yet.
    - **Review.** This page is a draft until the two people who did the bring-up work have checked it: the operator who ran it and the navigation owner. It was written from the operator's written report of 10 December 2026 and the project lead's answers of 12 December 2026, and no command on it was run by the author.

## The robot this page is about

| Part | What it was |
|---|---|
| Computer | Raspberry Pi 5, Ubuntu 24.04, ROS 2 Jazzy |
| Base controller | Teensy (the Release 1 base firmware) |
| LiDAR | RPLIDAR A1 |
| Software | `openamr-platform-sw` at the rc.1 commit `2ac40702`, built in its own folder next to the old software |
| Operator UI | `openamrobot-ui` on `main` (commit `8b50f1a6` as tested) |

The old software was left untouched and switching back was rehearsed once. Do the same: build rc.1 in a separate folder.

Network names, addresses and the lab network are left out on purpose; use your own.

## What you need, and what it does not tell you

| Need | Why | Source |
|---|---|---|
| `openamrobot-interfaces` (the rc.1 manifest pins `50ed777b`) | the stop gate imports `openamr_nav_msgs` from it. The platform repository builds without it, and the stop gate then fails at import | `openamrobot_nav2/README.md` |
| `sllidar_ros2` (Slamtec, commit `34300099`, the one rc.1 references) built from source | rc.1's driver launch starts `sllidar_node`; there is no Jazzy apt package for it | operator report |
| `ros-jazzy-twist-mux` | not installed on the Pi | operator report |
| `openamrobot_gazebo` in the build | `openamrobot_docking` needs it at build time, so skipping the simulator package fails the build | operator report |
| `rosdep` initialised | on this Pi it was not, so `rosdep install` stopped at once; dependencies were resolved by comparing the `package.xml` files with the installed packages | operator report |

## LiDAR

- With the **RPLIDAR A1**, `sllidar_node` started scanning on only 2 of 9 starts. In the failing case it printed `Can not start scan: 80008002` (or `80008000`) and the node stayed alive without scanning, so `respawn` never fired. Five restarts and the `/start_motor` service did not recover it; replugging the USB cable did. The older `rplidar_ros` driver scanned on 2 of 2 launches the same day.
- **Project decision (12 December 2026):** for the A1 use `rplidar_ros` in a dedicated configuration for this robot, verify a reliable start over several cold starts, and make sure only one LiDAR driver runs. The A1 is to be replaced by an RPLIDAR S3, which uses `sllidar_ros2`.
- Without scans, Nav2 cannot start: there is no pose from AMCL and no `map -> base_link`, `global_costmap` does not activate, and `lifecycle_manager_navigation` logs "Failed to bring up all requested nodes. Aborting bringup." It does not retry. The project lead's decision is that the stack should handle missing sensors with timeouts, diagnostics and recovery; that is a planned change, not what rc.1 does.

## CycloneDDS

The full rc.1 stack fills the participant limit of CycloneDDS on the Pi: with `ROS_AUTOMATIC_DISCOVERY_RANGE=SUBNET` there are 32 participants per host and the stack uses all of them. The UI nodes and every `ros2` command-line tool then fail with `Failed to find a free participant index for domain 0`, and the command-line tools print nothing, which looks like a dead topic. Every shell that talks to the stack needs:

```bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export ROS_DOMAIN_ID=0
export CYCLONEDDS_URI='<CycloneDDS><Domain><Discovery><ParticipantIndex>auto</ParticipantIndex><MaxAutoParticipantIndex>120</MaxAutoParticipantIndex></Discovery></Domain></CycloneDDS>'
```

The project's decision is that the stack should ship its own CycloneDDS configuration with the raised limit, loaded by bring-up, the UI and the command-line tools through `CYCLONEDDS_URI`. Until that exists, set it yourself in every shell. The workspace configuration is drafted in [platform-sw #235](https://github.com/openAMRobot/openamr-platform-sw/pull/235) and the lab robot profile in [platform-sw #237](https://github.com/openAMRobot/openamr-platform-sw/issues/237).

## Build rc.1 next to the old software

**Terminal:** a terminal on the robot. **Directory:** the `ros2` folder of your rc.1 checkout of `openamr-platform-sw`, with `openamrobot-interfaces` and `sllidar_ros2` cloned into its `src/` folder.

```bash
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install --parallel-workers 2 \
  --packages-skip openamrobot_sil openamr_ui_msgs interface_install_consumer
```

On the tested unit this built 11 packages in under 2 minutes at 50 °C. The `source` of a second workspace (the old software's) was also in the operator's command; only do that if you need packages from it.

**Expected:** the build ends without errors. **Next:** the UI.

## The operator UI

1. Build the frontend on another computer. Installing Node on the Pi pulls in 412 packages. The operator built the frontend on a laptop (Node 20.17, `npm run build`), copied it over, and ran `sync_frontend_to_ros.sh` and `build_ros.sh` on the Pi. The bundle check accepted it.
2. On the Pi install `python3-flask`, `ros-jazzy-rosbridge-server` and `ros-jazzy-rosapi`.
3. Do not use the Docker route on this robot: the UI image is built from `ros:jazzy-ros-base`, which ships only `rmw_fastrtps_cpp`, so `RMW_IMPLEMENTATION=rmw_cyclonedds_cpp` has nothing to load. Docker was also not installed on the Pi.
4. Start it with the real-robot setting; the launch file defaults to `use_sim_time:=true`:

```bash
source /opt/ros/jazzy/setup.bash
# set these two to your own folders first
RC1_WORKSPACE="$HOME/openamr-platform-sw-rc1"
UI_WORKSPACE="$HOME/openamrobot-ui"
source "$RC1_WORKSPACE/ros2/install/setup.bash"
source "$UI_WORKSPACE/ros2/install/setup.bash"
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp ROS_DOMAIN_ID=0
export CYCLONEDDS_URI='<CycloneDDS><Domain><Discovery><ParticipantIndex>auto</ParticipantIndex><MaxAutoParticipantIndex>120</MaxAutoParticipantIndex></Discovery></Domain></CycloneDDS>'
ros2 launch openamr_ui_bringup ui.launch.py use_sim_time:=false
```

The UI listens on port 5050 of the Pi. The documentation's `installation.md` sources `~/openamr-platform-sw/install/setup.bash`, but the workspace is under `ros2/install`; use that path.

## Startup sequence that worked

1. Start the rc.1 bring-up for the real robot (`bringup.launch.py sim:=false`): Nav2, AMCL, stop gate, `twist_mux`, velocity smoother and collision monitor.
2. Check the scan before anything else: `/scan` must have data. If it is silent, fix the LiDAR (above) first.
3. Start the UI (above).
4. **The stop lock is on at start.** Release it with the Resume button. The first press is rejected ("action-status discovery grace period not yet elapsed") and a second press passes. The cause is not confirmed; it is tracked in [platform-sw #236](https://github.com/openAMRobot/openamr-platform-sw/issues/236).
5. Set the start pose (below). Only then expect navigation.
6. Test manual driving with the wheels off the ground: forward, left, right and stop worked. **Reverse is clamped to zero by design** (decision D-19, `velocity_smoother` `min_velocity: [0.0, 0.0, -0.5]`).

After a reboot nothing starts by itself: the robot software is idle until you start the launches by hand.

!!! danger "Do not publish on /cmd_vel directly"
    A script that publishes `geometry_msgs/Twist` on `/cmd_vel` bypasses the stop lock and the collision monitor under the full rc.1 stack. Direct publishing belongs only to an approved bench procedure, not to this page.

## Localization and the start pose

- On a real robot AMCL waits for a start pose, and that is intended: `bringup.launch.py` turns `set_initial_pose` off for `sim:=false`, because the real robot is rarely at the map origin. It logs "Please set the initial pose" until `/initialpose` is published. Always set the pose from the UI's Map page (Set pose) after every launch.
- If Nav2 aborted because there were no scans, recover with the pose first, then a lifecycle reset and startup of `lifecycle_manager_navigation` (command 3, then command 0 of `/lifecycle_manager_navigation/manage_nodes`).
- Maps: the operator built a new map with `slam_toolbox` under rc.1 (241 x 180 cells at 0.05 m). The UI's Maps page "Start mapping" and "Save" still use the old gmapping path (`mapping_launch.py`, `map_server map_saver`); that was read in the source and not exercised.
- Navigation goals stay unavailable until sensor data, localization and TF are valid; that is the project's stated intention for the stack.

## Bench result of 15 December 2026

One session on one robot: rc.1 and the operator UI on the Release 1 robot (Raspberry Pi 5, Teensy base). The operator team's report lists every test with its verdict, time and evidence; this section is a summary of the operator's message of 16 December 2026 and the project's replies. **These are Release 1 bench findings and are kept separate from the rc.1 and rc.2 simulation qualification.** They are not safety evidence.

**What worked on the floor:** manual drive, Stop (software), Resume, cancel and click-to-goal. Stop and cancel set `/cmd_vel` to zero within about 0.1 s, and the robot stopped in 0.12 to 0.16 m (at 0.20 m/s). In the stop-distance test with a box in the path, no run touched it; the planner or the controller stopped the robot every time.

**What did not work, or needs a decision:**

| Finding | State |
|---|---|
| The first Resume after a stack start is refused; press twice | known, cause open ([platform-sw #236](https://github.com/openAMRobot/openamr-platform-sw/issues/236)) |
| A failed goal does not stop the controller. After "no valid path found" the robot kept driving along the old path for about 3 s and pulled a whiteboard (contact) (C4). | open ([platform-sw #251](https://github.com/openAMRobot/openamr-platform-sw/issues/251)). The cause found in the bags: the costmap is cleared 2 s after the failure and the planner then routes through the obstacle it just wiped. A second cause was found in simulation only (the bench bags have no costmap topics): the global costmap clears out to 3.0 m but marks obstacles only out to 2.5 m. The fix is in review: platform-sw #255 (halt the old path) and #257 (costmap, draft). Project decision: the first navigation fix after rc.2; a cancel must stop the controller like Stop |
| Link loss: the robot finishes the goal when the UI disconnects (C7). The bench saw rosbridge notice a lost client only after about 31 s | open ([UI #106 and #107](https://github.com/openAMRobot/openamrobot-ui/issues/106)). The proposed contract in [interfaces #51](https://github.com/openAMRobot/openamrobot-interfaces/issues/51) is not accepted yet: it describes a heartbeat of about 5 Hz from the controlling UI client, timed on the robot's own clock; a spectator tab or a live rosbridge connection would not count, and the proposal leaves the controlling-client rule open. The decisions register entry UI-LINK-LOSS (8 Nov) sets a 2 s timeout and has not been implemented. The register value is 2 s. On 18 December the project lead decided the design for interfaces #51: an explicit robot-side claim of the controlling session (no first-heartbeat-wins), with an initial target of 1.0 s at 5 Hz measured on the robot's own clock and 2 s kept as the register value and comparison baseline; the floor-operation value is to be chosen from bench measurements. It is safety-path work for human-written code and two human approvals, and C7 stays open until the bench evidence exists. Reconnecting must never restart motion; a person must press Resume and send a new goal |
| The waypoint queue failed at the hand-over to waypoint 2 (twice). Cause: an action acknowledgement timeout of 20 ms, too short with the Pi at a load average up to 25 on 4 cores (14 timeouts in the session) | open ([platform-sw #254](https://github.com/openAMRobot/openamr-platform-sw/issues/254)) |
| An unattended upgrade froze the stack for 7 minutes. apt and snap updates are now blocked on Tuesdays and Thursdays on this Pi | worked around |
| No power switch and no independent hardware cut-off on 15 December (the robot is powered by a hand-fitted battery terminal) | a hardware stop button was fitted and tested by 17 December at 19:05 (check P1 passed: pressed, all power off including the Pi; released, back on). It cuts the whole robot; a separate DC cut-off for each drive is ordered, not fitted. Supervised, speed-limited floor tests may continue with the cut-off staffed. No floor-test result with the cut-off is part of this page yet |

This was seen only in simulation, not in the Release 1 bench: a Stop during a direct `follow_path` goal stops the base but does not cancel the goal; the goal ends ABORTED after about 12 s and Resume is refused until then ([platform-sw #253](https://github.com/openAMRobot/openamr-platform-sw/issues/253)).

**New lidar (RPLIDAR S3) on this robot:**
- It cannot run from the Pi's USB power: it draws 1200 mA at scan start against the Pi's 600 mA USB limit, which tripped every USB port including the Teensy. It now runs from the DC-DC converter shared with the Pi; the converter's rating is not known.
- DenseBoost (32 kHz) overloads the Pi. The S3 runs in Standard mode (16 kHz), a local edit on the Pi. The navigation owner would keep this in the lab-robot profile ([platform-sw #237](https://github.com/openAMRobot/openamr-platform-sw/issues/237)), not in rc.1.
- The S3's scan angle 0 points backwards, the same as the A1, so the A1 transform stays.
- With the S3 the collision monitor switched APPROACH on and off with nothing ahead (82 times standing still). Cause found in the bags: the S3 sees the robot's own body at scan angles -73 to -45 degrees, between the rear and side masks ([platform-sw #252](https://github.com/openAMRobot/openamr-platform-sw/issues/252)). The mask change is to be validated in the lab profile; `min_points` stays unchanged.
- The failures of test C2 on the S3 came from a disconnected PWM cable on a motor driver; after reconnecting it C2 passed.

**Operator UI findings** (UI `main` `8b50f1a6`): the Map page's laser layer draws nothing while ticked; reverse is clamped to zero and the UI says nothing; Stop during a goal shows the goal as "Failed"; the goal marker stays after every goal; after reconnecting, the UI can still show "Navigating" for a goal that already succeeded ([UI #107](https://github.com/openAMRobot/openamrobot-ui/issues/107)); a second click on the Routes page replaces the first waypoint, a saved route vanishes after a tab switch and names with `_` are rejected; the Dock button is enabled although docking is off; after link loss the top bar stays "Connected". They are filed as UI issues #100 to #110. Fixes for several findings are in review in [UI #111](https://github.com/openAMRobot/openamrobot-ui/pull/111) and are not part of rc.2.

## What differs from the tuning this robot had

Both stacks use the same lidar transform (x 0.335, z 0.18, yaw pi), the same `ekf.yaml` and the same Teensy and lidar by-id ports, the same rotation shim controller, 0.20 m/s forward and 0.5 rad/s turn, and no reverse. These settings differ:

| Setting | Robot before | rc.1 |
|---|---|---|
| Lidar driver | `rplidar_ros` | `sllidar_ros2` |
| `acc_lim_theta` | 0.5 | 3.0 |
| `decel_lim_theta` | -2.0 | -3.0 |
| Footprint rear edge | -0.365 m | -0.390 m |
| Global `inflation_radius` | 0.35 m | 0.55 m |
| Body-mask side sector | -96 to -73 degrees | -108 to -73 degrees |

The project keeps separate configuration profiles for the existing lab robot and for OpenAMRobot 2.0. `acc_lim_theta` 3.0 and the inflation radius 0.55 are tuned for the 2.0 footprint. They have to be evaluated for this robot, with the previous 0.5 and 0.35 as the reference, before any floor navigation; the navigation owner coordinates that check.

## Load

With the full stack and the UI, the load average was 13 to 27 on 4 cores, and `ekf_filter_node` logged "Failed to meet update rate" 138 times. The temperature stayed at 50 to 53 degrees C. Plan for a slow, busy Pi.

## If something does not work

| Symptom | Likely cause | What to do |
|---|---|---|
| `ros2 topic echo` prints nothing, the UI nodes do not start, "Failed to find a free participant index" | the 32 CycloneDDS participants are used up | set `CYCLONEDDS_URI` as above in that shell |
| `/scan` is silent, Nav2 aborts bring-up | the LiDAR did not start scanning | replug the USB cable; use one driver only; see LiDAR |
| "Please set the initial pose" and no navigation | AMCL has no start pose | set the pose on the UI's Map page |
| Resume is rejected the first time | cause not confirmed ([platform-sw #236](https://github.com/openAMRobot/openamr-platform-sw/issues/236)) | press Resume again |
| the UI shows simulated time or nothing moves | `use_sim_time` is true | launch with `use_sim_time:=false` |
| the stop gate fails at import | `openamr_nav_msgs` is not built | add `openamrobot-interfaces` to the workspace |
| the build stops in `openamrobot_docking` | `openamrobot_gazebo` was skipped | include it in the build |

## Where next

- Why this is not simulation: [Known issues and limitations](limitations.md) and [From the twin to hardware (proposed)](hardware-integration.md).
- The simulation quick start: [Quick start](quick-start.md).
