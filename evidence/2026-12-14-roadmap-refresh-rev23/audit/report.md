# Repository status audit, 14 December 2026

Previous snapshot: audit of 8 December 2026, cutoff 2026-12-08 03:52 UTC. Scales and evidence rules as in STATE.md
"Roadmap audit of 8 December 2026" and "Roadmap refresh of 7 December 2026": "No link, no move".

## Read windows

| Read | Window (UTC) | Repositories | What |
|---|---|---|---|
| API | 2026-12-14 02:11:07 to 02:24:55 | openamr-platform-sw, openamr-upperbody-sw, openamrobot-docs, .github | heads, pull requests since the cutoff, reviews, check runs, workflow runs and their jobs (`read_log.txt`, 379 calls) |
| git | 2026-12-14 03:05 | the twelve read-only repositories | default branch heads, merges since the cutoff, file reads (`ro_heads.txt`, `supplement_git_reread.md`) |
| API | 2026-12-14 03:14:55 to 03:16 | openamrobot-release | pull requests, reviews, workflow runs, check runs since the cutoff (`read_log_release_api.txt`) |
| API | 2026-12-14 03:14:55 to 03:16 | audits (private) | read as evidence only; nothing is quoted here |

A read-only attach of openamrobot-manifest, openamr-upperbody-fw, openamr-platform-fw, openamrobot-interfaces,
openamrobot-ui, openamr-platform-hw, openamr-upperbody-hw, openamrobot-manipulation, openamr, openamrobot-comm and
openamrobot-embodied-ai gives git reads only (public repositories); the API refuses their pull requests, reviews and
workflow runs without a push attach, which was not requested. Their rows keep the 8 December 2026 verification and say so.

## Heads

| Repository | Head | Read |
|---|---|---|
| openamr-platform-sw | 19c62eb7dc37 (main) | API |
| openamr-upperbody-sw | ea2005923d28 (main) | API |
| openamrobot-docs | 30b70778b65f (main) | API |
| .github | 5af19f0b91de (main) | API |
| openamrobot-release | 5f74990 (main) | git and API |
| openamrobot-manifest | 9681daf | git |
| openamrobot-interfaces | 3e2bee2 | git |
| openamrobot-ui | 185d6a2 | git |
| openamr-platform-fw | 7455e0a | git |
| openamr-upperbody-fw | 43def44 | git |
| openamrobot-embodied-ai | 32f0560 | git |
| openamr-upperbody-hw | 464e3bc | git |
| openamr-platform-hw | 54ebd60 | git |
| openamrobot-manipulation | 13565a5 | git |
| openamr | c652719 | git |
| openamrobot-comm | a332dcc | git |
| audits | 1479189 | git (private) |

## The four named verifications

1. **wheel_separation 0.400 against 0.4012 (issue 240).** Platform main 19c62eb keeps wheel_separation 0.400
   (gazebo_control.xacro line 37, robot.sdf line 656). Only the SIL plant moved: sil.yaml sets 0.411 (platform-sw #243),
   a calibration, not a measured track. The decided CAD track is 0.4012 m. Issue 240 is open. No URDF change in this
   refresh: the error is not confirmed as an error of the description (the value is a placeholder under an open decision).
2. **upperbody-sw PR 170 pins.** Open, head 388b1eb, behind main, pins platform-sw 19c62eb in the Baseline 1 and Build 1
   workflows; two checks red (the branch lacks the coverage checker of #167); no approval.
3. **Manifest PR 30.** Not merged: its head c1c7be4 is not on manifest main 9681daf (git). It pins platform 27fb05b
   and upperbody 24edb9e. Its review state and runs could not be read.
4. **upperbody-fw 43def44.** Holds governance files only: no lift controller source on main (git).

## openamrobot-release (API, 14 December 2026)

- Main moved to 5f74990: release #14 approved and merged on 12 December 2026 (pinned release actions, failure
  diagnostics); Navigation pinned install and Repository quality green on it (runs 48916874301, 48916874631).
- Release #26 (rc.2 qualification and acceptance evidence): draft, head e2b6214 (12 December 2026), no review, merge
  conflicts with main, DCO check waiting for action on its head. Last runs green on 94d5da5 (9 December 2026).
  No gate changed state.
- Release #15 (label v0.0.1 compute plans as historical): draft, changes requested on 12 December 2026.
- Release #16: Navigation pinned install failed on 4f91b73 (8 December 2026); draft.
- Release #24: draft, green.

## Capability coverage

92 rows in eight groups (91 before; one added: grocery dark store scene in MuJoCo, upperbody-sw #169).
`changed_rows.txt` lists every row with its old and new state. Rows whose status changed in the API read:
2, 4, 6, 12, 13, 14, 17, 19, 21, 24, 33, 34, 35, 36, 37, 38, 39 and the added row 42. Rows changed by the git
re-read: Upper Body page (ui #86, 03423c1) and Task API: simulator-independent Gym foundations (embodied-ai #15,
32f0560) moved to default branch. Rows annotated without a move: Gym backend, Task API (Gym), Held-out evaluation,
UNKNOWN and stale data (ui #89 on main, 8b50f1a), the Teensy row (platform-fw #76, 1bf2df3), What the operator can
observe (ui #55, 185d6a2), Lift node firmware (43def44: governance files only). Release rows Regression,
Qualification gates for rc.2 and Evidence archive carry the release API read.

## Findings outside the rows

- The lint jobs of openamr-platform-sw skip test_copyright.py without naming a tracking issue on the same line.
- Delivery is never verification: merges since the cutoff are host-tested or simulated at most; nothing ran on 2.0 hardware.
