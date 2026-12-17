---
title: Builder path
description: Assemble, bring up, calibrate and accept a physical OpenAMRobot platform through controlled checks.
---

# Builder path

For people assembling, bringing up and maintaining the physical platform.

<div class="oamr-path"><span>Prepare</span><b>→</b><span>Source</span><b>→</b><span>Assemble</span><b>→</b><span>Bring up</span><b>→</b><span>Calibrate</span><b>→</b><span>Accept</span></div>

!!! info "What you can do today"
    The robot is not built yet, and the build pages below are in preparation. Today you can study the design:

    - [Hardware architecture](../reference/openamrobot-2/hardware-architecture.md): the subsystems and parts (an older BOM issue, marked as history on the page).
    - [Reference mobile base: hardware architecture](../reference/openamr-platform-hw/concepts.md): the existing base.
    - The parts in 3D with numbered components and build stages: [exploded view](/assets/roadmap/exploded.html).
    - [From the twin to hardware](../reference/openamrobot-2/digital-twin/rc1/hardware-integration.md): how the simulation relates to the hardware (proposed).


Follow [Build](../build/index.md) from workspace preparation through assembly, first power-on, calibration and acceptance. Use `openamr-platform-hw` for canonical CAD, BOM and manufacturing source; `openamr-platform-fw` for embedded firmware; and `openamr-platform-sw` for ROS 2 integration.

**Finish when:** the build has passed documented electrical, motion, sensing and software acceptance checks and has a recorded configuration baseline.
