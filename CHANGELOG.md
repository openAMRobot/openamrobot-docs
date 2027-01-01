# Changelog

All notable changes to the OpenAMRobot documentation site are recorded here. The format follows Keep a Changelog; the site has no version numbers, so entries are dated.

## 2027-01-01

### Changed

- Roadmap pages, follow-up: the sentences outside the generated blocks that named hardware rev 4.6 issue 7 as the current hardware (banner of hardware.html, page descriptions, model notes, compute, mass and charging rows) now name issue 8. `page_fixes.yaml` rows keep their earlier text under the new field `was`, which `rev46_pages.py` replaces.
- Roadmap pages: hardware rev 4.6 issue 8 of 30 December 2026, an interim release, PRELIMINARY, not for build. The hardware sections of the six pages and the 3D model follow the public extract of the package in openamr-platform-hw (draft pull request 57): six warnings for anyone who works with a robot, payload limits 8.2 kg (A1), 5.8 kg (B1) and 4.3 kg (B1 with the Thor option kit) with 120 kg per motor wheel pair as the maker confirmed in writing, the drive bridge ZB-01 and the lift plug on HOLD, the new USB hub EXSYS EX-1274HMV, lift box B for the DFR0060, the new parts LFS-04 and LFS-05, the hub plate HSP-01 removed. The six stills and the static picture of the exploded view still show issue 7, and their captions say so.
- `scripts/roadmap_model/rev46_pack.py`: a row of the revision table whose new revision is "removed" gives the state "removed" and needs no BOM line. `rev46_pages.py`: the captions of the stills name the issue that they show (`facts.yaml` `rev46.pictures_name`); the release status names the state "removed".
- Page "Electronics and wiring": a note that it stays the record of issue 7, with the known differences to issue 8. `hardware-architecture.md`, `reference/openamrobot-2/index.md` and `roadmap.md` name hardware rev 4.6 issue 8.

## 2026-12-29

### Added

- Page "Electronics and wiring, rev 4.6 issue 7 (PRELIMINARY)" (`reference/openamrobot-2/electronics-and-wiring.md`): the parts and cables that stay live (battery packs, charge inlet, breaker -Q17 and the listed cables), where every electronic part sits, in eight zones with one picture each, the CAN topology, solderless assembly in numbers, and the open points with the role that decides. Menu entry under "Build and operate" and one link on each of the two electronics pages of the build section. Working documents, not for building or wiring.
- `scripts/roadmap_model/page_fixes.yaml`: list of the page texts outside the generated blocks that the owner rulings of 27 December 2026 changed, with the reason for each; `rev46_pages.py` applies it.
- `scripts/check_roadmap.py`: `check_withdrawn_parts` fails when the superseded wireless charging receiver is drawn, listed or has an open issue row again. It replaces `check_known_contacts`, whose only entry was the gap between that superseded receiver and its floor transmitter. `check_out_of_date` fails on sentences of earlier snapshots that hardware rev 4.6 made false. Tests in `scripts/tests/test_check_roadmap.py`.
- `scripts/tests/test_roadmap_tour.py`: the captions of the guided tour and the stage texts of the exploded view name no superseded component and call no drawn part missing.

### Changed

- Roadmap pages: hardware rev 4.6 issue 7 of 28 December 2026, an interim release, PRELIMINARY, not for build. The hardware sections of the six pages, the 3D model and the static picture of the exploded view follow the public extract of the package in openamr-platform-hw. Hardware page: release status table (released, preliminary, hold), payload limits for both arms together (8.2 kg for A1, 6.2 kg for B1, 4.6 kg for B1 with the Thor option kit; computed with 120 kg for a pair of motor wheels, OP-217 is open), the Thor option kit as an option on HOLD with its four reasons, the owner rulings, the CAN board change, the BOM summary (the BOM tables of the package carry no prices), six pictures of the CAD model and links to the files. Architecture page: only what the hardware changed. Nothing was cut, printed, built, wired, powered or measured by the design team.
- Exploded view: the captions of the guided tour and the text of the stage Harness name the parts of hardware rev 4.6 issue 7 that the model draws; the note of the build stages leads to the assembly guide rev 4.6.
- Cable lists of the roadmap model: the last column gives the route length with service loops (`route_and_loops_mm_without_end_allowance`). It is not a cut length; no cable is released for cutting.
- `scripts/check_roadmap.py`: the required status sentence and the required note of the build stages have new words.
- Roadmap pages and reference pages: earlier hardware values are removed or labelled as superseded (host link by UART, earlier CAN transceiver boards, RS485 as a used bus, wireless charging and its receiver).
- Hardware roadmap page: the charger voltage is 27.6 V (input of the electrical lead of 24 December 2026, battery, BMS and charger specification of hardware rev 4.6). The value of BOM 7.17-F is superseded and stands in the list of conflicts; `scripts/check_roadmap.py` fails when a roadmap page names it as the value of now.
- Software row of the progress page, `reference/openamrobot-2/roadmap.md` and `hardware-architecture.md`: v2.0.0-rc.2, published on 28 December 2026. Milestones of the owner plan of 30 November 2026. All other software text is as of 14 December 2026.
- `scripts/roadmap_model/`: `rev46.py`, `rev46_pages.py` and `rev46_pack.py` replace `rev23.py` and `rev23_pages.py`; the data pack is `rev46/`, built from the public package files (`rev46/SOURCE.txt`).

## 2026-12-28

### Changed

- rc.2 is published (pre-release, 28 December 2026). The Home page and the Start here page offer the rc.2 installation first and keep the rc.1 quick start for the first demonstration. The rc.2 release information names the release page.

## 2026-12-27

### Added

- rc.2 installation page (`rc2/installation.md`): the bootstrap command for the rc.2 profile at manifest `52ac8f3`, the tested Gazebo builds and how the script gets them from the dated ROS snapshot, the six pinned repositories, the independent install and `scn01_drive` result, and what was not tested.

### Changed

- rc.2 installation page: the prerequisites say that ROS 2 Jazzy does not have to be installed first (the script installs it), as the reviewer noted.
- Menu: the rc.2 release information and installation pages are listed under "Try the Digital Twin" (the section was named "(rc.1)").

## 2026-12-08

### Changed

- Roadmap 3D model: the on/off switch of the robot (the lockable battery disconnect QS1, BOM 7.17-F PWR-004) is drawn at the horizontal centre of the rear panel in its opening (owner statement of 8 December 2026; the full-robot CAD of 6 December 2026 has the switch and its opening 26 mm to the left of the centre line, which `conflicts.yaml` lists), stills 02 to 08 and the static exploded picture are rendered again, and the tour videos predate the change.
- Roadmap audit of 8 December 2026 (audit cutoff 03:52 UTC; repositories read 03:56 to 04:25 UTC): the six roadmap pages carry the snapshot of 8 December 2026 and state every current status on two separate scales, Delivery (proposed, open pull request, integration branch, default branch, named release candidate) and Verification (documented, built, host-tested, simulation or SIL-tested, bench-tested, demonstrated on a named physical robot). Progress: a capability coverage view (91 rows in eight groups, each with its configuration, revision, evidence link and what blocks it), what changed since 7 December, the 13 rc.2 gates read against the repositories and the current conflicts; older blocks sit under "Dated history" with a table of the rows that changed since they were written; pull request counts are labelled as activity context. Overview: system map of 8 December and capability groups at a glance. Architecture: connections L1 to L20 with their status, contracts with producer and consumer, the controller configurations, and status tables under the dated figures; the host link of the base controller is corrected (serial bench link in the firmware under review; Ethernet with micro-ROS over UDP planned, not implemented). Hardware: three configurations (version 1 robot, Option B, Option A) with the evidence for each level and no bench result at the cutoff; the approval state of the procurement BOM of 7 December 2026 (submitted, not approved); BOM 7.17-G (an engineering candidate with the same rows as BOM 7.17-F); the wheel geometry decided from the full-robot CAD (track 401.2 mm, tyre diameter 199.8 mm; the 3D model still draws 0.400 m); what the Option B firmware image can and cannot do; the dates of the firmware and bench track from the project plan of 7 December 2026 (document only, not yet in the decisions register); "the CAD is being changed" replaced by "no updated CAD was published at the audit cutoff"; conflicts between sources 101 rows (`scripts/roadmap_model/conflicts.yaml`, `hardware_sections.py` rerun). Robot and exploded pages: visible text, and seven label texts inside the viewers (`model/model.js`, `model/exploded.json`, the frame labels of `robot.html`); no geometry, still, poster or video changed; sync audit rerun (126 parts, 0 mismatches). Reference pages that quote the snapshot brought in line. `scripts/check_roadmap.py`: three new checks (capability view, status of every architecture connection, conflicts table against `conflicts.yaml`) with tests. Record: `evidence/2026-12-08-roadmap-audit/` and the section "Roadmap audit of 8 December 2026" of `STATE.md`.
- Hardware roadmap page: the procurement BOM of 7 December 2026 is brought in as the newest BOM document. It is a purchasing list of the electrical owner for Option A (44 rows) and Option B (60 rows), without row ids or drawings. New on the page: a table of what it changes against BOM 7.17-F, and the two procurement lists, kept apart. BOM 7.17-F of 3 December 2026 stays the row and drawing record, so the diagrams, the block tables and the row ids are unchanged. Page texts and `scripts/roadmap_model/conflicts.yaml` (94 rows) state where the list agrees with the owner decisions of 7 December 2026 (lift supply) and where it still differs (no brake converter row; a lift stop-sensor set listed again; stop scope not shown). The overview, progress, architecture, robot and exploded-view pages and the reference pages name both BOM documents; sync audit rerun (126 parts, 0 mismatches).
- `scripts/roadmap_model/hardware_sections.py` rerun: the conflicts section follows `conflicts.yaml`, and the harness note of the hardware page gives 22 routed cables of 47, as the cable list does.
- Roadmap pages, tour videos: `media/openamrobot-2-tour-1080p.mp4`, `media/openamrobot-2-tour-1080x1350.mp4` and their two posters rendered again on 7 and 8 December 2026 from the current model and tour (Option A, chassis and upper body from the full-robot CAD of 6 December 2026, 60 x 60 mm arm post, cables entering from the rear): 2,626 frames at 30 fps each, H.264, no audio, encoded at a reduced bitrate (2.9 MB and 3.1 MB) to keep the page light. Simulation visualization, not footage of a robot. `exploded.html`, `progress.html` and `reference/openamrobot-2/roadmap.md` no longer describe the tour videos as the 9 November 2026 renders; sync audit rerun. Record of the render: `evidence/2026-12-07-roadmap-refresh/video/`. Still the earlier state: the dark-store video, the store pictures and stills 09 and 10 (one frame of the store scene takes 47 to 72 s in the build environment, so they were not rendered), the layout STEP, the design-intent files, the mass export, and `harness.py` and `build.py`, which still generate the cancelled side route.
- Roadmap pages and model, owner decisions of 8 December 2026. Lift length: the retracted lift is 520 mm and the 10 mm plate on its top carries the arm post (confirmed; the supplier order code that reads 530 mm is recorded, with no action). Lift stops: no fixed stop points; the position comes from the Hall sensors, and limit switches sit at the top and bottom end positions; the arm axis moves between 990 and 1340 mm above the floor. `robot.html` names its three lift positions as the two end positions and a mid-stroke illustration; the stop names of the software datums are not hardware stops. Junction box: lengthened by 60 mm to the 60 x 60 mm arm post in `model/upper_cad.json` (the full-robot CAD of 6 December 2026 shows the shorter box); its front end meets the post as in the CAD and the cable duct stands on its lid again. Stills 01 to 03, 07 and 08, `model/exploded-static.png` and the upper-body evidence pictures rendered again; the tour videos were rendered before this change and show the shorter junction box, which the page says. `scripts/roadmap_model/conflicts.yaml` has 96 rows (new: Lift stop points, Junction box length); sync audit rerun (126 parts, 0 mismatches).

### Added

- `scripts/roadmap_model/bom_procurement_2026_12_07.py` with `scripts/tests/test_bom_procurement_2026_12_07.py`: importer of the procurement BOM of 7 December 2026 for the hardware page (strict header check, index and option flag checks, public text cleaning; the commercial evidence column is never read).

## 2026-12-07

### Changed

- OpenAMRobot 2.0 roadmap pages (`docs/assets/roadmap/`): snapshot of 7 December 2026. Progress and index: status built from the repositories as read on 7 December 2026, each item with its evidence level; rc.1 published on 29 November 2026; rc.2 target and the milestone dates of the owner plan of 5 December 2026, with the conflict against the decisions register stated. Hardware: parts list from BOM 7.17-F of 3 December 2026 (a design issue, not final), Option A and Option B shown separately, power and stop diagrams per its drawings with the open points stated. Architecture: packages and interfaces from the default branches and the rc.1 pins.
- Roadmap model: chassis taken from the full-robot CAD of 6 December 2026; the safety relay unit, the contactors, the 24 V converters and the lift stop sensors with the flag rod removed from the model, its lists, stages and tour; stills 01 to 08 and the static exploded picture re-rendered. Still the 9 November 2026 state and labelled so on the pages: the dark-store media, the layout STEP, the design-intent files and the mass export (the tour videos and posters were in this list until they were rendered again, see 2026-12-08).
- Roadmap model, upper body (owner decisions of 7 December 2026): own designed parts as meshes from the full-robot CAD of 6 December 2026 (`model/upper_cad.json`), arm post 60 x 60 mm, lift 520 mm retracted with 350 mm stroke, arm axis at x 270 mm and 990, 1165 and 1340 mm above the floor, arm bases 30 mm either side of the centre plane as in the upstream OpenArm description (`openarm.js` had 31 mm). `robot.html` and `exploded.html` name the lift positions Retracted, Mid stroke and Extended and describe what is drawn; `check_roadmap.py` checks the chest layout of the CAD; sync audit rerun; stills 01 to 08 and the static exploded picture rendered again. Not rerun: `build.py` (its generated lists keep the earlier state). Still the earlier model: cable chain, upper harness, lift controller envelope.
- Roadmap model, owner corrections of 7 December 2026: the cable duct, the screen pockets and the tablet stand on the rear face of the 60 x 60 mm arm post, 60 mm ahead of their place in the full-robot CAD of 6 December 2026. The cable channels beside the lift are cancelled and all cables enter from the rear: the sleeve on the lift column, the cable tubes of the lift and upper body, the two lift cable openings with DP-LIFT-L and DP-LIFT-R and the earlier chain brackets are removed from the model, its registry, stages, labels and tour, and the ten lift and upper-body cables are listed as not routed. The cable chain is a simplified envelope at its CAD position behind the lift. `conflicts.yaml`: two new rows. Sync audit rerun; stills 01, 02, 03, 07 and 08, the static exploded picture and the upper-body evidence pictures rendered again. Not changed: `harness.py` and `build.py` (they still generate the side route).
- Owner decisions of 7 December 2026 entered on the hardware, progress, overview and architecture pages, the reference pages and `conflicts.yaml`: 24 V converter for the hub-motor brakes; a stop removes power from traction, both arms and the lift; lift supplied directly from the battery bus; lift referencing by the Hall sensors and limit switches inside the column; upper body follows the full-robot CAD of 6 December 2026 with a 60 x 60 mm arm post. The diagrams stay as drawn on the BOM 7.17-F sheets and mark what the decisions supersede. The 3D model, the viewer page texts and the renders follow in a later change.
- Reference pages that quoted the earlier snapshot (`reference/openamrobot-2/roadmap.md`, `index.md`, `hardware-architecture.md`, `reference/openamrobot-release/concepts.md`, `reference/use-cases.md`): BOM issue, release state and dates brought in line with the roadmap pages.

### Added

- `scripts/roadmap_model/bom717f.py` with `scripts/tests/test_bom717f.py`: importer of BOM 7.17-F for the hardware page.
- `evidence/2026-12-07-roadmap-refresh/`: CAD import record, render job and log, contact sheets, before and after page pictures.

### Fixed

- `README.md`: the list of what the hub covers is one sentence, so the first fenced block starts at line 19 again (the limit of `scripts/check_docs.sh` is line 25; the contributor box of 7 December had pushed it to line 30 and the Documentation workflow failed on `main`). No content removed.

## 2026-11-26

### Added

- OpenAMRobot 2.0 rc.1 Digital Twin section (`reference/openamrobot-2/digital-twin/rc1/`, eleven pages): start here, system requirements (tested and not tested), installation with the manifest bootstrap script and its manual equivalent, quick start, launch profiles and arguments, RViz guide, demonstrations up to the Baseline 1 mission, architecture diagrams of the implemented system (Mermaid), capability and maturity matrix, troubleshooting and release information. Content is taken from openamr-upperbody-sw 1ab45a6, openamr-platform-sw ddd20ab and the openamrobot-manifest branch release/v2.0.0-rc.1-pins at d713ffb. The release is shown as not tagged and not published; results are labelled as simulation evidence.
- Mermaid diagrams enabled through the `pymdownx.superfences` custom fence in `mkdocs.yml` (no new dependency).

### Changed

- Digital twin overview, status and "Get the model" pages point to the rc.1 section; the Build 1 scene commands that were copied from the closed openamr-upperbody-sw pull request 70 are replaced by links to the rc.1 pages; the status table of 16 to 17 November is marked as a dated snapshot.
- Start here: one card for running OpenAMRobot 2.0 in simulation.

## 2026-11-17

### Added

- Digital twin section under OpenAMRobot 2.0 design (`reference/openamrobot-2/digital-twin/`): what the twin is and what each part can and cannot show, evidence levels L1 to L6 and fidelity classes F0 to F3 (plan of record, decision D5), the three parity levels, the target architecture diagram (`assets/digital-twin/architecture.svg`), the current status with evidence levels (16 to 17 Nov 2026; nothing bench- or robot-validated), how to get the model bundle (when published) and run the Build 1 scene, and a media placeholder with no media.
## 2026-11-22

### Changed

- `reference/openamrobot-comm/overview.md`: replaced the empty template with an honest status page. The repository is Planned with no code and only empty scaffolding, checked against openamrobot-comm `main` at 73fa694. The page says what it is for, what it holds today and where to look instead, and invents no protocol, schema or version.
- `reference/openamrobot-manifest/` concepts, setup and reference pages: replaced three empty templates with the development manifest versus the pinned rc.1 snapshot, how to import and validate a workspace, and the files, check stages and source drivers, checked against openamrobot-manifest `main` at 5b782ac. Pinned commits are linked, not copied.
- `reference/openamrobot-release/` concepts, setup and reference pages: replaced three empty templates with how product releases are built, how to verify and rebuild an archive, and the repository's files, outputs and limits, checked against openamrobot-release `main` at a8f60f6. v2.0.0-rc.1 and v2.0.0 are shown as not published, and only v0.0.1 is released.
- `reference/openamrobot-interfaces/reference.md`: replaced the empty template with an index of the shared interface packages and navigation messages, checked against openamrobot-interfaces `main` at 50ed777. It links to the canonical definitions and copies no fields, constants or reason codes.

## 2026-11-10

### Changed

- Roadmap copy fixes after the audit of 10 Nov 2026: merged register (.github #90, 87c8486) and docs #83 and #84 recorded; 16 Nov written as a planned software session on the v0.0.1 Teensy rig; base controller decided per line; IMU row per D-10; motion figure labelled as the rc.1 pin of 19 Oct; a capability panel (main, rc.1 pin, last run) opens the progress page and the per-area tables are marked as the historical audit of 19 Oct; purchasing status removed from the narrative and blocked by `check_roadmap.py`; exploded drawer label without a BOM issue; reference roadmap front matter at the 9 Nov snapshot.
- Public BOM extract: dated stock and quote notes removed from the status fields and the purchase view of the hardware page at the import layer (`bom715.py` `public_status()`), with tests; the BOM Issue 7.14 reference page names no stock risk.

## 2026-11-09

### Changed

- Roadmap refresh of 9 Nov 2026 (window 6 to 9 Nov 2026): all six roadmap pages carry the 9 Nov snapshot. Home: two delivery lines (release-001 rig with Gate A on 13 Nov and H-day on 16 Nov; Build 1 with bench week 23 to 27 Nov and power-on 30 Nov to 4 Dec), rc.1 on 20 Nov, the critical path and a "This week" section. Progress: new attention boxes, 35 known drift items, a 9 Nov refresh section with repository heads, UC1-02 at 0.5 m/s (D-07). Robot, architecture and hardware pages: plan set P-03 rev20.6, E-01 rev1.8, M-01 rev19.10, BOM Issue 7.15.
- Hardware page PARTS re-imported from BOM Issue 7.15 (148 records; LFT-008 lift foot screws and MEC-022 arch backing plate added, 21 rows changed) by `scripts/roadmap_model/bom715.py`; `bom_map.yaml` and `mass_ledger.yaml` gain both lines. Mass ledger 87.1 kg (was 86.3 kg), design values, not weighed.
- Exploded view: tour captions and labels at stops 43.5, 54, 71.5 and 79.5 follow the 8 Nov decisions (lift foot tabs, receiver plastic frame, two 50 x 25 mm cable openings, flag rod guide and second E-stop on the adapter plate). Stills, posters and both tour videos re-rendered; the dark-store video is unchanged.
- `conflicts.yaml`: 49 conflicts between sources, including the BOM sheet header, the speed ceiling in older documents and the mass figures.
- Review of #84: the BOM import validates the sheet (header, IDs, numeric Qty, records removed from the workbook) and escapes the embedded JSON; MEC-019 shows quantity 1 and its two joints (column to MEC-019 on the bench, then the pair onto the arch into MEC-022); the mass export places LFT-008 and MEC-022 at their own provisional positions and names BOM Issue 7.15. H-day 16 Nov confirmed on the v0.0.1 Teensy rig with the current 2.0 base software; the 6 Nov go/no-go dates are labelled historical. The hardware-architecture reference page is labelled a BOM Issue 7.14 reference snapshot.

## 2026-11-08

### Changed

- Decision baseline of 8 Nov 2026 (P-03 rev20.6 item 30, decisions D-01 to D-34; register patch for openAMRobot/.github#90): compute Jetson Orin NX 8 GB on the reComputer Robotics 104 (D-01); lift foot fixed from above through the 260 x 30 mm tabs with 4 x DIN 7984 M8 x 14 8.8 into M8 tapped through MEC-019, now 350 x 140 mm, 224 x 40 mm DOLD-internal (D-20); backing plate tapped steel or 5 mm S235 with press-in nuts, the mechanical owner confirms (D-21); Build 1 base speed ceiling 0.5 m/s, designed limit, not measured (D-07); CTL-017 upper-body controller on CAN3 node 0x10 with NPN NO stop sensors (D-11); two battery trays (D-27); receiver frame owner and metal-free values unchanged (D-02, D-03). `check_roadmap.py` checks every cable, busbar and tie of `harness_routes.json` against the `cover_slot_*` keep-outs (D-06) and rejects the superseded compute, receiver and inward-band wording. Mass values unchanged and labelled "estimate, under ledger review (D-26)".
- Owner decisions of 8 Nov 2026 (P-03 rev20.4 item 28 and rev20.5 item 29; register update in openAMRobot/.github#90, change request openAMRobot/.github#89): the roadmap model is the reference for components, mass and placement. Getac ZX80 portrait on the fixed mount 55 mm lower than the item 26 placeholder, head light 10 mm below it; ZED Mini lens 60 mm ahead of J1_A (was 57 mm).
- TZBOT receiver: air gap 20 +-10 mm (no effect on the enclosure); no metal within 20 mm of the receiver sides, held by a 3D-printed plastic frame screwed to the steel base sheet (new part `tz_receiver_frame`, design by the mechanical owner, with a cable notch for the rear TF-Luna lead); parts above it 15 mm above its top. The receiver sits 20 mm in front of the rear panel; the trays stay 20 mm beside it; the G10 plate keeps its width. GI-121 to GI-123 keep their IDs with the new wording, GI-105 to GI-110 and GI-166 are closed.
- DOLD lift drawn from the supplier STEP (`facts.yaml` `column`): foot with mounting tabs 280 x 60.4 x 10 mm on a 224 x 40 mm screw pattern, static profile 240 x 60 mm to 503 mm plus a 2 mm cover, inner stage 209.5 x 53.3 x 470 mm from 60 mm retracted; head plate and lugs removed.
- Arch reinforcement GI-082: 4 x M8 8.8 ISO 4762 through-bolts into captive nuts in a 5 mm S235JR backing plate (`facts.yaml` `arch_fix`, decided fix, CAD pending).
- K1/K2 are Gigavac GX11CAC only (electrical owner, docs #68; P-03 rev20.4): option B is no longer reported, GI-008 and GI-009 closed.
- Harness: the slot is the gap between the cover lower edge and the panel upper edges (z 214 to 232 mm); `harness.py` keeps every cable, busbar and tie out of it and off the panel upper edges, the side-panel top flanges included, all around the robot, with no inward band; at the rear, parts may rise above it and their leads run down inside. The BMS busbar BB-06 (CBL-P62) rises inboard of the flange. Upper-body cables enter the base through two 50 x 25 mm openings left and right of the lift on the channel centre lines (power left, signal right) with disconnect points DP-LIFT-L and DP-LIFT-R; the centre bracket gets channel entry slots in its front and rear walls and the C-RM channel runs over the rear power module. Lift-cable support follows the checker: only W01 cables are exempt inside the battery and power module.
- Mass export (`mass_export.py`): each BOM line on one URDF link (adapter plate, arm profile, tablet mount, second E-stop, flag rod and flag on lift_carriage_link; stop sensors on lift_column_base_link; head camera on head_camera_link), real boxes for the DOLD column, the chassis envelope and the two hub motors, multi-part lines split over their parts; `analyse.py` places each mass at its part's box centre (the vertex mean put the cells 66 mm high) and counts the Getac pocket once, on the purchased line UI-002 (MEC-012 is allocation only, included in UI-002).
- Mass ledger (`scripts/roadmap_model/mass_ledger.yaml`, owner instruction 8 Nov 2026): every part counted once, quantity x its datasheet mass (EVE LF105 cells 8 x 1.98 kg, ZLLG80 hub motors 2 x 3.45 kg, Blickle LPA-VSTH 35K castors 4 x 0.3 kg, RPLIDAR S3 115 g, Gemini 336L 135 g, DDR-240B-24 0.8 kg, RSD-100B-24 0.6 kg, BS-6004 0.29 kg); custom parts from their design-intent solids (pocket trays with straps 1.479 kg, adapter plate set 1.546 kg, lift base plate 1.293 kg) or estimated from dimensions and material. The battery pack is no longer a 21.5 kg line: cells, busbars, sense harness, probes and insulation are their own lines, the trays, BMS, F0 and disconnect stay separate. The DOLD column is split into its static (8.89 kg) and moving (2.81 kg) share (`facts.yaml` `column.mass_split`). The export now holds every URDF link with mass: base_link, the wheel links (hub motors), the castor and castor-wheel links, lidar_link, the column, the carriage, the Getac, the head light, the head camera with its bracket and the wrist cameras; `mass_export.py` stops on a part counted twice or a line marked "included" that carries mass.
- Router: declared and cached base routes are checked against the cover-slot keep-outs like searched ones; a declared route in the slot is reported blocked and a cached one is routed again (`slot_rule.py`, shared by `harness.py` and `scripts/tests/test_harness_slot.py`, with the old P62 route as the failing case).
- P-03 rev20.6 item 30: lift fixing through the DOLD foot tabs on 260 x 30 mm with 4 x DIN 7984 M8 x 14 into the tapped MEC-019, now 350 x 140 x 10 mm (D-20; 224 x 40 mm is DOLD-internal); arch backing plate tapped steel or 5 mm S235 with press-in nuts (D-21); receiver fasteners outside the 20 mm frame zone (D-02); compute Jetson Orin NX 8 GB on the reComputer Robotics 104 (D-01); documents P-03 rev20.6, E-01 rev1.7, M-01 rev19.9.
- Reference pages: hardware architecture, OpenAMRobot 2.0 overview, general arrangement (lift energy chain instead of the mast-era rear slot zone), mass and stability, dark-store simulation and the platform-hw concepts and configuration pages carry the 8 Nov values; the configuration page drops the shop links and prices for the E-stop.

## 2026-11-03

### Changed

- Roadmap model harness: every cable of `cable_list.csv` belongs to a named harness (W01 rear power, W02 drive section, W03 and W04 left and right side trunks, W05 front sensors, W07 front tier, W08 lift column, W09 upper body) on a defined, supported route found by `scripts/roadmap_model/harness.py` on a voxel model of the base: along the floor, the side panels and the uprights, branching inward at each consumer, never over a component, never across the withdrawal path of a battery tray, the front tiers or the cover, crossing the drive section on two new over-wheel guards; tie points at 150 mm or less and within 50 mm of every connector and branch, grommets at the penetrations, labels at both ends of every cable, disconnect points DP-TRAY-L/R, DP-FT and DP-LIFT. Short lug-to-lug links are smooth curves at their class bend radius (25 mm² at least 60 mm).
- Lift and upper-body harness: deck exit and DP-LIFT behind the lift base plate, a fixed sleeve on the -y face of the static column and a vertical energy chain behind the column (inner 38 x 25 mm, bend radius 75 mm, 24 links, 0.792 m) checked at every 25 mm of the 350 mm stroke; the chain is drawn for the current lift height on the robot and exploded pages (the free lift cable of the robot page is removed).
- New files: `model/harness_routes.json` (routes, tie points, chain states; checked), `model/harness_cad_changes.csv` (mounting points and parts for CAD); `cable_list.csv` gains harness, labels, disconnect, route radius and tie-point columns; harness fasteners in `fastener_schedule.csv`; harness steps 9 to 11 and 18 in `assembly_sequence.csv`.
- `scripts/check_roadmap.py`: fails on an unsupported span over 150 mm or no tie point within 50 mm of a connector or branch, a cable over the top of or through a component, a cable across a withdrawal path, a bend radius below its class minimum, a lift cable outside the energy chain or a chain that does not hold over the stroke, and a cable without a harness or labels; with a failing and a passing test per rule.

## 2026-11-02

### Changed

- Register alignment after the owner decisions of 2 Nov 2026 were recorded in openAMRobot/.github#84 (decisions.yaml 5ed600e): TZBOT WCM-500-24 wireless charging is prepared in 2.0, the receiver unit is installed later (class "prepared, installed later"; base-sheet cut-out, F-CHG, KCHG and the start and fault lines prepared; manual charging through SB50 with the Daly 28.4 V / 20 A charger at any time); the charging-gap issues GI-036 and GI-121 to GI-123 are of kind "to solve before receiver installation" (minor); the Getac ZX80 is portrait only on a fixed portrait mount (BOM UI-002, design-intent pocket without pivot or detents; the checker still fails a landscape Getac); GI-080 is a major of kind "manual layout pending" (evans-kwashie), a manual two-level layout with datasheet outlines follows in the next PR; the charging register conflict is removed from the conflicts list (14 source conflicts). Issues: 0 blockers, 4 majors, 47 minors.
- TZBOT wireless charging values from the TZBOT WCM-500-24 Wireless Charger Instruction Manual V2.5 (2021-09-23): receiver 170 x 150 x 52 mm, about 1.5 kg, air gap 20 +-10 mm, misalignment X and Y +-20 mm, no metal within 20 mm (replacing 240 x 210 x 65 mm, about 5 kg, 0 to 50 mm, +-30 mm).
- Owner corrections of 2 Nov 2026 (to be entered in P-03 and M-01): wireless charging is prepared in 2.0; the TZBOT receiver position is at the rear panel on the centre line (170 mm along x, bottom 50 mm, class "prepared, installed later") with 4 + 4 LF105 cells in the side pockets and the power electronics on a plate above it (`scripts/roadmap_model/rear_layout.py`); one front bay layout (two tiers, no options); Getac ZX80 portrait only on a fixed mount, 40 mm lower, light bar 10 mm below; ZED Mini lens 57 mm ahead of J1_A; second E-stop on the adapter plate, button up (P1 to P4, their ghosts and the arm checks limited to valid poses). The -2 mm charging gap is a minor issue (to solve before receiver installation) and a known contact in `scripts/check_roadmap.py`.
- Independent review of 2 Nov 2026: GI-080 options 4 (four compact MIDI fuse holders instead of FB-B) and 5 (BMS upright against a tray wall) tried, neither fits; the arm valid-pose check counts the gripper fingers as adjacent to link7 (no false self-collision stops); the Documentation workflow installs the parity dependencies and the parity step no longer hides execution errors (out-of-tolerance items stay warnings).
- Owner corrections A5 to A9 of 2 Nov 2026 (to be entered in P-03 and M-01): arm checks use only valid poses (joint limits, no self-collision, no collision with the robot body; GI-081 closed); lift stop sensors on the rear face of the static DOLD column at z 120 / 295 / 470 mm with the cables down the static column, and a one-piece 6082-T6 adapter plate, 425 x 100 x 10 mm, with a 65 mm rear extension carrying the 20 x 20 flag rod (no separate rod bracket; GI-010 closed; design-intent STEP/STL updated); GI-082 and GI-025 are minor decided fixes, CAD pending; the CAD rear dimensions (552 / 337.6 / 235 mm) are the reference; the automatic packer placed neither FB-B nor the BMS after five attempts (the three A9 options, then four MIDI holders for FB-B and the BMS on a tray wall from the independent review; GI-080); new GI-126 for the F0 distance and the 25 mm² bend radius; two removable battery trays joined by the keyed connector PWR-018 (conflict with B-02 rev18.10 listed).
- OpenAMRobot 2.0 roadmap snapshot moved to 2 November 2026 (window 24 October to 1 November): the combined robot model merged (openamr-upperbody-sw #14, 41ff4ea) first in a new "This week" block, the P-03 rev19.8 to rev20.2 and battery decisions, the Gate A partial result of 30 October, real PR states and repository heads at 1 November 23:59 CET, decisions.yaml 5ed600e.
- Hardware page PARTS re-imported from BOM Issue 7.14 (146 records) by `scripts/roadmap_model/bom714.py`; new sections: 3D model coverage, mechanical parts, geometry and hardware issues, conflicts between sources.
- Shared roadmap model: placement data generated from datums.yaml, sensor_frames.yaml and the facts of record by `scripts/roadmap_model/build.py` (`model/placement.json`): front electronics bay, rear power zone, harness by domain, fittings, fasteners, design-intent parts; stage 9 Harness; lift base plate drawn 360 x 230 x 10 mm; small parts only with High quality. New model files: `bom_coverage.csv`, `fastener_schedule.csv`, `cable_list.csv`, `assembly_sequence.csv`, `geometry_issues.csv`, `source_snapshot.json`, `design_intent/`, `export/openamrobot2_layout.step`.
- `scripts/check_roadmap.py`: BOM coverage and model quantities, one model source for the robot and exploded pages, sensors and upper-body items within 1 mm of their sources, design heights, cable endpoints, partner terms; payload budget 15 MB for the default view.

## 2026-11-01

### Changed

- OpenAMRobot 2.0 roadmap pages, reference pages and the shared roadmap model aligned with the plan set of 1 November 2026 (P-03 rev20.2, E-01 rev1.6, M-01 rev19.7, BOM Issue 7.14): K1/K2 Gigavac GX11CAC recorded with the decision under the availability rule due 2 November 2026 (LEV100H withdrawn); no click shield (CTL-002 removed), IMU board TDK EV_ICM-42688-P on SPI4; second E-stop on the rear face of the static lift column, the OpenArm kit button ESTOP-KIT withdrawn; Gate A full run 6 November (30 October was Gate A partial, A1 control only); head camera baseline `hp30` recorded in the register; Getac ZX80 on a rotatable mount, landscape default and portrait second position (item 26); precharge fitted; SAFE 24 V converter MEAN WELL DDR-240B-24; DOLD written holding confirmation received, holding test still open; components follow the availability rule. Delivery status, evidence and repository heads stay at the 24 October snapshot. The BOM Issue 7 diagram carries a further superseded note. No part of the model moved; `scripts/sync_audit.json` regenerated.
- `scripts/check_roadmap.py`: the retired-chest-layout rule allows the phrase "portrait second position" and rejects "chest E-stop" in the model and the 3D pages.

## 2026-10-28

### Changed

- OpenAMRobot 2.0 upper-body decisions of 28 October 2026 (P-03 rev20.0 corrections line and items 15, 17, 18 and 24; E-01 rev1.5) in the reference pages, the roadmap hardware and progress pages and the dark-store pick simulation: chest tablet Getac ZX80 (replaces the ZX10), Falcon FLDL-i150x15-W head light (the Banner WLS28 is dropped), chest layout from the bottom up (head light, 30 mm gap, Getac; placeholders until M-09), the second E-stop, a Schneider XB4BS8445 with ZBE-102, on the rear face of the static lift column (the OpenArm kit button is superseded), fuse F-PD renamed F-PANEL, and the ZED Mini lens 42 mm ahead of the arm mount point with baseline pitch `hp30`. The simulation draws the second E-stop on the static column and starts at 30 degrees head pitch; the BOM Issue 7 diagram carries a superseded note.

## 2026-10-24

### Changed

- OpenAMRobot 2.0 roadmap snapshot of 24 October 2026, checked against P-03 rev19.7 (in force), E-01 rev1.4, BOM Issue 7.10 (corrected 24 October), P-02 rev19.2, the decisions register at 1c3f516 and main of every repository: system map, timeline with confirmed and proposed dates by source, the 35-step action plan, procurement state per BOM package, sensor frames with drift markers, the motion chain as designed and on main, and new Governance and organisation and Known drift sections.

### Added

- `scripts/check_roadmap.py`, run in CI: parses the embedded roadmap data, checks status counts, anchors, snapshot dates and forbidden terms.

## 2026-10-20

### Added

- OpenAMRobot 2.0 roadmap and status (snapshot 19 October 2026): a reference page with five linked interactive pages (Overview, Robot, Hardware, Architecture, Progress), including a step-by-step action plan to v2.0.0 under `docs/assets/roadmap/`. Each part shows delivery status, runtime evidence and physical acceptance separately, with links to its evidence. Linked from the project status page.

## 2026-10-12

### Changed

- OpenAMRobot 2.0 design pages follow P-03 revision 19.0 and BOM Issue 7.7:
  - Column position: the column axis is 330 mm behind the chassis front edge, x +0.060 m from `base_link` at `bp000` and +0.110 m at `bp050`.
  - Base camera: the Gemini 336L housing centre is 142.5 mm above the floor, `base_camera_link` (0.376, 0, 0.0445).
  - Near-field sensors: four MB7060 ultrasonic sensors and two TF-Luna cliff sensors.
  - IMU: the ICM-42688-P is on the centreline at x 0.195 m; the MPU6500 is the Gate A unit only.
  - LiDAR: the RPLIDAR S3 beam is 222.0 mm above the floor.
- The hardware architecture page no longer embeds the BOM Issue 7 diagram; the asset carries a superseded banner.
- The dark-store simulation uses the same column, camera, LiDAR and near-field positions and is labelled visualization only; grocery requirements belong to OpenAMRobot 3.0.

## 2026-10-11

### Changed

- Dark-store pick simulation follows option B: two base-plate positions (`bp000` default, `bp050`) instead of five, the OpenArm arm mount point 180 mm ahead of the column axis on the HFS6-60120 arm profile, the ZED Mini lens 22 mm ahead of and 223 mm above the arm mount point, and packing-table spots measured from the shoulder. Source in `tools/dark-store-sim/`, rebuilt into `docs/assets/simulation/`.

## 2026-10-09

### Changed

- OpenAMRobot 2.0 design pages follow the upper-body mounting option B (P-03 revision 18.9 item 18): DOLD Hexalift V4 lift column on a two-position base plate (`bp000`, `bp050`), OpenArm arm mount point 180 mm ahead of the column axis, shoulder 1000 to 1350 mm, ZED Mini head camera on the lift carriage and the configuration IDs. The general arrangement drawings of 28 September 2026 are withdrawn until they are regenerated from the option B CAD, and the F2S results of 28 September 2026 are withdrawn pending the option B rerun.

## 2026-09-28

### Added

- Collapsible table of contents on desktop: an arrow in the right sidebar hides it and widens the page; a tab on the right edge brings it back. The choice is remembered in the browser.

- Reference section "OpenAMRobot 2.0 design": section index, interactive hardware architecture diagram (BOM Issue 7), general arrangement drawings with parts list and mast detail, and the F2S mass and stability summary.
- Embedded-drawing styles (`oamr-frame`, `oamr-figure`) in `stylesheets/brand.css`.
- Cross-links from the mobile platform, upper body and reference index pages.
