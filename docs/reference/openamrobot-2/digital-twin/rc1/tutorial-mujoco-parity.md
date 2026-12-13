---
title: "Tutorial: the MuJoCo model and the Gazebo-MuJoCo parity report"
tags: [developer, integrator]
status: experimental
description: Generate the MuJoCo model of OpenAMRobot 2.0 from the robot description, run its test suite and read the parity table against Gazebo and Isaac Sim. Simulation only.
---

# The MuJoCo model and the Gazebo-MuJoCo parity report

**rc.2, simulation only.** This tutorial builds the MuJoCo model of OpenAMRobot 2.0 and checks it against the model Gazebo uses. The model covers the differential-drive base, the 350 mm lift and two OpenArm 2.0 arms with grippers. Afterwards you have:

- the MuJoCo model of both base-plate configurations;
- a passing test suite;
- the parity table that compares Gazebo, MuJoCo and Isaac Sim with the robot description.

About 15 minutes, no GPU needed.

**Written by** Manas Reddy Arumalla, who ran every step on a fresh clone of `main` at commit `21a82d9` on 12 December 2026.
**Run on WSL by** Tushar Goel at the same commit `21a82d9`, whose five fixes are in.
This page does not belong to the rc.1 release: it describes the rc.2 work on the `main` branch of
[openamr-upperbody-sw](https://github.com/openAMRobot/openamr-upperbody-sw), and `main` moves on.

![The MuJoCo model of OpenAMRobot 2.0, configuration bp000, lift at L1175, arms at home](../../../../assets/digital-twin/mujoco/twin_bp000_L1175_home.png)

*Rendered from the generated MuJoCo model. It is a simulation, not a photo of the robot.*

## What the model is, and what it is not

- **One description, several simulators.** The robot is described once, in `combined_robot.xacro` of openamr-upperbody-sw. Gazebo reads that description. The MuJoCo model and the Isaac Sim import job are generated from exactly the same text, and its SHA-256 is checked against a lock file before anything is written. You never edit the MuJoCo file by hand.
- **Parity means the same numbers, not the same behaviour.** The parity tests show that each simulator was given the numbers the description states: joints, limits, masses, inertias, frames, geometry, friction, the gripper convention. They do not show that two physics engines move the robot the same way, or that either matches the real robot.
- **Nothing here is hardware evidence.** The robot is not built yet. Simulation results are development evidence only.

## Requirements

- Ubuntu 24.04 on x86-64, with ROS 2 Jazzy installed from packages.ros.org.
- The packages `python3-venv`, `git` and `ros-jazzy-sdformat-vendor` (the last one for the Gazebo parity):

    ```bash
    sudo apt install python3-venv git ros-jazzy-sdformat-vendor
    ```

- About 1.6 GB of free disk: the Python environment takes about 0.9 GB, the checkouts about 0.6 GB.

## 1. Get the sources at their pinned commits

Every input is pinned by its full commit hash, and a test fails if a checkout is at another commit.

`21a82d9` is the main commit this page was checked on (12 Dec 2026). A plain clone has no commits of open pull requests; to try one first, run `git -C openamr-upperbody-sw fetch origin pull/<number>/head` and check out the commit it names.

**Terminal:** any. **Directory:** your home directory; the commands create `~/twin`.

```bash
mkdir -p ~/twin && cd ~/twin
git clone https://github.com/openAMRobot/openamr-upperbody-sw.git
git -C openamr-upperbody-sw checkout 21a82d9d6756f125d9d64ef0c06c084168460d12

git clone https://github.com/openAMRobot/openamr-platform-sw.git platform-sw-pin
git -C platform-sw-pin checkout 2ac40702deaf3533f9612a1e05d1ea9bb41b996c
git clone https://github.com/openAMRobot/openamr-platform-sw.git platform-sw-135
git -C platform-sw-135 checkout 07417783bb602c233f7011599dc12e4d81e38a04

mkdir -p upstream
git clone https://github.com/enactic/openarm_description.git upstream/openarm_description
git -C upstream/openarm_description checkout 14ff67b638ff1c738a1b9a6be8aaa5ce5ed2c831
git clone https://github.com/enactic/openarm_ros2.git upstream/openarm_ros2
git -C upstream/openarm_ros2 checkout 4e837e1d0dae692ff67b560b69d8d281d7a8d4ed
git clone https://github.com/enactic/openarm_mujoco.git upstream/openarm_mujoco
git -C upstream/openarm_mujoco checkout 1daab06716b779376dbe7f01fb0548f8b539bb35
```

What each one is for:

- `platform-sw-pin` is the base description the model reads: the platform commit of the rc.1 release.
- `platform-sw-135` is the commit the MuJoCo wheel friction comes from.
- `openarm_ros2` supplies the gripper gains.
- `openarm_mujoco` supplies the fingers' collision shapes (four convex pieces per finger, each file checked by its SHA-256), and the model is compared with it.

## 2. Python environment

```bash
cd ~/twin/openamr-upperbody-sw
source /opt/ros/jazzy/setup.bash
python3 -m venv --system-site-packages .venv
.venv/bin/pip install -r simulation/requirements.txt
.venv/bin/pip install --require-hashes --no-deps --ignore-installed -r simulation/requirements-xacro.txt
export PATH="$PWD/.venv/bin:$PATH"
export PYTHONPATH="$(.venv/bin/python -c 'import sysconfig; print(sysconfig.get_path("purelib"))'):$PYTHONPATH"
```

The packages are installed at exact versions; MuJoCo is 4.0.1.

xacro is installed from a hash-checked wheel, because the version of xacro is part of the lock. The last line puts the venv's own package directory first, asked from the venv itself rather than typed, so it holds for any Python version. That makes Python find the pinned xacro before the one ROS installs. Without it, the next step stops with "BLOCKED: no lock entry". Run steps 2 to 5 in the same terminal, because the `export` lines only last for that shell.

## 3. Generate the models

```bash
.venv/bin/python simulation/tools/generate.py --isaac \
    --platform-sw ~/twin/platform-sw-pin --openarm-description ~/twin/upstream/openarm_description \
    --openarm-mujoco ~/twin/upstream/openarm_mujoco --out build/sim
```

This takes a few seconds and prints one line per configuration:

- `bp000` stands the column 330 mm behind the chassis front edge.
- `bp050` stands the column 50 mm further forward.

Each line gives the hash, the lock status and the counts: 67 bodies, 19 actuators, 4 cameras, and 9 keyframes (three lift stops times three arm poses).

The lock status reads `matches lock`: the expansion and its inputs are the ones in `simulation/digital_twin.lock.yaml`. If the generator ever prints `BLOCKED`, nothing was written, and that is not a pass. Without `--openarm-mujoco` it stops as BLOCKED, because the finger pieces come from that checkout.

The output goes to `build/sim/<config>/`:

- `openamrobot_<config>.xml`, the MuJoCo model;
- `meshes/`;
- `report_<config>.json`, with the hash, the inputs, the counts and what MuJoCo cannot represent;
- `isaac/`, the Isaac Sim import job.

## 4. Look at it

```bash
.venv/bin/python -m mujoco.viewer --mjcf build/sim/bp000/openamrobot_bp000.xml
```

In the viewer:

- the keyframes `L1000_home` to `L1350_park` put the lift at its three stops and the arms in their named poses;
- the cameras are `base_camera`, `head_camera`, `left_wrist_camera` and `right_wrist_camera`.

## 5. Run the tests and build the parity report

```bash
SIM_EVIDENCE_DIR=evidence \
OPENAMR_PLATFORM_SW=~/twin/platform-sw-pin OPENAMR_PLATFORM_SW_MAIN=~/twin/platform-sw-135 \
OPENARM_DESCRIPTION=~/twin/upstream/openarm_description OPENARM_ROS2=~/twin/upstream/openarm_ros2 \
OPENARM_MUJOCO=~/twin/upstream/openarm_mujoco \
.venv/bin/python -m pytest -p no:cacheprovider simulation/tests

.venv/bin/python simulation/tools/parity_report.py --evidence evidence --out parity.md
```

Expected: `174 passed, 2 xfailed`, in about a minute and a half. `parity.md` appears in `~/twin/openamr-upperbody-sw`.

The two xfails are known results, recorded with their measurement; step 6 explains them. A missing or wrong checkout fails with `BLOCKED` in the message. It is never skipped and never passes.

The recorded parity report and test log for the reference run at commit `21a82d9` are retained in the openamr-upperbody-sw repository and evidence directory on the development system. The expected test counts (174 passed, 2 xfailed) and the parity measurements documented in step 6 below are from that run.

## 6. Read the parity table

`parity.md` has one table per configuration. Each cell gives the number of checks, `pass` or the number of failures, and the largest error in the unit of the parameter. Measured on 12 Dec 2026 on main `21a82d9` (bp000; bp050 is the same):

| Parameters | Gazebo | MuJoCo | Isaac |
|---|---|---|---|
| frames | 86 checks, pass, max 1.1e-16 | 1656 checks, pass, max 2.1e-08 | BLOCKED (no evidence) |
| geometry | 580 checks, pass, max 2.2e-16 | 773 checks, pass, max 2.8e-08 | BLOCKED |
| inertial | 67 checks, pass, max 4.3e-14 | 146 checks, pass, max 4.3e-14 | BLOCKED |
| gripper | 7 checks, pass, max 0 | 11 checks, pass, max 6.7e-09 | BLOCKED |
| surface | 23 checks, **2 fail**, max 0.8 | n/a | BLOCKED |
| **total** | 960 checks, 2 failures | 2981 checks, 0 failures | BLOCKED |

The real table also has rows for actuators, dynamics, limits, mimic, the Gazebo drive plugin and topology.

How to read it:

- **Tolerances are fixed in advance.** They are set in `simulation/parity_tolerances.yaml`, each at most a tenth of the precision of its source: masses to 1e-6 kg against sources stated to 1 g, positions to 1e-6 m against data in millimetres. A pass means no stated digit was lost or changed.
- **Each check is shown to fail.** Every check class has tests that change one value in the generated model and must fail. A parity test that compares a model with itself proves nothing.
- **Gazebo.** The parity runs the conversion Gazebo itself does (URDF to SDF with sdformat), so the Gazebo column is what Gazebo loads, not the URDF text.
- **The 2 Gazebo friction failures are a known finding.** The wheels and castors get the friction the description states. The chassis (`base_link`, stated 0.2) still states its friction in a form the conversion drops, so Gazebo uses its default of 1 there. The fix is platform-sw #218 (proposed in platform-sw #229); until the platform pin includes it, the test is an expected failure (xfail) that names that issue.
- **Gripper convention.** Closed is 0 on both hands; open is +0.7854 rad on the left hand and −0.7854 rad on the right. Gazebo and MuJoCo agree with the description on the ranges and on where the fingertips are: 0.08 mm apart closed, 133.1 mm open. Send each hand its own open value, never one number for both: in MuJoCo the right hand silently stays closed.
- **Collision policy.** The table lists whether robot links collide with each other in each simulator. MuJoCo: on, with the pairs the MoveIt configuration disables left out. Gazebo and Isaac Sim: off. This is printed as a declared difference, not hidden.
- **Base camera field of view.** MuJoCo's `base_camera` uses the Gemini 336L datasheet (68 deg vertical); the Gazebo camera sensor is still provisional (46.82 deg). The report prints this as a declared difference.
- **Isaac is BLOCKED, not passed.** The Isaac Sim model is built on a GPU machine. Until one is available, the import job is generated and checked here, but the Isaac model itself is not.

## Known limits

- **Not compared with the real robot.** The robot is not built yet.
- **Base parity is not claimed.** The wheel track is the 0.400 m placeholder of the description (0.46 m was measured on the lab robot), and the in-place turn in simulation is still under review. The arms, grippers and lift are what the Gym uses.
- **The fingers collide differently per simulator.** In MuJoCo each finger collides as the four convex pieces of the upstream OpenArm MuJoCo model; Gazebo and Isaac Sim use the description's single finger mesh. A seeded grasp check (`simulation/tools/grasp_check.py`) gives 80/80 with the pieces. It covers top-down grasps of four square blocks only, so it is not a general grasp rate.
- **Wrist camera poses are placeholders** in this repository's `config/datums.yaml`. #109 proposes taking them from the upstream OpenArm description's camera frame.

## If something goes wrong

| Message | Cause | Fix |
|---|---|---|
| `ensurepip is not available` | `python3-venv` is not installed | `sudo apt install python3-venv`, then repeat step 2 |
| `BLOCKED: bp000: no lock entry ... xacro_package_version 2.1.1-1noble...` | Python found ROS's xacro instead of the pinned wheel | the `PYTHONPATH` line of step 2, in the same shell |
| `BLOCKED: OPENAMR_PLATFORM_SW ... is at <hash>, expected ...` | a checkout is not at its pinned commit | the `checkout` lines of step 1 |
| `BLOCKED: sdformat14 is not importable` | sdformat's Python bindings are missing | `sudo apt install ros-jazzy-sdformat-vendor`, then `source /opt/ros/jazzy/setup.bash` |

Next: [The Digital Twin in motion](in-motion.md) shows clips from the same model.
