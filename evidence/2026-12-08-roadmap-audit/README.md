# Roadmap audit of 8 Dec 2026: record, checks and before and after pictures (evidence)

Base: `4847415` (main, pull request 110). Every picture here is a screenshot of a roadmap page rendered in a headless
browser. None is footage or a photograph of a real robot. Nothing here is physical, safety or release evidence.

## 1. Cutoff and method

| Item | Value |
|---|---|
| Audit cutoff | 2026-12-08 03:52 UTC |
| Repositories read | 8 Dec 2026, 03:56 to 04:25 UTC (previous read: 7 Dec 2026, 02:39 to 02:55 UTC) |
| Docs revision audited | `4847415`, deployed by the Documentation run 47979547321 |
| Refresh before the pull request | 8 Dec 2026, 05:59 and 06:16 UTC, see section 5 |

Method. Three versions of the site were compared first: the public site, docs main and a fresh local build. The six
roadmap pages were byte-equal in all three. Then every status statement of the six pages was compared with the
repositories: default branch heads, merged and open pull requests, reviews, integration branches, release pins,
workflow runs and what their jobs executed. Firmware, hardware, electronics and CAD statements were compared with the
firmware branches and reviews, BOM 7.17-F and its drawings, the two newer BOM documents and the full-robot CAD of
6 Dec 2026 (the documents and the CAD are not in this repository). Each finding went into one coverage table and was
fixed on the pages, kept as dated history, or recorded with the evidence that is missing.

Status is stated on two separate scales. Delivery: proposed; open pull request; merged into an integration branch;
merged into the default branch; in a named release candidate. Verification: documented; built; host-tested; simulation
or SIL-tested; bench-tested; demonstrated on a named physical robot. Simulation, host tests, Renode and SIL are
development evidence only. SKIP and BLOCKED are not PASS. A result that was not seen run is NOT RUN.

## 2. Repositories covered (default branch head at the read)

| Repository | Head | Change since 7 Dec 2026, 02:55 UTC |
|---|---|---|
| `openamr-platform-sw` | `27fb05b` | pull requests 217, 214 and 53 merged on 7 Dec 2026 |
| `openamr-upperbody-sw` | `24edb9e` | no merge; new heads on open pull requests |
| `openamrobot-interfaces` | `3e2bee2` | no merge; new draft 49 (ArmStatus contract) |
| `openamrobot-manipulation` | `13565a5` | none |
| `openamrobot-ui` | `736c6c5` | no merge; pull request 89 has a new head |
| `openamrobot-embodied-ai` | `5a08ccd` | no merge; new draft 15 (Gym foundations, task API) |
| `openamrobot-manifest` | `9681daf` | no merge; new draft 30 (rc.2 working pins) |
| `openamrobot-release` | `b1bbe45` | none on main; draft 26 holds the rc.2 gate list |
| `openamrobot-comm` | `a332dcc` | none (no code yet) |
| `.github` | `1e24764` | no merge; pull requests 105, 106 and 107 opened |
| `openamrobot-docs` | `4847415` | pull requests 111, 108 and 110 merged |
| `openamr-platform-fw` | `bb03151` | no merge; integration branch `fw6/integration-ab` at `27ca0e6` unchanged since 5 Dec 2026 |
| `openamr-upperbody-fw` | `8f60a4e` | no merge; pull requests 21 and 22 open |
| `openamr-platform-hw` | `54ebd60` | none |
| `openamr-upperbody-hw` | `464e3bc` | none |
| `openamr` (version 1, legacy) | `c652719` | none |

One private repository of the organisation was read as a map only; nothing from it is quoted. Three archived legacy
repositories were skipped.

## 3. Coverage table: summary counts

The table itself is a working file of the audit and is not published. It has 220 rows.

| Disposition | Rows |
|---|---|
| Fixed on the pages | 180 (91 of them are the rows of the new capability view) |
| Kept as dated history, labelled with its date | 10 |
| Recorded with the missing evidence or an external dependency | 21 |
| Checked, no change needed | 9 |

By area (fixed / dated history / missing evidence or external dependency / no change needed): site, snapshot and
vocabulary 11 / 0 / 0 / 0; platform and navigation 31 / 0 / 0 / 0; upper body and manipulation 12 / 0 / 1 / 0;
simulation 17 / 0 / 1 / 0; operator UI 11 / 0 / 1 / 0; embodied AI and data 13 / 0 / 1 / 0; release and installation
14 / 0 / 1 / 0; contracts across repositories 18 / 0 / 1 / 0; firmware 31 / 0 / 2 / 0; hardware, electronics and CAD
16 / 0 / 7 / 9; architecture figures 3 / 2 / 3 / 0; dated history and governance 3 / 8 / 3 / 0.

## 4. Checks and results (8 Dec 2026, on the tree of this change)

| Check | Result |
|---|---|
| Sync audit of the two viewer pages | 126 parts, 0 mismatches, 0 errors. Run in two steps with the logic of `scripts/audit_sync.js` (robot page at 640 x 360, then the exploded page), because one run does not finish under software rendering |
| `scripts/check_roadmap.py` | passed: 6 pages, snapshot 8 Dec 2026 |
| Unit tests in `scripts/tests` | 150 tests passed with numpy; 150 passed with numpy blocked, as in the hosted workflow |
| Unit tests in `tests` | 4 and 11 tests passed |
| `scripts/check_docs.sh` | passed, 0 warnings |
| `mkdocs build --strict` | built, 0 warnings |
| `scripts/roadmap_model/parity.py --ci` | warn only, unchanged: 50 mapped items, 24 matched, 3 out of tolerance, 8 pending |
| Offline link check of the built site (lychee 0.24.2) | 50,402 links, 0 errors, 8,589 excluded |

Preview of the built site in headless Chromium at 1440 x 900 and 390 x 844:

- Overview, Progress, Architecture and Hardware: no script error, no horizontal page overflow, every same-page link
  resolves, and every table wider than the screen scrolls inside its own frame.
- Looked at: the navigation, the capability view with its legend, the overview system map (also with one legend button
  pressed), the gates table, the history divider, one opened collapsed section, the architecture figures that changed
  (planned motion path, layered stack, deployment, interfaces, lifecycle), the hardware configuration and evidence
  tables, the conflicts section and the procurement table.
- Filters of the findings and traceability tables on the Progress page: 167 rows without a filter, 88 with a text
  filter, 98 with a class filter, 167 after reset.
- Exploded view: the viewer loads with the model (software rendering).
- Robot page: a screenshot of the live 3D view does not finish under software rendering. Seen instead: the page with
  the 3D view switched off (text, tables, links), and the sync audit, which loads the live scene and reads all 126
  parts without a page error. The look of the live 3D view was not seen.

Rendered values compared with the coverage table: cancellation of a navigation goal (merged into the default branch,
host-tested, not in rc.1); the ArmStatus message (a draft contract, documented, no producer and no consumer); the
RGB-D base camera in Gazebo (simulation only); the unpowered bench row of the hardware evidence table (none recorded
for all three configurations); the gate "Firmware host tests" (due 8 Dec 2026, Pending). All five agree.

## 5. Refresh before the pull request (8 Dec 2026, 05:59 and 06:16 UTC)

Docs main had not moved. The 106 pull requests and issues and the 34 workflow runs that the current content cites
were read again, and the 15 default branch heads of the page footers. No head had moved and no run had changed. Six
pull requests had changed after the cutoff, and three statements were corrected:

- openamrobot-release 26: main was merged into it (head `3db8996`); its gate file is unchanged, 13 gates Pending.
- openamrobot-ui 84: main was merged into it and the approval of 7 Dec 2026 was dismissed.
- .github 106: changes requested on 8 Dec 2026.
- openamrobot-manifest 30 and .github 107 received review comments, and openamr-upperbody-sw 119 a label: no
  statement on the pages changed.

The second read at 06:16 UTC found no further change.

## 6. Not verified

- No bench record exists: neither an unpowered nor a powered step for the version 1 robot, Option B or Option A.
- The dates of the firmware and bench track and BOM 7.17-G rest on documents only; the decisions register does not
  carry them yet.
- The procurement BOM of 7 Dec 2026 is submitted, not approved; the answers to the open questions on it did not exist.
- No CAD newer than 6 Dec 2026 exists; the wheel values are not yet confirmed against the CAD by the mechanical owner.
- Not checked: the datum of the lift heights in the software model against the decided arm axis range; the status
  messages of the firmware branch against the draft interface; three rows of the interfaces figure.
- Results quoted "as recorded on 7 Dec 2026" were not opened again.
- History blocks were not re-audited beyond the rows listed in the table of resolved history rows on the Progress page.
- The 3D model geometry and the media are those of the refresh of 7 Dec 2026 and were not rendered again: the model
  still draws a 0.400 m track where 401.2 mm is decided.
- Production can only be checked after the merge: the six public pages must show "Snapshot 8 Dec 2026".

## 7. Pictures

`before_*` is docs main at `4847415`, `after_*` is the build of this change. Desktop is 1440 x 900, mobile 390 x 844;
figures are cut to their own height.

| Subject | Before | After |
|---|---|---|
| Progress: capability view | `before_progress_capability_view_desktop.jpg`, `_mobile.jpg` (the ten-row panel of 7 Dec 2026) | `after_progress_capability_view_desktop.jpg`, `_mobile.jpg`; `after_progress_gates_desktop.jpg` (new) |
| Overview: system map | `before_index_system_map_desktop.jpg`, `_mobile.jpg` | `after_index_system_map_desktop.jpg`, `_mobile.jpg` |
| Architecture: state section | `before_architecture_state_desktop.jpg`, `_mobile.jpg` | `after_architecture_state_desktop.jpg`, `_mobile.jpg` |
| Architecture: planned motion path | `before_architecture_motion_plan_desktop.jpg`, `_mobile.jpg` | `after_architecture_motion_plan_desktop.jpg`, `_mobile.jpg` |
| Architecture: deployment | `before_architecture_deploy_desktop.jpg`, `_mobile.jpg` | `after_architecture_deploy_desktop.jpg`, `_mobile.jpg` |
| Architecture: layered stack | `before_architecture_stack_desktop.jpg` | `after_architecture_stack_desktop.jpg` |
| Hardware: configurations | `before_hardware_config_desktop.jpg`, `_mobile.jpg` | `after_hardware_config_desktop.jpg`, `_mobile.jpg`; `after_hardware_evidence_table_desktop.jpg`, `_mobile.jpg` (new) |
| Hardware: conflicts between sources | `before_hardware_conflicts_desktop.jpg` | `after_hardware_conflicts_desktop.jpg` |

Added after the audit cutoff, on 8 Dec 2026: `rear_switch/` (the on/off switch on the rear panel of the 3D model: measured CAD numbers, before and after pictures, build scripts, node hashes).
