---
title: Glossary
tags: [beginner, developer, integrator]
description: Plain-English definitions of the terms used in the OpenAMRobot documentation.
---

# Glossary

**For:** newcomers reading the project and rc.1 documentation. These explanations
describe terms, not additional release capabilities. For what you can run today,
use the [rc.1 start page](../reference/openamrobot-2/digital-twin/rc1/index.md).

## Nav2

The ROS 2 navigation software that plans a route to a goal and controls the
mobile base along it, with obstacle handling and recovery behaviours.
Source: [OpenAMRobot navigation concepts](../reference/openamr-platform-sw/concepts.md#navigation-nav2).

## SLAM

**Simultaneous localization and mapping:** building a map while estimating
where the robot is in that map. This differs from locating the robot on an
already saved map. Source: [SLAM Toolbox](https://github.com/SteveMacenski/slam_toolbox).

## ROS 2

The Robot Operating System 2: open-source software libraries and tools that let the parts of a robot (sensors,
navigation, arms, controllers) run as separate programs and exchange messages. OpenAMRobot is built on it; the other
terms on this page, such as Nav2, belong to it.
Source: [ROS 2 documentation](https://docs.ros.org/).

## Jazzy

The name of the ROS 2 release that rc.1 uses (ROS 2 Jazzy, on Ubuntu 24.04). Other ROS 2 releases are not supported
for rc.1.
Source: [rc.1 system requirements](../reference/openamrobot-2/digital-twin/rc1/requirements.md) and [troubleshooting](../reference/openamrobot-2/digital-twin/rc1/troubleshooting.md#wrong-ros-distribution).

## DCO

The Developer Certificate of Origin: a statement, added to every commit with `git commit -s`, that you have the right
to submit the change. It does not replace the Contributor Agreement.
Source: [documentation standard](https://github.com/openAMRobot/openamrobot-docs/blob/main/docs/DOCUMENTATION_STANDARD.md).

## Gazebo

The robot simulator that the rc.1 Digital Twin runs in (Gazebo Harmonic). It provides the physics, the sensors and the 3D window.
Source: [System requirements](../reference/openamrobot-2/digital-twin/rc1/requirements.md).

## DART

One of the physics engines that Gazebo can use, and the default in rc.1. With it neither gripper moves and an arm joint resting on its limit can stay there, because at the default position gain a joint on its limit does not leave it; the grasp demonstration uses the Bullet Featherstone engine instead.
Source: [Known issues and limitations](../reference/openamrobot-2/digital-twin/rc1/limitations.md).

## MuJoCo

A physics simulator. In this project a MuJoCo model of the robot is generated from the same description as the Gazebo model and checked against it. It is experimental and not part of rc.1.
Source: [Which simulator](../reference/openamrobot-2/digital-twin/rc1/index.md#which-simulator).

## URDF and MJCF

URDF is the ROS robot-description file format (links, joints, limits, masses). MJCF is the model file format of MuJoCo. Both are generated from one description and never edited by hand.
Source: [MuJoCo tutorial](../reference/openamrobot-2/digital-twin/rc1/tutorial-mujoco-parity.md).

## TF

The ROS system that keeps track of the position of every coordinate frame of the robot (base, lift, arms, sensors) relative to the others over time. "The TF tree contains `base_link`" means that the robot's frames are being published.
Source: [Quick start, check that it is ready](../reference/openamrobot-2/digital-twin/rc1/quick-start.md#4-check-that-it-is-ready) and [ROS 2 documentation](https://docs.ros.org/).

## EKF

Extended Kalman filter: a method that combines noisy measurements, here wheel odometry and the IMU, into one better estimate of where the robot is and how it moves.
Source: [ROS documentation](https://docs.ros.org/) and the roadmap task list: the localization task is an EKF of wheel odometry and IMU.

## CAN-FD

CAN with flexible data rate: a version of the CAN bus that carries longer messages and can send the data part faster. The OpenAMRobot 2.0 hardware pages refer to CAN buses between the controllers and the drives, arms and lift.
Source: [Hardware architecture](../reference/openamrobot-2/hardware-architecture.md).

## ACT

**Action Chunking with Transformers:** a method that learns from demonstrations
and predicts a sequence of robot actions at a time.
Source: [the ACT authors' project page](https://tonyzhaozh.github.io/aloha/).
The OpenAMRobot ACT baseline is planned, not a supported rc.1 capability; see
[project status](../status.md).

## Digital twin

A software model of the robot running in a simulated environment. The rc.1 twin
includes the mobile base, lift and two arms, so software can be tried without
robot hardware. Agreement in simulation does not establish physical acceptance.
Source: [rc.1 Digital Twin](../reference/openamrobot-2/digital-twin/rc1/index.md).

## Embodied AI

AI that connects observations of an environment to actions by a robot or other
agent interacting with that environment. In this project, the work includes
robot demonstrations, datasets, learning and policy runtime; that is a work
area, not a claim that learned policies are available in rc.1.
Sources: [Habitat's embodied-AI project](https://aihabitat.org/) and
[OpenAMRobot embodied-AI scope and status](https://github.com/openAMRobot/openamrobot-embodied-ai/blob/main/README.md).

## SIL

**Software in the loop:** testing software with simulated or emulated parts of
the system instead of the corresponding physical devices. In rc.1, Gazebo
provides the robot dynamics and emulators stand in for devices.
Source: [rc.1 architecture](../reference/openamrobot-2/digital-twin/rc1/architecture.md).

## firmware_sil

The name of an rc.1 simulation profile: commands cross virtual CAN buses to
emulated devices. Despite its name, no firmware executes by default: a host
stand-in fills the base-controller slot. Running a firmware image in Renode is
a separate, experimental path.
Source: [where the logic runs](../reference/openamrobot-2/digital-twin/rc1/execution-map.md).

## Ground truth

The simulator's known state, such as a robot or object's position, used as a
reference for comparison or as an input to a demonstration. It is different
from a position estimated from sensor readings. rc.1 mission planning uses
simulation ground truth, so those results do not prove localization-driven
navigation or camera-based object perception.
Source: [rc.1 capabilities and limits](../reference/openamrobot-2/digital-twin/rc1/capabilities.md).

## Bullet Featherstone

One of the physics engines Gazebo can use to calculate motion and contact.
In rc.1 the grippers move in the `fast` and `fine` profiles only with Bullet
Featherstone. It does not turn the base, so driving uses DART.
Source: [rc.1 capabilities and limits](../reference/openamrobot-2/digital-twin/rc1/capabilities.md).

## CycloneDDS

A Data Distribution Service (DDS) implementation: the communication layer through which ROS 2
processes exchange data. OpenAMRobot's rc.1 instructions select CycloneDDS with
`rmw_cyclonedds_cpp`.
Sources: [OpenAMRobot middleware concepts](../reference/openamr-platform-sw/concepts.md#why-cyclonedds-is-mandatory)
and [rc.1 quick start](../reference/openamrobot-2/digital-twin/rc1/quick-start.md).

## Baseline 1

The project's named whole-robot simulation mission: drive to a station, lift,
grasp and retreat. It identifies an integration checkpoint, not hardware or
safety acceptance.
Source: [rc.1 mission terminology](../reference/openamrobot-2/digital-twin/rc1/capabilities.md).

## Platform contracts

The agreed messages, services, actions, schemas and rules that let software
components communicate consistently. Here, "contract" means a technical
interface, not a legal agreement. Shared definitions belong in the interfaces
repository, rather than being copied into individual applications.
Source: [OpenAMRobot Interfaces](https://github.com/openAMRobot/openamrobot-interfaces/blob/main/README.md).

## Bring-up

Starting and checking a system in stages: installation, first boot, inspection
and individual subsystem checks before whole-system operation.
Source: [the OpenAMRobot bring-up sequence](../learn/bring-up.md).

## Device packages

Integration bundles for a particular arm or device: its description,
controllers, motion-planning configuration, capabilities and diagnostics,
with the relevant UI and data mappings. They keep device-specific details
behind a common integration boundary. The manipulation repository describes
this as a development/integration scaffold, not an accepted common runtime API.
Source: [the manipulation framework and Device Package scope](https://github.com/openAMRobot/openamrobot-manipulation/blob/main/README.md).

**Next:** return to the [rc.1 quick start](../reference/openamrobot-2/digital-twin/rc1/quick-start.md)
or [choose a learning path](../start-here/index.md).

## rc.1 and Digital Twin

rc.1 is the first release candidate of OpenAMRobot 2.0: the release. The Digital Twin is the whole-robot simulation that
this release lets you install and run. "The rc.1 Digital Twin" means that simulation at that release.
Source: [rc.1 Digital Twin](../reference/openamrobot-2/digital-twin/rc1/index.md).

## Manifest

In this project, the manifest is a repository (`openamrobot-manifest`) that lists the repositories that make up the
software. It holds two kinds of list: a development list that follows branches, and a release snapshot that names the
exact commit of every repository, so that everyone installs the same software. The rc.1 quick start installs from it
with a bootstrap script.
Source: [manifest concepts](../reference/openamrobot-manifest/concepts.md).

## Launch profile

A run profile chosen when you start the simulation (`profile:=...`). It decides whether emulated devices sit between
the robot software and the physics: `fast` and `fine` have none (`fine` uses a smaller physics step), `firmware_sil`
(the default) and `faults` use device emulators on virtual CAN. The quick start uses `fast`.
Source: [launch profiles and arguments](../reference/openamrobot-2/digital-twin/rc1/launch.md).

## BOM and BOM issue

BOM is the bill of materials, the list of parts of the robot. An "issue" such as 7.17-F is one numbered version of that
list. The hardware architecture page is a reference snapshot of the older issue 7.14 and says which newer documents are in force; the project owner decides which issue is current.
Source: [hardware architecture](../reference/openamrobot-2/hardware-architecture.md).
