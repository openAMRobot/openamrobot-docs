# Evidence: roadmap update of 27 December 2026, hardware rev 4.6 issue 6 (interim)

Branch `roadmap/hw-rev4.6-issue6`, base `6cdd6e6`. The update moves the hardware sections of the six roadmap pages, the 3D
model and the static picture of the exploded view to hardware rev 4.6 issue 6 (package of 26 December 2026, model rev24).
Nothing is cut, printed, assembled, powered or measured.

## Source

The public extract of the package in openamr-platform-hw, branch `hw/rev4.6-issue6`, folder
`mechanical/cad/OpenAMRobot_2.0_rev4.6`. The files that were read and their SHA-256 values are in
`scripts/roadmap_model/rev46/SOURCE.txt` (body manifest and STEP content lists of configurations A1 and B1, the BOM sheets,
the cable route list, the revision table, the Thor option kit STEP, and the SHA-256 of the two full assembly STEP archives).

## Folders

| Folder or file | Content |
|---|---|
| `render/stills.js`, `render/stills_caption.py` | The six pictures of `docs/assets/roadmap/media/hardware/` (1920 x 1080, label, 640 px thumbnails) |
| `render/exploded_static.js`, `render/exploded_static_palette.py` | The static picture `docs/assets/roadmap/model/exploded-static.png` |
| `render/page_check.js`, `render/section_shot.js` | Headless browser check of the pages and the screenshots |
| `offline_links.py` | Offline link check of the built site, used because lychee is not installed on the PC of this update |
| `screenshots/` | `before_*` from `main` at `6cdd6e6`, `after_*` from this branch, at 375 and 1280 px; `after_*_section_rev46_*` show the new sections |
| `logs/` | Outputs of the generator steps and the checks |

## Generator steps that ran

`rev46_pack.py` (pack from the public package), `step_boxes.py` (boxes of the Thor option kit STEP), `rev46.py`,
`scene_dump.js`, `analyse.py`, `mass_export.py`, `rev46.py --mass`, `parity_dump.js`, `hardware_sections.py`,
`rev46_pages.py`, `scripts/audit_sync.js`.

## Generator steps that did not run

- `urdf_expand.py`, `design_intent/run_all.py`, `build.py`, `export_layout.py`: they need cadquery and xacro, which are
  not installed on the PC of this update. The layout of 14 December 2026 is the base that `rev46.py` rewrites.
- `parity.py`: it needs the source checkouts with the URDF meshes. A run without them gave 0 matched items and was
  discarded; `parity_report.csv` and `parity_summary.json` are those of 14 December 2026. The list `roadmap_only` of
  `link_map.yaml` is the one of this run.

## Checks

See `logs/` and the pull request. The checks ran on a Windows PC, not in the CI image. `mkdocs build --strict` ran with
the social cards plugin switched off, because cairo is not installed there.
