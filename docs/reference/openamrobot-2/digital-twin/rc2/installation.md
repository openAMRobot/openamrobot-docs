---
title: Install rc.2
tags: [developer, integrator]
status: experimental
description: Install the OpenAMRobot 2.0 rc.2 Digital Twin on a clean Ubuntu 24.04 machine with the manifest bootstrap script. Software and simulation only.
---

# Install rc.2

**For:** developers installing the rc.2 Digital Twin on a clean Ubuntu 24.04 x86_64 machine.

**Canonical source:** `tools/bootstrap_digital_twin.sh` and `releases/v2.0.0-rc.2-digital-twin.repos` in
[openamrobot-manifest](https://github.com/openAMRobot/openamrobot-manifest), at commit
`52ac8f3fe0a8253654a8bff381a5fa369ff7ad24`. If this page and the script differ, the script wins. What rc.2
contains, and what it does not, is on the [rc.2 release information](release.md) page.

**Before you start:** a machine that matches the [tested environment](../rc1/requirements.md) (Ubuntu 24.04 on
x86_64; you do not need to install ROS 2 Jazzy first, the script installs it), `sudo` rights and network access. Disk use of the installed workspace has not been measured. Apple Silicon and macOS are not
supported.

**When you finish:** a built workspace in `~/oamr_rc2_ws` with six pinned repositories and a file `exact.repos` that
records the exact commits.

!!! warning "Simulation only"
    rc.2 is a software and simulation release. The installation contains no hardware driver set-up. Nothing here is
    hardware, physical acceptance or safety evidence.

## Install with the bootstrap script

```bash
sudo apt-get update && sudo apt-get install -y git
git clone https://github.com/openAMRobot/openamrobot-manifest.git
cd openamrobot-manifest
git checkout 52ac8f3fe0a8253654a8bff381a5fa369ff7ad24
OAMR_GZ_PIN=strict bash tools/bootstrap_digital_twin.sh "$HOME/oamr_rc2_ws" releases/v2.0.0-rc.2-digital-twin.repos
```

- Use the commit, not `main`, so that a later change to `main` cannot change what you install.
- The second argument is required for rc.2. Without it the script uses the rc.1 profile.
- `OAMR_GZ_PIN=strict` makes the script stop with an error when the tested Gazebo builds cannot be found, instead of
  installing newer builds that rc.2 was not tested on. The independent install used it.
- The script asks for your `sudo` password for `apt`. Every step is safe to run again after an interruption. Run only
  one copy at a time.
- Measured on one clean virtual machine (6 CPU cores, 7.8 GiB memory): the script took about 21 minutes. The build
  covers 17 packages and took about 1 minute 12 seconds. Your times depend on your machine and network.

At the end the script prints the commands to start the twin. Continue with
[Verify the installation](#verify-the-installation).

## What the script does

### 1. ROS 2 Jazzy from packages.ros.org

Adds the ROS 2 apt source at a pinned version, then installs the ROS base packages, the development tools and
`vcstool`, and initialises `rosdep`. The commands are the same as in [rc.1](../rc1/installation.md#1-ros-2-jazzy-from-packagesrosorg).

### 2. Gazebo Harmonic, tested builds

rc.2 was tested on three exact Gazebo vendor builds:

| Package | Build |
|---|---|
| `ros-jazzy-gz-sim-vendor` | `0.0.13-1noble.20261031.125555` |
| `ros-jazzy-gz-tools-vendor` | `0.0.8-1noble.20261025.230735` |
| `ros-jazzy-sdformat-vendor` | `0.0.14-1noble.20261031.120928` |

The ROS package server keeps only the newest build of a package, and a sync between 20 and 22 December 2026 removed
these three. If you type the old `apt-get install` command for them, `apt` answers that the version was not found.
The script handles this:

1. If the three builds are already installed, it holds them and goes on.
2. If they are in the apt index, it installs and holds them.
3. If they are not, it takes them from the dated ROS snapshot of 16 November 2026 (`snapshots.ros.org`). It fetches
   the snapshot signing key and checks its fingerprint, adds the snapshot as an apt source for this one step,
   installs and holds the three builds and the matching Gazebo libraries (`ros-jazzy-gz-*-vendor`), and then removes
   the source, the key and the apt preference again.
4. If neither place has them, strict mode stops with an error. Without strict mode it installs the current builds and
   prints a warning.

Use the script for this step. The snapshot step has a lock, a check of the key and a clean-up if the run is
interrupted, which the single commands do not have. If an interrupted run ever leaves the snapshot files behind, the
script prints the one command that removes them.

### 3. Import the pinned sources

Imports six repositories at full commit hashes into the workspace, writes the exact result to `exact.repos`, and
checks it against the release manifest.

| Path in the workspace | Repository | Commit |
|---|---|---|
| `src/openamr-upperbody-sw` | [openAMRobot/openamr-upperbody-sw](https://github.com/openAMRobot/openamr-upperbody-sw) | `a2426e0a5fd5e08362baad5b843b7c3b72cf1c21` |
| `src/openamr-platform-sw` | [openAMRobot/openamr-platform-sw](https://github.com/openAMRobot/openamr-platform-sw) | `19c62eb7dc374c442bcc93a541002bb460cce206` |
| `src/openamrobot-interfaces` | [openAMRobot/openamrobot-interfaces](https://github.com/openAMRobot/openamrobot-interfaces) | `50ed777be7990edbd3465f33fd97a158e7e3b88b` |
| `src/upstream/openarm_description` | [enactic/openarm_description](https://github.com/enactic/openarm_description) | `14ff67b638ff1c738a1b9a6be8aaa5ce5ed2c831` |
| `src/upstream/openarm_ros2` | [enactic/openarm_ros2](https://github.com/enactic/openarm_ros2) | `4e837e1d0dae692ff67b560b69d8d281d7a8d4ed` |
| `src/upstream/openarm_can` | [enactic/openarm_can](https://github.com/enactic/openarm_can) | `bfd4e52194aefe38389fa6e670be3738136facb9` |

!!! warning "Import the Digital Twin profile, not the full inventory"
    The file `releases/v2.0.0-rc.2.repos` is the inventory for the release archive. Do not import it for the Digital
    Twin: it contains a second package with the same ROS name and the build fails.

### 4. Dependencies and 5. Build

Resolve the dependencies with `rosdep`, install the simulation, navigation, motion-planning, middleware and CAN
packages, and build `openamrobot_build1_scene` and `openamrobot_station_alignment`. The commands are the same as in
[rc.1, steps 4 and 5](../rc1/installation.md#4-dependencies), with the workspace `~/oamr_rc2_ws`. Two packages
(`openarm_can` and `openarm_hardware`) print compiler warnings during the build. That is expected.

### 6. Environment of every new terminal

Run these four lines in every terminal that starts or talks to the twin:

```bash
source /opt/ros/jazzy/setup.bash
source $HOME/oamr_rc2_ws/install/setup.bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export CYCLONEDDS_URI='<CycloneDDS><Domain Id="any"><Discovery><MaxAutoParticipantIndex>120</MaxAutoParticipantIndex></Discovery></Domain></CycloneDDS>'
```

## Verify the installation

A build that finishes is not yet a working installation. Start the twin in the `fast` profile, headless or with RViz:

```bash
ros2 launch openamrobot_build1_scene build1.launch.py profile:=fast rviz:=false
```

Gazebo opens in about 10 seconds on a machine like the one above. In a second terminal, run the four lines of
[step 6](#6-environment-of-every-new-terminal) first, then the first drive scenario:

```bash
ros2 run openamrobot_build1_scene run_scenario.py scn01_drive
```

The independent run recorded a **PASS**: the base drove 2.01 m (allowed 1.85 to 2.15 m), the heading changed by 1.2
degrees (allowed -5 to 5) and a turn measured 86.5 degrees (allowed 78 to 102). The software Stop started locked and
was released before the drive. Your numbers will differ a little; the scenario reports PASS or FAIL for each check.

**An rc.2 quick start is planned.** It has not been written because nobody has yet walked every step on a native
Ubuntu 24.04 x86_64 machine. The [rc.1 quick start](../rc1/quick-start.md) is a separate route: it uses the rc.1
checkout and the workspace `~/oamr_dt_ws`, and it has not been repeated on rc.2.

!!! note "Simulation can be slow on a virtual machine"
    On the test virtual machine, without a graphics card, the simulation ran at about 2% of real time, and the first
    drive scenario took about 30 minutes. That is normal for such a machine. On slow machines see
    [Troubleshooting](../rc1/troubleshooting.md).

## What was tested

- **Independent install, 25 December 2026, manifest `52ac8f3`.** A reviewer who did not write the script installed
  rc.2 on a clean Ubuntu 24.04.5 virtual machine (no ROS present before), in strict mode. All six steps ran, the
  exact export matched the release pins, the profile check passed and the three Gazebo builds were installed from the
  snapshot and held. The launch started and the first scenario, `scn01_drive`, was run once and **passed**: the
  base drove 2.01 m (allowed 1.85 to 2.15 m) and turned 86.5 degrees (allowed 78 to 102). Receipts:
  [install and launch](https://github.com/openAMRobot/openamrobot-release/pull/26#issuecomment-8073129732) and
  [scn01_drive](https://github.com/openAMRobot/openamrobot-release/pull/26#issuecomment-8074251673).
- **Hosted installs.** On the head of the installer change ([manifest #41](https://github.com/openAMRobot/openamrobot-manifest/pull/41)), two fresh hosted machines in strict mode built the workspace, launched headless and ran the demonstrations, and passed
  ([run 51573822789](https://github.com/openAMRobot/openamrobot-manifest/actions/runs/51573822789)).
- **Not tested:** other scenarios on the independent machine, a machine that already has a ROS installation, and any
  other operating system. Simulation evidence only.

## If it did not work

See [Troubleshooting](../rc1/troubleshooting.md), sections "Installation" and "Workspace". To report a problem, name
the manifest commit `52ac8f3` in your report.

Next: [rc.2 release information](release.md).
