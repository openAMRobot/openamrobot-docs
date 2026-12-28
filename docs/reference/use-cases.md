---
title: Reference use cases
tags: [integrator, partner, developer]
status: planned
description: How the general OpenAMRobot platform is applied to concrete workflows, the OpenAMRobot 2.0 reference use case and dark-store picking for OpenAMRobot 3.0, and how to propose the next reference use case.
---

# Reference use cases

**For:** integrators, pilot partners and contributors who want to see the general platform applied to one concrete job.

OpenAMRobot is a general mobile manipulator: a mobile base, a lift, two arms, perception and an arm-agnostic manipulation layer. A reference use case applies that platform to one defined workflow and records its environment, constraints, evidence and status. Use cases add configuration, skills and test scenes on top of the platform; they never fork it.

OpenAMRobot 2.0 is built to a confidential reference use case (Use Case 1); it is documented here when it can be made public. Grocery and dark-store picking are reference use cases for OpenAMRobot 3.0.

## Current use cases

| Use case | Domain | Robot | Evidence today | Status |
|---|---|---|---|---|
| Use Case 1 | confidential | OpenAMRobot 2.0 | requirements baseline and decision record (internal) | v2.0.0-rc.1 published 29 Nov 2026 (pre-release); rc.2 published 28 Dec 2026 (pre-release, software and simulation only); v2.0.0 target 22 Jan 2027 (owner plan of 5 Dec 2026; the decisions register still records 18 Dec 2026). No 2.0 robot is built; the first drive (M1) is planned for 8 Jan 2027, and no bench result exists at 8 Dec 2026 |
| [Dark-store picking](#dark-store-picking) | Grocery and q-commerce | OpenAMRobot 3.0 | Interactive simulation; pilot scope defined | Simulation live (visualization only); pilot planned for 2027 on OpenAMRobot 3.0 |

### Dark-store picking

Visualization only; grocery requirements belong to OpenAMRobot 3.0 and do not drive the 2.0 design.

![The robot at a shelf in a hub at lunch peak: one arm reaches into the shelf, order totes stand on the robot. Simulation visualization.](../assets/simulation/grocery-hub-order-picking.jpg){ width="640" }

*Still from the first video below, order picking at lunch peak. OpenAMRobot 2.0, simulation visualization: not a photograph, not a recording of a robot and not a test.*

#### Three workflow videos

Three short videos show the OpenAMRobot 2.0 model in generic grocery sites. The workflows are the ones described by the Botshare grocery pages; the robot steps are development targets, shown in simulation.

| Video | What it shows | Length |
|---|---|---|
| [Hub: replenish and pick](https://github.com/openAMRobot/openamrobot-docs/blob/main/evidence/2026-12-28-grocery-videos/media/grocery-01-hub-replenish-and-pick.mp4) | The robot refills a pick face from the reserve rack, then picks two orders next to a human picker and brings them to the packing bench | 60 s |
| [Store: shelf-ready case exchange](https://github.com/openAMRobot/openamrobot-docs/blob/main/evidence/2026-12-28-grocery-videos/media/grocery-02-store-case-exchange.mp4) | The robot takes an empty shelf-ready tray out of the shelf and puts a full case in its place | 58 s |
| [Store before opening: morning readiness](https://github.com/openAMRobot/openamrobot-docs/blob/main/evidence/2026-12-28-grocery-videos/media/grocery-03-store-morning-readiness.mp4) | The robot fills gaps, sets a bottle straight and reports one true stockout | 52 s |

What to know before you watch:

- **They are simulation visualizations made with the roadmap renderer.** They are not a recording of a robot, not a capture of the robot software and not a test. Nothing in them was tested, measured, certified or deployed. Every frame says so, and shows the speed factor of the moment.
- **The robot model is hardware rev 4.6 issue 6 (interim)**, configuration A1. The roadmap pages of this site still show rev23 until the roadmap update is merged.
- **The videos show the OpenAMRobot 2.0 model.** Grocery requirements still belong to OpenAMRobot 3.0 and do not drive the 2.0 design.
- **Four-wheel steering and the longer lift are roadmap items in design.** The videos show the current robot: differential drive and the current lift.
- **Small contacts remain.** In the hub and morning-readiness videos, fingers touch neighbouring products by up to about 1 cm in a few places. The collision checks of the scenes are described in the [evidence note](https://github.com/openAMRobot/openamrobot-docs/blob/main/evidence/2026-12-28-grocery-videos/README.md).
- The videos play in the GitHub viewer. They are 1920 x 1080, no sound, 19 MB each.

The robot picks packaged goods from normal shelves into two front totes, carries the order to a packing table and unloads it there. People keep the products and exceptions the robot is not set up for. The aim is one measurable contribution in an existing hub, not full-order automation.

<a class="oamr-button oamr-button--primary" href="../openamrobot-2/dark-store-simulation/">Open the simulation</a>

What the simulation has already fixed for a first pilot:

- Robot-picked products sit on the middle shelves, about 0.5 to 1.4 m; top shelf and floor level stay with people.
- Cartons face the aisle with their narrow side, and facings leave about 17 mm for the gripper fingers.
- Products are grouped by shelf height, because each lift move adds cycle time.
- Both front totes get a riser so the arms reach the tote floor.

Pilot metrics: picks per hour, SKU coverage, task success, interventions per 100 tasks, uptime and human hours captured or reallocated. See [Retail and replenishment](../solutions/retail.md) and the [pilot framework](../solutions/pilot-framework.md).

## What every reference use case documents

| Element | Content |
|---|---|
| Workflow | The task, where it starts and ends, and what people keep |
| Environment | Site type, shelf or station geometry, floor, objects |
| Robot configuration | Base, lift, arms, end effectors, cameras, configuration IDs |
| Constraints found | Limits found in simulation or on site, with the rule that follows |
| Metrics | The acceptance metric and the human baseline it is compared with |
| Evidence | Simulation, bench test or pilot data, with dates |
| Status | Concept, simulated, piloted or deployed |

## Propose a use case

Open a thread in [GitHub Discussions](https://github.com/orgs/openAMRobot/discussions) with the workflow, the site, the objects handled, daily volumes and the metric that would make it worth automating. A use case is added here once it has a defined workflow and at least simulation evidence.

## Related pages

- [Dark-store pick simulation](openamrobot-2/dark-store-simulation.md)
- [OpenAMRobot 2.0 design](openamrobot-2/index.md)
- [Solutions](../solutions/index.md)
