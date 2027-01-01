# Evidence: roadmap update of 1 January 2027, hardware rev 4.6 issue 8 (interim)

Branch `roadmap/hw-rev4.6-issue8`, base `1d0cb43`. The update moves the hardware sections of the six roadmap pages and the
3D model to hardware rev 4.6 issue 8 (package of 30 December 2026, model rev24), and names issue 8 on three reference pages.
Nothing was cut, printed, built, wired, powered or measured by the design team.

## Source

The public extract of the package in openamr-platform-hw, draft pull request 57 at commit `b9eb1b2`, folder
`mechanical/cad/OpenAMRobot_2.0_rev4.6`. The files that were read and their SHA-256 values are in
`scripts/roadmap_model/rev46/SOURCE.txt`. The boxes of the Thor option kit were read from its STEP of issue 8 with
`scripts/roadmap_model/step_boxes.py`.

## Folders

| Folder or file | Content |
|---|---|
| `logs/` | Outputs of the generator steps and the checks. Paths of the workspace are replaced by the words TMP, REPO, HWREPO, PC and PYTHON |
| `logs/revert_run.txt` | The tests of this branch with `rev46_pack.py` of `main` put back: 3 of the new or changed tests fail |

## Generator steps

Ran in a Linux workspace: `rev46_pack.py`, `rev46.py`, `scene_dump.js`, `analyse.py`, `mass_export.py`, `rev46.py --mass`,
`parity_dump.js`, `parity.py --sync-roadmap-only` (openamr-platform-sw fbfa613, openamr-upperbody-sw adc6275,
openarm_description 14ff67b), `hardware_sections.py`, `rev46_pages.py`, `audit_sync.js`, `check_roadmap.py` (with the
private list of names), the unit tests, `check_docs.sh` and `parity.py --ci`.

Did not run: `urdf_expand.py`, `design_intent/run_all.py`, `build.py` and `export_layout.py`; the layout of 14 December
2026 is the base that `rev46.py` rewrites, as on 29 December 2026. `mkdocs build --strict` stopped in the workspace because
its network does not reach the font host of the theme; it runs in CI.

## Not made again

The six stills in `docs/assets/roadmap/media/hardware/` and the static picture of the exploded view show rev 4.6 issue 7;
their captions say so. The two tour videos of `exploded.html` show rev23, and the page says so.
