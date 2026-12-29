# Evidence: roadmap refresh of 14 Dec 2026, hardware rev23 and repository audit

Status of hardware rev23: CAD and documents. Nothing is cut, printed, assembled, powered or measured. The stop circuit is not
approved by the electrical lead, so no powered work is allowed. Nothing in this folder is a physical, powered or measured result.

| File | What |
|---|---|
| ~~`OpenAMRobot_2.0_rev23_roadmap_data_pack_issue2_2026-12-14.zip`~~ | rev23 data pack, issue 2, as received from the Product Owner. **Removed from the current tree on 21 Dec 2026** at the project lead's request; a verified copy is in the project's own archive (upload checked on 26 Dec 2026: zip test ok, 38 members, sha256 below matches after download); the content is still in the git history. sha256 `32b42ab432c6de33cd100604c8365e37f1a7160e817818f53a3f34dd87aea328` |
| `botshare_logo_for_roadmap.zip` | chest logo files, as received from the Product Owner |
| `SHA256SUMS` | sha256 of the logo archive (`sha256sum -c SHA256SUMS`); the checksum of the removed data pack is in the row above |
| `audit/report.md` | repository status audit: read windows, heads, the four named verifications, release, changed rows |
| `audit/read_log.txt`, `audit/read_log_release_api.txt` | API calls with their time (UTC) |
| `audit/ro_heads.txt`, `audit/supplement_git_reread.md` | git read of the read-only repositories |
| `audit/pr_lists.txt`, `audit/repo_table.txt`, `audit/changed_rows.txt` | pull request lists, repository table, changed capability rows |
| `screenshots/before_*`, `screenshots/after_*` | the six pages at 1440 x 900 (desktop) and 390 x 844 (mobile); before = 12aac3f |
| `logs/run_all.log` | full `run_all.sh` from urdf_expand to check_roadmap and the unit tests |
| `logs/check_roadmap.txt`, `logs/unittest.txt`, `logs/parity.txt` | the final check, unit test and parity outputs |
| `logs/run_steps/` | the partial runs while the generators were fixed (kept as the record of what failed and why) |
| `revert_run.txt` | the tests of this branch against `check_roadmap.py` of 12aac3f |

The private audits repository was read as evidence only. Nothing from it is quoted here or on the pages.
The stills, posters and videos are renders of the design model, not footage or measurements of a robot.

`logs/run_all.log` is the full run of 14 Dec 2026, 03:57 to 04:03 UTC, with `OAMR_PLATFORM_PIN=fbfa613` and
`OAMR_SENSOR_FRAMES_TREE` at platform-sw 4926f40. Compared with the committed files it changed only STEP header timestamps, the
harness input hash, the count of repointed BOM rows (30, kept) and the role label of the upper-body pin, because `OAMR_UPPERBODY_ROLE`
was not set for that run. The timestamps and the label were restored: the pin (adc6275, PR 174 head) is the same.
