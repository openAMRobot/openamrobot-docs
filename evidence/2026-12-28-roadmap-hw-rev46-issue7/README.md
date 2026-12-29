# Evidence: roadmap update of 28 December 2026, hardware rev 4.6 issue 7 (interim)

Branch `roadmap/hw-rev4.6-issue6` (the name is historical), base `0d2d593`. The update moves the hardware sections of the six
roadmap pages, the 3D model, the static picture of the exploded view and the six pictures of the CAD model to hardware rev 4.6
issue 7 (package of 28 December 2026, model rev24), names the published pre-release v2.0.0-rc.2 and adds the page
"Electronics and wiring, rev 4.6 issue 7 (PRELIMINARY)". Nothing was cut, printed, built, wired, powered or measured by the design team.

## Source

The public extract of the package in openamr-platform-hw, folder `mechanical/cad/OpenAMRobot_2.0_rev4.6`. The files that were
read and their SHA-256 values are in `scripts/roadmap_model/rev46/SOURCE.txt`.

## Folders

| Folder or file | Content |
|---|---|
| `logs/` | Outputs of the generator steps and the checks. Paths of the PC are replaced by the words TMP, TOOLS and PC. `public_filter_counts.txt` and `decision_check_counts.txt`: numbers of findings of the two public checks, here and on `main` |
| `screenshots/` | 22 pictures of the built site at 375 and 1280 px, made by `page_check.js`. `after_tour*`: the guided tour of the exploded view, stopped at that second. Pictures of the pages before rev 4.6: `before_*` in `evidence/2026-12-27-roadmap-hw-rev46/screenshots/` |
| `page_check.js` | Browser check of the built site: console errors, failed requests, horizontal scroll, broken pictures, 3D model, videos |
| `old_terms.py`, `old_terms_count.tsv` | Search for superseded terms, and its count per term and file before and after. This folder is not counted |
| `withdrawn_proof.py` | Proof that the replaced check of `check_roadmap.py` fails when the withdrawn part is put back |
| `revert_run.py` | The tests of this branch with the scripts of `main` put back |

The six pictures of the CAD model and the static picture were rendered with the scripts in
`evidence/2026-12-27-roadmap-hw-rev46/render/`.

## Generator steps that did not run

`urdf_expand.py`, `design_intent/run_all.py`, `build.py` and `export_layout.py`: they need cadquery and xacro, which are not
installed on the PC of this update. The layout of 14 December 2026 is the base that `rev46.py` rewrites. `parity.py` ran again on 29 Dec 2026 against the source commits of 14 Dec 2026 (openamr-platform-sw fbfa613, openamr-upperbody-sw adc6275).

The two tour videos on `exploded.html` were not made again.

## Checks

The results are in `logs/` and in the pull request. The checks ran on a Windows PC, not in the CI image.
