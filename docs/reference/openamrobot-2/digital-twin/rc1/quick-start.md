---
title: Quick start
tags: [developer, integrator]
status: experimental
description: Install the OpenAMRobot 2.0 rc.1 Digital Twin, launch it, check that it is ready, run the drive demonstration and stop it.
---

# Quick start

**For:** developers who want the first verified result from the rc.1 Digital Twin.

**Canonical source:** the bootstrap script of
[openamrobot-manifest](https://github.com/openAMRobot/openamrobot-manifest) and the README of the package
`openamrobot_build1_scene` in [openamr-upperbody-sw](https://github.com/openAMRobot/openamr-upperbody-sw).

New to the terminology? Read the [plain-English glossary](../../../../foundations/glossary.md).

!!! warning "Simulation only"
    A passing demonstration shows that the software and the model agree with each other. It is not hardware,
    physical acceptance or safety evidence.

What does not work yet is listed in [Known issues and limitations](limitations.md).

## 1. What you will achieve

The whole OpenAMRobot 2.0 model (mobile base, lift, two arms) stands in a Gazebo world with shelves. Nav2 and
MoveIt 2 run on top. You start it, confirm that it is ready, and let a scripted scenario drive the base 2 m forward
and turn it 90 degrees. The scenario ends with PASS, FAIL or BLOCKED and a JSON log.

This page uses the run profile `fast`: physics and controllers only, no emulated devices and no virtual CAN. It is
the profile the clean-install check in CI starts.

## 2. What you need

- A machine that matches the [tested environment](requirements.md): Ubuntu 24.04 on x86_64.
- `sudo` rights and network access for the installation.
- Two terminals. They are called Terminal 1 and Terminal 2 on all pages of this section.

!!! note "Before you start: machine, time and disk"
    - **Not supported in rc.1:** Apple Silicon Macs and other arm64 machines. **Not tested:** Docker or a virtual machine on a Mac. A reader who tried Ubuntu in Docker on an Apple Silicon Mac spent 100 minutes, mostly in emulated package installs and slow downloads, on an install that did not finish.
    - **Time:** the install took 5.5 to 9 minutes on a hosted runner, measured with the previous candidate and not with rc.1. A reader on a slow connection to GitHub needed much longer.
    - **Disk:** not measured for the finished workspace ([System requirements](requirements.md)). One reader's partly finished install used about 3 GB.

### How fast it will run on your machine

The supported and tested setup is a native Ubuntu 24.04 machine with an x86_64 processor. The project has not measured
a minimum for processor, memory or disk ([System requirements](requirements.md)). What has been seen, each time on one
machine and not as a rule for that kind of machine:

| Machine | What was seen |
|---|---|
| Hosted CI runner, 4 cores, no graphics card (tested) | real-time factor about 0.36 in `fast`; drive scenario 1.3 to 3.9 minutes |
| Windows 11 with WSL2, 6 cores, 7.4 GiB for WSL (reported, not supported) | install, Gazebo, RViz and the drive worked; real-time factor 0.16 to 0.21 |
| VirtualBox virtual machine, Ubuntu 24.04 (reported, not tested) | both scenarios passed, at a mean real-time factor of 0.02: about 99 minutes between the two |
| 4-vCPU arm64 virtual machine (not supported) | install worked in 12 minutes; on a fresh launch the drive scenario failed (the Nav2 goal ended with status 6 and the base moved 0.0 m) at a real-time factor of about 0.2, and the cause was not separated from the architecture. A second, instant failure after a pause on the same machine was the readiness defect of step 5, which has nothing to do with arm64 |

The real-time factor is the simulated time that passes per second of wall time; 1.0 is real time. A slow machine
mostly makes the scenarios take longer, not fail, because the scenario limits are counted in simulation time. If you
have a Windows or macOS computer, a virtual machine or a weak laptop, expect long waits; a native Ubuntu machine is the
realistic recommendation. A hosted simulation environment for people without suitable hardware is being worked on; it
does not exist yet. Separate a slow run from a real defect with
[Troubleshooting, slow machines](troubleshooting.md#the-simulation-runs-very-slowly).

## 3. Install

```bash
sudo apt-get update && sudo apt-get install -y git
git clone https://github.com/openAMRobot/openamrobot-manifest.git
git -C openamrobot-manifest checkout v2.0.0-rc.1
bash openamrobot-manifest/tools/bootstrap_digital_twin.sh "$HOME/oamr_dt_ws"
```

**Terminal:** any terminal, in a directory where you may create a folder. Your home directory is fine. The third and
fourth lines use a path relative to the folder `openamrobot-manifest` that the second line creates there, so run all
four lines from the same directory.

**Expected:** `git clone` prints `Cloning into 'openamrobot-manifest'...`. `git checkout` of a tag prints a note that
you are in a detached HEAD state; that is expected, because a tag is not a branch. The script prints each of its steps
and ends by printing the four environment lines of [Installation, step 6](installation.md#6-environment-of-every-new-terminal).
It may print `rosdep init: already initialized`; that is harmless (`rosdep` is the ROS tool that installs the system packages a ROS package needs). The first run took between 5.5 and 9 minutes on a
hosted runner with the previous candidate, and 12 minutes in a 4-vCPU arm64 virtual machine. It asks for your `sudo`
password.

If the script stops with a download error from `vcs import` or `git clone` (for example `RPC failed ... HTTP/2 stream ... CANCEL` or `early EOF`), the downloads from GitHub failed: this is the network, not the page. Run the same command again: every step is safe to repeat. A reader on a connection that delivered about 12.5 KB/s from GitHub needed more than two attempts; see [Troubleshooting](troubleshooting.md).

**Next:** step 4, in a new terminal.

On a machine that has just booted for the first time, `apt-get update` can stop with
`Could not get lock /var/lib/apt/lists/lock`: the automatic upgrade service holds it for the first minute or two.
Nothing is wrong with the machine — wait a minute and run the line again.

The `git checkout` line selects the release tag of the installer, which installs exactly the software this page
describes. The [Installation](installation.md#install-with-the-bootstrap-script) page explains it and every step.

## 4. Launch

**Terminal 1.** Set the environment, then start the twin with RViz:

```bash
source /opt/ros/jazzy/setup.bash
source $HOME/oamr_dt_ws/install/setup.bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export CYCLONEDDS_URI='<CycloneDDS><Domain Id="any"><Discovery><MaxAutoParticipantIndex>120</MaxAutoParticipantIndex></Discovery></Domain></CycloneDDS>'
```

```bash
ros2 launch openamrobot_build1_scene build1.launch.py profile:=fast rviz:=true
```

Without a display (a server or a container), use `headless:=true` instead of `rviz:=true`; that is the form CI uses. `CYCLONEDDS_URI` raises a CycloneDDS discovery limit, because the launch starts many ROS nodes ([Installation, step 6](installation.md#6-environment-of-every-new-terminal)).

**Directory:** any. **Expected:** the window and the lines listed under "What you should see" below. In CI, headless,
the twin was ready 24 and 43 seconds after the launch command; with windows, on a slow machine, it takes longer.
**Next:** open Terminal 2 and check that the twin is ready.

Leave Terminal 1 running for the whole quick start: the demonstrations need it, and closing it stops the twin.

!!! warning "This launch is for driving only"
    With `profile:=fast` and the default engine, run `scn01_drive` and nothing with the arms. `scn03_arms_reach`
    fails in this launch with `left_park_joints_not_moved`, and the grippers do not move. That is a known limit of the
    physics engine in this profile, not a fault of your installation. For arms and grippers, stop this launch and
    start the one in [Grasp](demonstrations.md#4-grasp). It adds `physics_engine:=gz-physics-bullet-featherstone-plugin`, the engine the left-arm grasp is qualified with. No other arm motion is qualified in `fast`.

### What you should see

- A Gazebo window with the robot at the origin of a floor with shelf units, a tote, an item and a dock model.
- An RViz window with the robot model, the map, the laser scan and the planning scene. Details:
  [RViz guide](rviz.md).
- In Terminal 1, a line that starts with `Build 1 scene:` (the project's internal name of this simulated scene) followed by the run identity as JSON (profile, physics
  step, physics engine), and one line that starts with `KNOWN LIMIT:`. With the default DART engine it says that the
  grippers do not move in the `fast` and `fine` profiles. That is expected and does not affect the drive.


### Check that it is ready { #4-check-that-it-is-ready }

The clean-install check in CI treats the twin as ready when three things hold within 300 s of the launch: `/clock`
advances (more than 20 messages spanning more than 5 s of simulation time), `/robot_description` is published, and
the TF tree contains `base_link`. In an automated test on a fresh machine it saw a robot description of about 100000 characters
and 69 TF frames.

**Terminal 2.** Set the same environment as in Terminal 1:

```bash
source /opt/ros/jazzy/setup.bash
source $HOME/oamr_dt_ws/install/setup.bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export CYCLONEDDS_URI='<CycloneDDS><Domain Id="any"><Discovery><MaxAutoParticipantIndex>120</MaxAutoParticipantIndex></Discovery></Domain></CycloneDDS>'
```

Then check by hand:

```bash
ros2 topic info /clock -v
```

One publisher must be listed. If the publisher count is 0, the simulator or its bridge did not start.

```bash
ros2 topic echo --once /odom
```

One odometry message must print.

```bash
ros2 run tf2_ros tf2_echo base_footprint lift_carriage_link
```

A transform must print repeatedly; stop it with Ctrl+C. In RViz the robot model is drawn only when
`/robot_description` and TF are present, so a complete robot in RViz is the visual form of the same check.

**Expected:** `ros2 topic info /clock -v` shows one publisher; `ros2 topic echo --once /odom` prints one message and
returns; `tf2_echo` prints a transform about once a second until you stop it. If any of them prints nothing, or a
command hangs, see [Troubleshooting, No /clock](troubleshooting.md#no-clock). **Next:** run the drive demonstration
straight away; do not wait several minutes first (see the note after the table in step 5).

You do not have to wait by hand before the next step: the scenario runner waits for the stack itself and names what
is missing if it gives up.

## 5. First demonstration: drive

**Terminal 2:**

```bash
ros2 run openamrobot_build1_scene run_scenario.py scn01_drive
```

The scenario sends a Nav2 goal 2 m ahead, waits until the base has stopped, then asks Nav2 to spin 90 degrees. It
compares odometry with the simulator's ground truth. In RViz and Gazebo the robot drives forward and turns on the
spot.

| Exit code | Meaning |
|---|---|
| 0 | PASS: the drive ended between 1.85 m and 2.15 m of ground truth distance and the turn between 78 and 102 degrees, with odometry inside its guard values |
| 1 | FAIL: a check failed. The log names it |
| 2 | the scenario name is unknown |
| 3 | BLOCKED: not used by this scenario. Only `scn05_bus_loss` can end BLOCKED. BLOCKED is not PASS |

The log is `build1_logs/scn01_drive.json` in the directory where you ran the command. Print the exit code with
`echo $?` straight after the command.

**Directory:** a directory you can write to, because the log folder `build1_logs/` is created in it; from a read-only
directory the scenario stops with `OSError: [Errno 30] Read-only file system`. **Expected:** the robot drives forward
and turns, then the prompt returns with exit code 0. **Next:** step 6, in the same terminal and the same launch.

!!! note "Run it soon after the readiness check"
    If you wait several minutes between the readiness check and this command, the scenario can stop after about one
    second with "Gazebo did not start: no /clock or no ground truth" although the twin is running. This is a known
    defect of the scenario's wait ([openamr-upperbody-sw issue 161](https://github.com/openAMRobot/openamr-upperbody-sw/issues/161)),
    not a fault of your machine. It is fixed on the main branch of openamr-upperbody-sw since 12 December 2026
    ([pull request 163](https://github.com/openAMRobot/openamr-upperbody-sw/pull/163)), but not in the rc.1 tag that this
    page installs. See [Troubleshooting](troubleshooting.md#the-scenario-says-gazebo-did-not-start-although-the-simulation-is-running).

In the automated installation test this scenario ended with exit code 0 on both fresh machines, with the software
this page installs. No duration is quoted here: the CI step
that contains it also contains the start-up wait, and took between 3 and 4 minutes in total on a hosted runner.

## 6. Second demonstration: lift

The same launch stays open. **Terminal 2:**

```bash
ros2 run openamrobot_build1_scene run_scenario.py scn16_lift_stops
```

The lift carriage travels to its stops (0.350 m, 0.0 m, 0.175 m, 0.350 m, 0.0 m). Exit code 0 means that every stop
was reached within 0.003 m and the controller never reported success before arrival. The clean-install check in CI
runs this scenario in the same launch, after the drive.

**Directory:** the same as in step 5. **Expected:** exit code 0, and the lift carriage visibly travels the column in the Gazebo window. On a very slow machine this scenario takes a long time (about 21 real minutes per lift move were reported at a real-time factor of 0.02). **Next:** step 7 to stop, or the next page.

!!! note "The lift scenario can hit the same wait defect"
    **What happens:** the scenario stops after about one second with "Gazebo did not start" although the twin is running. Every scenario starts its wait from zero, so this can happen on a machine that runs close to real time, even without a pause of yours. It has not yet been reported from a desktop machine.
    **What to do:** stop the launch (step 7), start it again and run the lift scenario first.

For arms and grippers, stop this launch first and follow [Grasp](demonstrations.md#4-grasp).

### What a successful result looks like

- Terminal 2: `echo $?` printed `0` after both scenarios.
- `build1_logs/scn01_drive.json` and `build1_logs/scn16_lift_stops.json` exist in the directory where you ran them.
- Gazebo and RViz showed the robot driving, turning and raising the lift.

With `headless:=true` there is no window: the two JSON logs and the exit codes are the result.

That is the whole quick start. It proves that the software and the model agree with each other in simulation; it is not
a hardware or safety result.

## 7. Stop

**Terminal 1:** press Ctrl+C once and wait until the prompt returns. The launch stops the Gazebo server through its
own helper.

Two things can look like errors and are known:

- `rviz2` can report a non-zero exit when the launch is closed
  ([openamr-upperbody-sw issue 143](https://github.com/openAMRobot/openamr-upperbody-sw/issues/143)).
- The Gazebo server and the ROS bridge can crash or hang during teardown. The two notes in
  [`docs/issues/`](https://github.com/openAMRobot/openamr-upperbody-sw/tree/6687f65b8bd03f83ef6c38a7ddaf47eb3bfd18ac/docs/issues)
  of openamr-upperbody-sw describe them.

If a process is left over, see [Troubleshooting, shutdown](troubleshooting.md#shutdown). Do not end processes by a
broad name pattern on a machine that runs anything else.

## If something does not work

| What you see | Where to look |
|---|---|
| `apt-get update` stops with "Could not get lock" | wait a minute and run it again (step 3) |
| the install or the launch stops early | [Troubleshooting](troubleshooting.md): Installation, Workspace, Launch |
| no `/clock`, or the launch prints `BLOCKED` | [No /clock](troubleshooting.md#no-clock) |
| a scenario stops after about one second with "Gazebo did not start" | [the scenario readiness defect](troubleshooting.md#the-scenario-says-gazebo-did-not-start-although-the-simulation-is-running) |
| everything works but is very slow | [Slow machines](troubleshooting.md#the-simulation-runs-very-slowly) |
| `rviz2` reports an error, or a process stays after Ctrl+C | step 7 and [Shutdown](troubleshooting.md#shutdown) |
| a limit that is already known | [Known issues and limitations](limitations.md) |

## 8. Where next

- [Demonstrations](demonstrations.md): lift, arms, grasp and the full Baseline 1 mission.
- [Launch profiles and arguments](launch.md): the device profile `firmware_sil` with virtual CAN.
- [Capability and maturity](capabilities.md): what each part of the twin is qualified for.
