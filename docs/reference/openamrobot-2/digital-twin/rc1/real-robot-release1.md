---
title: "Bring up rc.1 on a real robot (Release 1)"
tags: [developer, integrator]
status: experimental
description: What was needed to run the rc.1 navigation stack and the operator UI on the Release 1 robot (Raspberry Pi 5, Teensy base, RPLIDAR A1): dependencies, LiDAR, CycloneDDS, the UI, the startup sequence, localization and troubleshooting. One unit, wheels off the ground.
---

# Bring up rc.1 on a real robot (Release 1)

**For:** developers who want to run the rc.1 navigation stack and the operator UI on the existing Release 1 robot instead of in simulation.

!!! warning "Read this first"
    - **Not an rc.1 result.** rc.1 is a simulation-first release. Running it on a robot is outside what rc.1 was qualified for. This page records what one operator needed on one unit; it is not a procedure that the project has accepted.
    - **Wheels off the ground.** Everything below was checked with the wheels off the ground, and click-to-goal on the floor was not tested. Any floor movement needs its own decision after the wheels-off results. Powered tests follow the safety approvals of the project.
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
