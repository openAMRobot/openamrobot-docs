---
title: OpenAMRobot 2.0 roadmap and status
tags: [integrator, developer, partner]
status: active
description: Interactive roadmap of OpenAMRobot 2.0 at the 7 December 2026 snapshot - what we are building, the planned architecture, where each part stands with evidence, and the work to rc.2 and v2.0.0.
---

# OpenAMRobot 2.0 roadmap and status

**Snapshot:** 7 December 2026 (previous: 9 November 2026). Design values, delivery status, evidence and repository heads are at the snapshot; sections dated earlier are kept as history. The 3D pages show Option A, the main layout; Option B (the existing lab robot, the M1-Legacy bench path) is reported separately on the Hardware and Progress pages. The pages are regenerated at each snapshot; check the date before relying on a status. `scripts/check_roadmap.py` checks the pages in CI.

**Canonical sources:** P-03 rev20.6 (the decision baseline of 8 November 2026; no newer revision exists, and the owner decisions of 26 November to 7 December 2026 are not yet entered in it), the procurement BOM of 7 December 2026 (a purchasing list for both drive options, without row ids or drawings), BOM 7.17-F of 3 December 2026 and its drawings (the row and drawing record; a design issue, not final: no harness cut, power-on or motion release), the [decisions register](https://github.com/openAMRobot/.github) (decisions.yaml, last changed 10 November 2026 at 87c8486; it lags these decisions), the default branches, releases, CI runs and open pull requests of the [openAMRobot repositories](https://github.com/openAMRobot) read on 7 December 2026, and the simulation audit of 19 October 2026, which was not rerun. In the 3D model the chassis is taken from the full-robot CAD of 6 December 2026. The upper body follows the same CAD, with a 60 x 60 mm arm post (owner decisions of 7 December 2026; the CAD is being changed to that post). The upper body drawn in the 3D model and the component envelopes are still those of the 9 November 2026 model. Where two sources disagree, the pages show the newer owner decision and list the conflict. Each status carries its evidence level: released; merged on the default branch; CI passed on a hosted runner; open pull request (not merged); document only; not verified.

**Milestones:** v2.0.0-rc.1 was published on 29 November 2026 as a pre-release: a Digital Twin release, software and simulation only. rc.2: target 18 December 2026, conditional on its gates (code freeze 11 December, qualification freeze 16 December). By the owner plan of 5 December 2026 (document only): M1, the first drive of a 2.0 robot, 8 January 2027 · M2 15 January 2027 · v2.0.0 22 January 2027 · contingency 29 January 2027. M1-Legacy, the Option B bench path on the existing lab robot: no date set. The decisions register still records v2.0.0 on the date of the earlier plan, 18 December 2026; that conflict is listed on the pages and the register update is in preparation as a pull request in openAMRobot/.github. The earlier dates on the pages (Gate A, H-day 16 November, bench week, power-on) are historical. Dates are plans, not results.

!!! warning "Status, not acceptance"
    No physical acceptance is recorded yet for any part of OpenAMRobot 2.0. Simulation results ran at about 0.1 of real time with test fixtures and mock hardware in places; they are not safety evidence. The hardwired stop chain is the only safety function, and its start, latch, stop and release sequence is not yet approved. A stop is to remove power from traction, both arms and the lift (owner decision of 7 December 2026); the drawings still show a traction-only stop and are under correction. Nothing in rc.2 is proven on a moving 2.0 robot.

!!! note "How to read the status"
    Every item shows three separate things: its delivery status (merged and tested, merged untested, in review, in progress, documented only, not started, blocked), its runtime evidence (rounded badge) and its physical acceptance (pointed badge). Dates marked as proposed targets are not yet confirmed.

## Interactive roadmap

Six linked pages: Overview, Robot, Exploded view, Hardware, Architecture and Progress. On a phone, open the full-screen version.

<a class="oamr-button oamr-button--primary" href="/assets/roadmap/index.html" target="_blank" rel="noopener">Open full screen</a>

<div class="oamr-frame oamr-frame--tall">
<iframe src="/assets/roadmap/index.html" title="OpenAMRobot 2.0 roadmap" loading="lazy" allow="fullscreen"></iframe>
</div>

## What each page shows

| Page | What you find there |
|---|---|
| [Overview](/assets/roadmap/index.html) | The whole system on one map with the status of every part, the plan to rc.2 and v2.0.0, and the shared base of release 001 and 2.0 |
| [Robot](/assets/roadmap/robot.html) | The 2.0 robot, Option A, in 3D with its configuration switches, sensor coverage, and the simulation evidence per subsystem |
| [Exploded view](/assets/roadmap/exploded.html) | The same 3D model assembled, exploded by subsystem, with the base opened (internal components raised above the deck, with name labels) or as a cutaway, with a numbered component list (BOM rows, geometry type and public source), build stages by subsystem (a grouping for orientation, not an assembly instruction), a guided tour and a rendered tour video (the two video files were rendered on 7 and 8 December 2026 from the current model) |
| [Hardware](/assets/roadmap/hardware.html) | The procurement lists of 7 December 2026 for Option A and Option B, the row-level parts list from BOM 7.17-F (a design issue, not final), power distribution and the hardwired stop chain per the current drawings, with the owner decisions of 7 December 2026 that the BOM and the drawings do not show yet (24 V DC-DC converter for the hub-motor brakes, stop scope, lift supply and referencing, upper body from the CAD), the harness, the mass ledger, Option A and Option B shown separately, open design items and conflicts between sources |
| [Architecture](/assets/roadmap/architecture.html) | ROS 2 packages on the default branches and the rc.1 pins, firmware and hardware layers, the motion command path as recorded and on main, contracts, lifecycle, deployment, frames and interfaces, and an architecture review against upstream practice |
| [Progress](/assets/roadmap/progress.html) | The dated 7 December 2026 snapshot built from the repositories (what shipped since 9 November, rc.1 and rc.2, firmware for Options A and B, simulators, UI, embodied AI, hardware build status and milestones, each with its evidence level), followed by the earlier dated sections kept as history |

## Related

- [Project status](../../status.md) for the maturity of each documentation area.
- [OpenAMRobot 2.0 hardware architecture](hardware-architecture.md) and [dark-store pick simulation](dark-store-simulation.md) for the design detail behind the Robot and Hardware pages.
