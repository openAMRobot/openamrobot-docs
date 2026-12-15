---
title: OpenAMRobot 2.0 roadmap and status
tags: [integrator, developer, partner]
status: active
description: Interactive roadmap of OpenAMRobot 2.0 at the 14 December 2026 snapshot (hardware rev23) - what we are building, the planned architecture, where each part stands with evidence, and the work to rc.2 and v2.0.0.
---

# OpenAMRobot 2.0 roadmap and status

**Snapshot:** 14 December 2026. Hardware: hardware rev23 issue 2 of 14 December 2026 (CAD and documents. Nothing is cut, printed, assembled, powered or measured. The stop circuit is not approved by the electrical lead, so no powered work is allowed.) Software: repositories read on 14 December 2026, 02:11 to 03:16 UTC, against the previous audit cutoff of 8 December 2026, 03:52 UTC. Compute comes in two exclusive variants: variant A, the standard build and the default in every view (Jetson Orin on the J401 carrier), and option B (Jetson AGX Thor Developer Kit with a DDR-240B-24 converter); never both. The text below that is not marked 14 December 2026 or rev23 is as of the snapshot of 8 December 2026, audit cutoff 03:52 UTC (previous: 7 December 2026 and 9 November 2026). Design values, delivery status, evidence and repository heads are at the snapshot; sections dated earlier are kept as history. Three configurations are kept apart: the 3D pages show Option A, the production configuration and main layout; Option B (the existing lab robot with its ZD motors and drives on the STM32 controller, the bench path) and the version 1 robot (that lab robot on its current Teensy stack) are reported separately on the Hardware and Progress pages. The pages are updated at each snapshot: some sections are generated from data files and others are edited by hand; check the date before relying on a status. `scripts/check_roadmap.py` checks the pages in CI.

**Canonical sources:** P-03 rev20.6 (the decision baseline of 8 November 2026; no newer revision exists, and the owner decisions of 26 November to 8 December 2026 are not yet entered in it), the procurement BOM of 7 December 2026 (a purchasing list for both drive options, without row ids or drawings; submitted by the electrical owner, not reviewed or approved by the project lead), BOM 7.17-G of 7 December 2026 (an engineering candidate with the same 146 rows as BOM 7.17-F and no new drawing), BOM 7.17-F of 3 December 2026 and its drawings (the row and drawing record; a design issue, not final: no harness cut, power-on or motion release), the [decisions register](https://github.com/openAMRobot/.github) (decisions.yaml, last changed 10 November 2026 at 87c8486; it lags these decisions, and its update is the open draft pull request .github #105), the default branches, releases, CI runs and open pull requests of the [openAMRobot repositories](https://github.com/openAMRobot) read again on 8 December 2026, and the simulation audit of 19 October 2026, which was not rerun. In the 3D model the chassis is taken from the full-robot CAD of 6 December 2026. The upper body follows the same CAD, with a 60 x 60 mm arm post (owner decisions of 7 December 2026; the CAD of 6 December still shows 60 x 120 mm, and no updated CAD was published at the audit cutoff). The 3D model draws the upper body at the positions of that CAD with the decided post; the component envelopes inside the base are still those of the 9 November 2026 model. The wheel geometry follows the same CAD (owner decision of 7 December 2026: track 401.2 mm, tyre diameter 199.8 mm); the 3D model still draws the earlier 0.400 m track. Where two sources disagree, the pages show the newer owner decision and list the conflict. Each status carries its evidence level: released; merged on the default branch; CI passed on a hosted runner; open pull request (not merged); document only; not verified.

**Milestones:** v2.0.0-rc.1 was published on 29 November 2026 as a pre-release: a Digital Twin release, software and simulation only. rc.2: target 18 December 2026, conditional on its gates (code freeze 11 December, qualification freeze 16 December). By the owner plan of 5 December 2026 (document only): M1, the first drive of a 2.0 robot, 8 January 2027 · M2 15 January 2027 · v2.0.0 22 January 2027 · contingency 29 January 2027. The Option B bench path on the existing lab robot (M1-Legacy) has dates in the project plan of 7 December 2026 (document only): a first lab session with de-energised steps on 8 December, firmware complete and bench-tested by 11 December, the lab robot running on Option B on 15 December; the Option A firmware is to be ready for hardware validation by 21 December. The public decisions register does not carry these dates yet. No bench result, unpowered or powered, was recorded for any configuration at the audit cutoff. The decisions register still records v2.0.0 on the date of the earlier plan, 18 December 2026; that conflict is listed on the pages and the register update is the open draft pull request [.github #105](https://github.com/openAMRobot/.github/pull/105). The earlier dates on the pages (Gate A, H-day 16 November, bench week, power-on) are historical. Dates are plans, not results.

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
| [Hardware](/assets/roadmap/hardware.html) | The three configurations (version 1 robot, Option B, Option A) with their evidence per level (host tests, SIL or Renode, unpowered bench, powered bench, physical motion), the procurement lists of 7 December 2026 for Option A and Option B (submitted, not approved), the row-level parts list from BOM 7.17-F (a design issue, not final), power distribution and the hardwired stop chain per the current drawings, with the owner decisions of 7 December 2026 that the BOM and the drawings do not show yet (24 V DC-DC converter for the hub-motor brakes, stop scope, lift supply and referencing, upper body from the CAD), the harness, the mass ledger, Option A and Option B shown separately, open design items and conflicts between sources |
| [Architecture](/assets/roadmap/architecture.html) | ROS 2 packages on the default branches and the rc.1 pins, firmware and hardware layers, the motion command path as recorded and on main, contracts, lifecycle, deployment, frames and interfaces, and an architecture review against upstream practice |
| [Progress](/assets/roadmap/progress.html) | The dated snapshot built from the repositories (what shipped since 9 November, rc.1 and rc.2, firmware for Options A and B, simulators, UI, embodied AI, hardware build status and milestones, each with its evidence level), followed by the earlier dated sections kept as history |

## Related

- [Project status](../../status.md) for the maturity of each documentation area.
- [OpenAMRobot 2.0 hardware architecture](hardware-architecture.md) and [dark-store pick simulation](dark-store-simulation.md) for the design detail behind the Robot and Hardware pages.
