#!/usr/bin/env python3
"""Hardware rev 4.6 (interim issue, model rev24) into the roadmap model.

Reads the data pack in scripts/roadmap_model/rev46/ (boxes and frames of the bodies of the full assembly STEP of
configurations A1 and B1, no meshes; README.md there, built by rev46_pack.py) and rewrites,
after build.py:
  docs/assets/roadmap/model/placement.json  the base interior (front electronics on bridge ELB-01 with the breaker
                                            block, drive bridge, rear tower with the contactors K1 and K2, the safety
                                            relay and the distribution rail, battery trays, wheel brackets, panel
                                            parts and inserts), the Thor compute as configuration B1, the lift
                                            foot cover, the lift boxes with the lift controller, the chest cover
                                            UPR-F01 with the Product Owner logo, the PRELIMINARY harness segments of
                                            both configurations; the earlier parts it replaces are kept under
                                            rev23.superseded so a rerun is idempotent
  docs/assets/roadmap/model/exploded.json   stages and offsets of the imported components (merged, generated ids)
  docs/assets/roadmap/model/logo/           the logo files of the Product Owner (copied, not redrawn)
  docs/assets/roadmap/model/rev46_summary.json  counts, the configuration split and the checks of this step
Run by run_all.sh after build.py. Usage: python3 scripts/roadmap_model/rev46.py   (rev46.py --mass for the mass file)

The layer keeps the internal key "rev23" in placement.json (flag of a component, the superseded block) and the page
markers REV23: model.js, check_roadmap.py and the tests read them. Only the importer and the pack follow the revision.
For a new package: rebuild the pack with rev46_pack.py, update the block rev46 of facts.yaml, run run_all.sh.

Rules (decisions of the import, listed in the docs pull request):
- Every imported body is drawn as its box from bodies_A1.csv and bodies_B1.csv; purchased sub-assemblies that the
  STEP details to the solder joint (the two NUCLEO boards, the CAN board at the lift end) as one box.
- Bridge ELB-01 is built from its box (deck, side legs, two front legs, flat tongue), not from a mesh.
- A body is in A1, in B1 or in both by its name and box in the two files; configuration A1 is the default view.
  The model keeps the variant keys A and B for them.
- GLB nodes that the import replaces are hidden (hide_glb); the LiDAR GLB keeps its mesh and moves to its box.
- Own parts take the rule colour of model/finish.json by part number, else the colour of the body in the STEP;
  purchased parts keep a neutral colour.
"""
import csv
import hashlib
import json
import math
import os
import re
import shutil
import sys

from frames import MODEL, HERE

PACK = os.path.join(HERE, "rev46")
LOGO_SRC = os.path.join(PACK, "logo")
CFG = {"A": "A1", "B": "B1"}   # variant key of the model: configuration of the package
PID = "r46_"                   # prefix of the generated part ids
COL_X = 0.06          # column axis x of bp000 (model.js DIMS.BP.bp000): col and mov groups are in x from it
R = lambda v, n=4: round(float(v), n)

PURCHASED = "#4a4f55"
BOARD = "#2f6b3a"
HARNESS = {"P": "#c0392b", "S": "#2980b9"}

# component id, name, stage, group, body name regex (on the stripped name), merge (bridge: built shape), bom (BOM row
# or part number), purpose; matched in this order; a body takes the first match
COMPONENTS = [
    ("electronics_bridge", "Electronics bridge ELB-01", 4, "base", r"^ELB-01 ", "bridge", "ELB-01",
     "Steel bridge over the front bay with two side legs and two front legs; the LiDAR sits on its flat tongue."),
    ("cartridges", "Control cartridge ELP-R and compute carrier CAR-01", 4, "base", r"^(ELP-[LR] |Carrier CAR-01 )", None, "ELP-R, CAR-01",
     "Printed cartridge ELP-R with the control boards on the bridge deck and the printed carrier CAR-01 of the compute unit under it."),
    ("compute", "Compute (A1: Seeed reComputer Robotics J4011; B1: Jetson AGX Thor Developer Kit)", 4, "base",
     r"^(Seeed reComputer|NVIDIA Jetson AGX Thor)", None, "CMP-001, CMP-002",
     "Runs the ROS 2 software. Configuration A1 (default): reComputer Robotics J4011 on the carrier CAR-01. Configuration B1: Jetson AGX Thor Developer Kit on the same carrier."),
    ("compute_converter", "DC-DC converter Mean Well RSD-300B-24 (configuration B1)", 4, "base", r"^Mean Well RSD-300B-24", None, "PWR-030",
     "24 V supply of the Thor in configuration B1 (envelope)."),
    ("thor_clamp", "Thor clamp bars STR-02 (configuration B1)", 4, "base", r"^Thor clamp bar STR-02", None, "STR-02",
     "Printed clamp bars that hold the Thor on the carrier CAR-01. Configuration B1 only."),
    ("thor_option_kit", "Thor option kit: rear I/O panel RIO-01 and Wi-Fi antenna bracket ABB-01 (proposed, not released, HOLD)", 7, "col",
     r"^Thor option kit: (?!LFS-01-C)", None, "RIO-01, ABB-01",
     "An option on configuration B1, proposed, not released, on HOLD and not part of B1: rear I/O panel RIO-01 on the T-slot of the lift column with two USB-C, "
     "one Ethernet and one DisplayPort feed-through, and the bracket ABB-01 rev A with two external Wi-Fi antennas on the left side of the column. "
     "Envelopes from the kit model. On HOLD for four reasons: in the model the right arm touches the panel RIO-01 (OP-497); the antennas have no cable route "
     "and no lead that fits; the kit cables do not fit the trunk, lane and riser that they share with the standard harness, so the kit cannot be built as "
     "modelled; no second person has checked the drawing of ABB-01."),
    ("imu", "IMU", 4, "base", r"^IMU EV_ICM-42688-P", None, "IMU-001", "TDK EV_ICM-42688-P board on the control cartridge (Gate B)."),
    ("can_boards", "CAN boards KAmod CAN TJA1051 on carriers CBC-01, PRELIMINARY (CAN1, CAN3 base end, CAN2)", 4, "base",
     r"^(CAN board KAmod CAN TJA1051|CBC-01 )", None, "CTL-003, CTL-015, CTL-CAN2",
     "Three CAN boards on the control cartridge: CAN1 to the motor driver, the base end of CAN3 to the lift, CAN2 to the battery management. Each sits on a "
     "carrier CBC-01 rev A (printed part, PRELIMINARY), not printed before the delivered board is measured; the design team then confirms the files or issues a "
     "new revision (OP-502)."),
    ("deck_boards", "Deck boards (5 V converter, 3.3 V supply, LiDAR adapter, shield block, WAGO carriers)", 4, "base",
     r"^(5 V converter RSD-60G-5|3V3 regulator|DC/DC converter Mean Well DDR-15G|LiDAR USB-UART|NAV-003 holder|SH shield block|WAGO 221)", None,
     "PWR-007, PWR-032, NAV-003", "Boards and terminals on the control cartridge."),
    ("deck_connectors", "Deck connectors (J-PWR-L, J-RS, J-LIFT, J-FS, J-CAN1, J-IO, J-LID, J-5V, J-LDR, J-CMP)", 4, "base",
     r"^J-(PWR-L|RS|LIFT|FS|CAN1|IO|LID|5V|LDR|CMP)\b", None, "WIR-001",
     "Pluggable terminal blocks of the cartridge, the LiDAR junction and the compute feed connector (envelopes)."),
    ("breaker_block", "Breaker block -Q11 to -Q20 on bracket QB-01, PRELIMINARY", 4, "base",
     r"^(Breaker 5SY|Pin busbar|DIN rail 35 x 7\.5, 231|Component plug|Disconnect terminal block|End cover Phoenix|QB-01 )", None, "QB-01",
     "Miniature circuit breakers of the branch circuits on their DIN rail with bracket QB-01. PRELIMINARY: drawn, waits for the input of the electrical lead. "
     "WARNING: the charge inlet and breaker -Q17 can be live with key switch -QS1 off."),
    ("lidar_plate", "LiDAR adapter plate LDR-04", 5, "base", r"^OAMR2-LDR-04", None, "OAMR2-LDR-04",
     "Steel plate of the LiDAR on four standoffs on the tongue of the bridge."),
    ("drive_bridge", "Drive bridge ZB-01 with F-TRAC holder and brake supply", 2, "base",
     r"^(ZB-01 |F-TRAC |Mean Well SD-50B-24)", None, "ZB-01", "Bridge over the motor driver with the traction fuse holder and the brake supply."),
    ("lane_parts", "Lane yokes LS-01, riser duct RD-01 and cable saddles CS-01", 9, "base", r"^(LS-01 |RD-01 |Cable saddle CS-01)", None, "LS-01, RD-01, CS-01",
     "Printed cable guides of the harness lanes."),
    ("wheel_brackets", "Wheel brackets WHB-01, WHB-02 and tyre guards WHB-03", 2, "base", r"^OAMR2-WHB-0[123]", None, "OAMR2-WHB-01, -02, -03",
     "Outboard and inboard brackets of the hub motors and the tyre guards."),
    ("rear_tower", "Rear tower TW-01, TW-02 and insulating plate PT-01", 3, "base", r"^(TW-0[12] |PT-01 )", None, "TW-01, TW-02, PT-01",
     "Sheet tower of the power section with its insulating plate (PT-01 is on HOLD)."),
    ("contactors", "Contactors K1 and K2 (ABB AF26-30-00-11)", 3, "base", r"^K[12] ABB AF26", None, "SAF-003",
     "Main contactors with their auxiliary contact blocks, as drawn. Not released for powered work."),
    ("safety_relay", "Safety relay Pilz PNOZ s3 with its contact fuse", 3, "base", r"^(Safety relay Pilz PNOZ|Fuse holder PNOZ-CF)", None, "SAF-004",
     "Safety relay of the stop circuit and the fuse holder of its contact path (reserved envelope), as drawn. Not released for powered work."),
    ("distribution_rail", "Distribution rail on bracket XB-01, PRELIMINARY", 3, "base",
     r"^(XB-01 |Distribution block -X1|Terminal block TB\d|End clamp E\d|DIN rail 35 x 7\.5 perforated|Relay interface module|Separator Finder|Fuse terminal -F)",
     None, "XB-01", "Distribution block, terminal blocks and the relay interface on their DIN rail with bracket XB-01. PRELIMINARY: drawn, waits for the input of the electrical lead."),
    ("regen_resistor", "Regen resistor on bracket HSB-01", 3, "base", r"^(HSB-01 |Regen resistor)", None, "PWR-010",
     "Braking resistor (envelope) on its sheet bracket."),
    ("rear_tower_parts", "Power parts in the rear tower (main fuse, links, precharge space, terminals)", 3, "base",
     r"^(FB-A |F0 |M link|negative stud bar|precharge|Reserved volume for the precharge|fuse holder FPG1|DIN rail TS35|end clamp|X-STOP|feed-through terminal|Kpre |KR |XM[12] |J-STOP|F-CHG )",
     None, "PWR-003, PWR-017, PWR-022",
     "Parts of the power section. The stop circuit is not approved by the electrical lead: drawn, not released for powered work."),
    ("bms", "Battery management", 3, "base", r"^(Daly Smart BMS|BMS front cap|BMS cap clips)", None, "PWR-002", "Battery management board with its printed caps in the right tray."),
    ("battery_cells", "Cells, 4 + 4 (envelopes)", 3, "base", r"^cell[1-4]", None, "PWR-001, PWR-023",
     "Eight cells in two trays in series (8S, 25.6 V). Envelopes; the battery pack arrives ready-made."),
    ("battery_tray", "Battery trays BT-L and BT-R", 3, "base", r"^Battery tray (left|right)", None, "BT-L, BT-R",
     "Printed trays of the two 4S groups."),
    ("panel_parts", "Panel parts (key switch, charge inlet, battery switch, stop and reset buttons, LED modules, panel connectors)", 1, "base",
     r"^(Key switch|Anderson SB50|Cover of the charge inlet|3 LED RGB Module|J-FI |J-FP |J-RI |Sticker|Warning label|Battery switch -QS1|Emergency stop Schneider|RESET push button)",
     None, "PWR-004, PWR-019", "Parts in the front and rear panels that the base CAD of 6 Dec 2026 does not carry. "
     "WARNING: the charge inlet and breaker -Q17 can be live with key switch -QS1 off."),
    ("panel_inserts", "Panel inserts SNS-F01 and SNS-R01 with the ToF and ultrasonic sensors", 5, "base",
     r"^(SNS-[FR]01-[AB] |TF-Luna|MaxBotix|MEC-009 )", None, "SNS-F01, SNS-R01",
     "Printed inserts of the front and rear panel with the ToF modules and ultrasonic sensors, and the base camera bracket."),
    ("lift_backing_plate", "Arch backing plate MEC-022", 7, "base", r"^MEC-022 ", None, "MEC-022",
     "Backing plate under the arch top sheet; the lift base joint screws into it."),
    ("lift_foot_cover", "Lift foot cover LFS-01, LFS-02, LFS-03", 7, "col", r"^LFS-0[123]\b", None, "LFS-01-A, LFS-01-B, LFS-02, LFS-03",
     "Printed cover around the lift foot."),
    ("lift_node", "Lift boxes MEC-024 with the lift controller NUCLEO-G491RE", 7, "col", r"^(MEC-024-[ABCD] |IFX007T shield|CBC-01 )", None, "CTL-017",
     "Printed lift boxes on the lift column with the lift controller board NUCLEO-G491RE (CAN3 node), its shield and the CAN board of the lift end of CAN3 on the "
     "carrier CBC-01. MEC-024-B, MEC-024-C, MEC-024-D and CBC-01 are PRELIMINARY. CBC-01 is not printed before the delivered board is measured; the design team "
      "then confirms the files or issues a new revision (OP-502)."),
    ("chest_cover", "Chest cover UPR-F01 with the logo", 8, "mov", r"^UPR-F01 ", None, "UPR-F01",
     "Printed chest cover on the arm post, black, with the orange logo of the Product Owner (word above the two lower screws, emblem below)."),
]
# sub-assemblies that the STEP details to single solder joints: one box over all bodies under the assembly path
# (component id, name or None when a COMPONENTS row names it, stage, group, path regex, bom, purpose, label of the box)
PATH_UNITS = [
    ("base_controller", "Base controller NUCLEO-H723ZG", 4, "base", r"NUCLEO-H723ZG", "CTL-001", "Drive, sensors and IMU (Gate B), on the control cartridge ELP-R.",
     "NUCLEO-H723ZG (one box over its bodies)"),
    ("lift_node", None, 7, "col", r"NUCLEO-G491RE", None, None, "NUCLEO-G491RE lift controller (one box over its bodies)"),
    ("lift_node", None, 7, "col", r"CAN board KAmod CAN TJA1051", None, None, "CAN board KAmod CAN TJA1051, CAN3 lift end (one box over its bodies)"),
]
# a name regex that holds only inside these modules (the same purchased part sits in the chest as well)
ONLY_IN = {"panel_parts": r"^MMP\.(01|10|11) ", "panel_inserts": r"^MMP\.(10|11) ", "can_boards": r"^MMP\.12 "}
# components that an issue may not carry: no body, no component
OPTIONAL = {"thor_option_kit", "compute_converter", "thor_clamp", "regen_resistor"}
HARNESS_ID = "harness_prelim"
# placement parts of build.py that the import keeps (everything else in the base group is replaced by imported bodies)
KEEP_BASE = {"lift_base_plate"}
# parts of the lift groups that the import replaces (the routed upper-body harness of build.py and its fittings)
SUPERSEDE_UPPER = {"dp_lift"}
# components of build.py outside the base group that an imported component of the same id replaces
REPLACE_COMPONENTS = {"lift_node"}
# GLB nodes of the 6 Dec 2026 base CAD that the import replaces
HIDE_GLB = ["lidar_support", "lidar_spacer", "compute", "base_controller", "controller_plate", "electronics_bracket",
            "driver_mount", "imu"]
# registry components (model.js) whose geometry is gone; ids reused by imported components are replaced instead
DROP_REGISTRY = ["lidar_support", "lidar_spacer", "controller_plate", "electronics_bracket", "driver_mount",
                 "wireless_charging_receiver"]   # superseded: no wireless charging now or later (owner ruling of 27 Dec 2026)
# the LiDAR GLB node moves to the box of the LiDAR (frames_A1.json lidar_S3)
GLB_PLACE = {"lidar": "lidar_S3"}
STAGE_OFFSET = {1: [0, 0, 0.30], 2: [0, 0, -0.12], 3: [-0.25, 0, 0.30], 4: [0.10, 0, 0.42], 5: [0.18, 0, 0.36],
                7: [0, 0, 0.12], 8: [0.18, 0, 0.10], 9: [0, 0, 0.20]}
HARNESS_TEXT = "Harness, PRELIMINARY: cable numbers and routes of the cable route list of the package, not confirmed by the electrical lead"
STAGE_TEXT = {
    1: "Steel deck (base), front, rear and side panels, four corner supports and the centre bracket, with the panel parts (key switch, charge inlet, battery switch, stop and reset buttons, LED modules).",
    2: "Two hub motor wheels with brakes on the wheel brackets WHB-01 and WHB-02 with the tyre guards WHB-03, four swivel castors, the motor driver under the drive bridge ZB-01.",
    3: "Rear tower TW-01 and TW-02 with the contactors K1 and K2, the safety relay with its contact fuse, the distribution rail on XB-01 (PRELIMINARY), 4 + 4 cells in two printed trays and the battery management. The stop circuit is not approved: no powered work.",
    4: "Bridge ELB-01 with the control cartridge ELP-R, the base controller and the breaker block on QB-01 (PRELIMINARY); the compute unit on the carrier CAR-01 under the deck. Configuration A1 (default): reComputer Robotics J4011. Configuration B1: Jetson AGX Thor with its converter. Never both.",
    5: "Sensors: LiDAR on the flat tongue of the bridge on its plate LDR-04, base camera, ultrasonic and ToF sensors in the panel inserts SNS-F01 and SNS-R01.",
    9: HARNESS_TEXT + ". Lane yokes LS-01, riser duct RD-01, saddles CS-01 and the cable chain behind the lift hold them. The drawn cables stay in the place for the retracted lift.",
}
TOUR_MAP = {"rear_plate": "rear_tower", "rz_f0": "rear_tower_parts", "rz_fbb": "rear_tower_parts", "rz_bms": "bms",
            "rz_pwr017": "rear_tower_parts", "rz_disc": "panel_parts", "battery_series_link": None,
            "tz_receiver": None,   # superseded: outline of the layout of 14 Dec 2026, no wireless charging now or later
            "rz_batcon": None, "side_plates": "cartridges", "bay_usbpd": "deck_boards", "bay_pwr032": "deck_boards",
            "bay_usbhub": "deck_boards", "bay_usbcan": "deck_boards", "bay_lidar_uart": "deck_boards",
            "wheel_guards": "wheel_brackets", "ch_central": HARNESS_ID, "harness_fittings": HARNESS_ID,
            "harness_rev23": HARNESS_ID, "lower_panel": "cartridges"}
# Captions of the tour for the model that is drawn now, by the time of their key in seconds; the other captions stay as they are.
# A time without a key stops the script. test_roadmap_tour.py checks that no caption names a superseded component.
TOUR_CAPTION = {
    28.5: "Battery: 4 + 4 EVE LF105 cells (8S LiFePO4) upright in two printed side trays, joined by the series link C00 (its connector PWR-018 is on HOLD)",
    33.5: "Compute unit (A1: Jetson Orin on the J401 carrier; B1: Jetson AGX Thor Developer Kit), base controller NUCLEO-H723ZG and IMU",
    46: "Lift boxes on the static column: lift controller NUCLEO-G491RE in box B, one CAN board in box A",
    50: "Rear tower, cover off: contactors K1 and K2, safety relay PNOZ s3, main fuse, distribution rail (PRELIMINARY) and braking resistor; battery switch in the rear panel",
    54: "Rear section: manual charging only, through the SB50 inlet in the rear panel; the battery management unit on edge in its holder at the right battery tray",
    58.5: HARNESS_TEXT,
    65: "Front bay: control cartridge with base controller, IMU and three CAN boards, breaker block, computer. The USB hub sits in the lift-top enclosure",
    71.5: "All lift and upper-body cables enter from the rear: one cable chain behind the lift (lift retracted). " + HARNESS_TEXT,
    73.5: "Lift moving up to the top of its 350 mm stroke: the chain rolls over its 75 mm radius. The drawn cables stay in the place for the retracted lift",
    79.5: "Lift extended: the second E-stop, button up, in the lid of the box on the moving adapter plate (in hardware rev 4.6 the lift-top enclosure; drawn from the CAD of 6 Dec 2026)",
}
LABELS = {"electronics_bridge": "Bridge ELB-01", "cartridges": "Cartridge ELP-R, carrier CAR-01",
          "compute": "Compute (A1: J4011; B1: Thor)", "compute_converter": "RSD-300B-24 (configuration B1)",
          "thor_clamp": "Thor clamp bars (configuration B1)", "thor_option_kit": "Thor option kit (proposal, HOLD)",
          "can_boards": "CAN boards, PRELIMINARY", "deck_boards": "Deck boards", "deck_connectors": "Deck connectors", "breaker_block": "Breaker block, PRELIMINARY",
          "lidar_plate": "LiDAR plate LDR-04", "drive_bridge": "Drive bridge ZB-01", "lane_parts": "Lane yokes, riser duct",
          "wheel_brackets": "Wheel brackets", "rear_tower": "Rear tower", "contactors": "Contactors K1, K2",
          "safety_relay": "Safety relay PNOZ s3", "distribution_rail": "Distribution rail, PRELIMINARY",
          "regen_resistor": "Regen resistor", "rear_tower_parts": "Power section",
          "bms": "Battery management", "battery_cells": "Cells, 4 + 4", "battery_tray": "Battery trays",
          "panel_parts": "Panel parts", "panel_inserts": "Panel inserts, sensors", "lift_backing_plate": "Arch backing plate",
          "lift_foot_cover": "Lift foot cover", "lift_node": "Lift boxes, lift controller",
          "chest_cover": "Chest cover UPR-F01", HARNESS_ID: "Harness, PRELIMINARY"}


def release():
    import yaml
    with open(os.path.join(HERE, "facts.yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)["rev46"]


def read_bodies(v):
    with open(os.path.join(PACK, "cad", "bodies_%s.csv" % CFG[v]), encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    kit = os.path.join(PACK, "cad", "bodies_kit_%s.csv" % CFG[v])   # Thor option kit: drawn in the B1 view, a proposal on HOLD
    if os.path.exists(kit):
        with open(kit, encoding="utf-8") as f:
            rows += list(csv.DictReader(f))
    return rows


def bkey(r):
    return (r["name"].strip(), tuple(round(float(r[k]), 4) for k in ("x_min", "y_min", "z_min", "x_max", "y_max", "z_max")))


def bbox(r):
    return [float(r[k]) for k in ("x_min", "y_min", "z_min")], [float(r[k]) for k in ("x_max", "y_max", "z_max")]


def finish_rules():
    with open(os.path.join(MODEL, "finish.json"), encoding="utf-8") as f:
        fin = json.load(f)
    out = []
    for rname, rule in fin["rules"].items():
        for pn in rule.get("part_numbers", []):
            out.append((pn, rname, fin["colours"][rule["colour"]]["srgb"]))
        for vname, var in (rule.get("variants") or {}).items():
            for pn in var.get("part_numbers", []):
                out.append((pn, rname + "." + vname, fin["colours"][var.get("colour", rule["colour"])]["srgb"]))
    out.sort(key=lambda t: -len(t[0]))   # longest part number first
    return out


NAME_PN = {r"^Battery tray left": "BT-L", r"^Battery tray right": "BT-R"}   # own parts named without their part number
PLATE = "#8a8f94"   # plates and profiles without a scheme rule (insulating plate PT-01, backing plate MEC-022) keep a neutral colour


def colour_of(r, rules):
    """(colour, rule name) of a body: the finish rule of its part number, else its STEP colour, else a neutral colour."""
    name, cls = r["name"].strip(), r["class"]
    for rx, pn in NAME_PN.items():
        if re.match(rx, name):
            name = pn + " " + name
    if cls in ("sheet", "printed", "plate_or_profile"):
        for pn, rname, srgb in rules:
            if re.match(r"(OAMR2-)?" + re.escape(pn.replace("OAMR2-", "")) + r"\b", name):
                return srgb, rname
        if re.match(r"^#[0-9a-f]{6}$", r.get("colour") or ""):
            return r["colour"], "step colour"
        return PLATE, "plate"
    if re.search(r"NUCLEO|J401|IMU|RSD-60|regulator|CAN board|USB-UART|IFX007T", name):
        return BOARD, "purchased"
    return PURCHASED, "purchased"


def box_prim(lo, hi, c, name=None):
    s = [R(max(h - l, 0.0005)) for l, h in zip(lo, hi)]
    d = {"t": "box", "s": s, "p": [R((l + h) / 2) for l, h in zip(lo, hi)], "c": c}
    if name:
        d["n"] = name[:80]
    return d


def shift(lo, hi, group):
    if group in ("col", "mov"):
        return [lo[0] - COL_X, lo[1], lo[2]], [hi[0] - COL_X, hi[1], hi[2]]
    return lo, hi


def mesh_box(V, F, lo, hi):
    """Append an axis-aligned box (lo, hi) to the flat vertex list V and index list F."""
    b = len(V) // 3
    for i in range(8):
        V.extend([hi[0] if i & 1 else lo[0], hi[1] if i & 2 else lo[1], hi[2] if i & 4 else lo[2]])
    for q in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        F.extend([b + q[0], b + q[1], b + q[2], b + q[0], b + q[2], b + q[3]])


def mesh_prism(V, F, poly, z0, z1):
    """Extruded convex polygon (x, y list, counter-clockwise) from z0 to z1."""
    b, n = len(V) // 3, len(poly)
    for z in (z0, z1):
        for x, y in poly:
            V.extend([R(x, 5), R(y, 5), R(z, 5)])
    for i in range(1, n - 1):
        F.extend([b, b + i + 1, b + i])               # bottom
        F.extend([b + n, b + n + i, b + n + i + 1])   # top
    for i in range(n):
        j = (i + 1) % n
        F.extend([b + i, b + j, b + n + j, b + i, b + n + j, b + n + i])


def bridge_mesh(lo, hi, c, name):
    """ELB-01 from its box: deck, side legs, two front legs and the LiDAR tongue (1.2 mm sheet)."""
    t = 0.0012
    x0, x1, y0, y1, z0, z1 = lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]
    xt = x1 - 0.061                      # tongue: 61 mm long, 148 mm wide at the deck edge, 84 mm at the tip
    V, F = [], []
    mesh_box(V, F, [x0, y0, z1 - t], [xt, y1, z1])                       # deck
    for s in (-1, 1):                                                    # side legs with feet
        ya, yb = (y0, y0 + t) if s < 0 else (y1 - t, y1)
        mesh_box(V, F, [x0, ya, z0], [xt, yb, z1])
        fa, fb = (y0, y0 + 0.02) if s < 0 else (y1 - 0.02, y1)
        mesh_box(V, F, [x0, fa, z0], [xt, fb, z0 + t])
        yc = 0.144 * s                                                   # front legs 40 mm wide at y +/-0.144
        mesh_box(V, F, [xt - t, yc - 0.02, z0], [xt, yc + 0.02, z1])
        mesh_box(V, F, [xt - 0.02, yc - 0.02, z0], [xt, yc + 0.02, z0 + t])
    mesh_box(V, F, [x0, y0, z1 - 0.012], [x0 + t, y1, z1])               # rear edge flange
    poly, rr = [], 0.006                                                 # tongue with R6 tip corners
    poly += [(xt, -0.074), (x1 - rr, -0.042 + 0.0)]
    for k in range(1, 6):
        a = -math.pi / 2 + k * (math.pi / 2) / 6
        poly.append((x1 - rr + rr * math.cos(a), -0.042 + rr + rr * math.sin(a)))
    for k in range(0, 6):
        a = k * (math.pi / 2) / 6
        poly.append((x1 - rr + rr * math.cos(a), 0.042 - rr + rr * math.sin(a)))
    poly += [(x1 - rr, 0.042), (xt, 0.074)]
    mesh_prism(V, F, poly, z1 - t, z1)
    return {"t": "mesh", "v": [R(v, 5) for v in V], "f": F, "c": c, "n": (name.split(" (")[0] + " (built from its box)")[:80]}


# printed trays and boxes drawn as a floor and a perimeter wall (box of the body, floor thickness, wall thickness), so that
# the boards, cells and the compute unit they carry stay visible; the real pockets, fences and posts are not in the pack
TRAYS = [(r"^ELP-[LR] ", 0.011, 0.002), (r"^Carrier CAR-01 ", 0.004, 0.002), (r"^Battery tray (left|right)", 0.003, 0.003),
         (r"^MEC-024-[AB] lift box body", 0.003, 0.003)]


def tray_mesh(lo, hi, floor, wall, c, name):
    V, F = [], []
    mesh_box(V, F, lo, [hi[0], hi[1], lo[2] + floor])
    mesh_box(V, F, [lo[0], lo[1], lo[2]], [lo[0] + wall, hi[1], hi[2]])
    mesh_box(V, F, [hi[0] - wall, lo[1], lo[2]], [hi[0], hi[1], hi[2]])
    mesh_box(V, F, [lo[0], lo[1], lo[2]], [hi[0], lo[1] + wall, hi[2]])
    mesh_box(V, F, [lo[0], hi[1] - wall, lo[2]], [hi[0], hi[1], hi[2]])
    return {"t": "mesh", "v": [R(v, 5) for v in V], "f": F, "c": c, "n": (name + " (floor and walls drawn from its box)")[:80]}


def harness_prims(v):
    """Loom segments of one configuration as tubes along the long axis of their boxes. PRELIMINARY."""
    with open(os.path.join(PACK, "harness", "segment_boxes_ros_%s.json" % CFG[v]), encoding="utf-8") as f:
        boxes = json.load(f)
    out = []
    for name, b in boxes.items():
        lo, hi = b[:3], b[3:]
        m = re.search(r"\(d (\d+)\)", name)
        d = float(m.group(1)) / 1000 if m else 0.008
        ext = [h - l for l, h in zip(lo, hi)]
        ax = ext.index(max(ext))
        a = [(l + h) / 2 for l, h in zip(lo, hi)]
        bpt = list(a)
        a[ax], bpt[ax] = lo[ax] + d / 2, hi[ax] - d / 2
        if ext[ax] <= d:
            a[ax], bpt[ax] = lo[ax], hi[ax]
        if max(abs(p - q) for p, q in zip(a, bpt)) < 1e-4:
            continue   # a segment box with no length (a pass-through point): nothing to draw
        c = HARNESS["P"] if re.search(r"\bpower\b", name) else HARNESS["S"]
        out.append({"t": "tube", "pts": [[R(x) for x in a], [R(x) for x in bpt]], "r": R(d / 2, 5), "c": c, "n": name[:80]})
    return out


def build_parts():
    A, B = read_bodies("A"), read_bodies("B")
    ka, kb = {bkey(r) for r in A}, {bkey(r) for r in B}
    rules = finish_rules()
    parts, comp_parts, comp_vars = {}, {}, {}
    rows = [(r, "A") for r in A] + [(r, "B") for r in B if bkey(r) not in ka]
    merged, no_rule = {}, []
    for r, src in rows:
        if r["class"] in ("fastener", "harness"):
            continue
        name, path = r["name"].strip(), r["assembly_path"]
        var = "AB" if (bkey(r) in ka and bkey(r) in kb) else src
        unit = next((u for u in PATH_UNITS if re.search(u[4], path)), None)
        if unit:
            cid, group, label = unit[0], unit[3], unit[7]
            lo, hi = shift(*bbox(r), group)
            m = merged.setdefault((cid, var, label), {"lo": lo, "hi": hi, "group": group})
            m["lo"] = [min(a, b) for a, b in zip(m["lo"], lo)]
            m["hi"] = [max(a, b) for a, b in zip(m["hi"], hi)]
            continue
        for cid, cname, stage, group, rx, merge, bom, purpose in COMPONENTS:
            if re.search(rx, name) and (cid not in ONLY_IN or re.search(ONLY_IN[cid], path)):
                break
        else:
            continue
        lo, hi = shift(*bbox(r), group)
        c, rule = colour_of(r, rules)
        if rule in ("step colour", "plate") and r["class"] in ("sheet", "printed"):
            no_rule.append(name)
        pid = PID + "%s_%d" % (cid, int(r["index"])) if src == "A" else PID + "%s_b%d" % (cid, int(r["index"]))
        tray = [t for t in TRAYS if re.search(t[0], name)]
        if merge == "bridge":
            prim = bridge_mesh(lo, hi, c, name)
        elif tray:
            prim = tray_mesh(lo, hi, tray[0][1], tray[0][2], c, name)
        else:
            prim = box_prim(lo, hi, c, name)
        parts[pid] = {"group": group, "prims": [prim], "variant": var, "rule": rule, "name": name}
        comp_parts.setdefault(cid, []).append(pid)
        comp_vars.setdefault(cid, set()).add(var)
    for cid, pids in comp_parts.items():   # a component of one body keeps one part id over the issues (link_map.yaml names r46_imu)
        if len(pids) == 1:
            parts[PID + cid] = parts.pop(pids[0])
            comp_parts[cid] = [PID + cid]
    for n, ((cid, var, label), m) in enumerate(sorted(merged.items())):
        pid = PID + "%s_%s%d" % (cid, var.lower(), n)
        parts[pid] = {"group": m["group"], "prims": [box_prim(m["lo"], m["hi"], BOARD, label)], "variant": var, "rule": "purchased",
                      "name": label}
        comp_parts.setdefault(cid, []).append(pid)
        comp_vars.setdefault(cid, set()).add(var)
    for v in ("A", "B"):   # harness of both configurations
        pid = PID + "harness_%s" % v.lower()
        parts[pid] = {"group": "base", "prims": harness_prims(v), "variant": v, "rule": "harness", "name": "harness " + CFG[v]}
        comp_parts.setdefault(HARNESS_ID, []).append(pid)
        comp_vars.setdefault(HARNESS_ID, set()).add(v)
    return parts, comp_parts, comp_vars, sorted(set(no_rule))


def logo():
    os.makedirs(os.path.join(MODEL, "logo"), exist_ok=True)
    out = {}
    for f, key, w, zc in (("botshare_word_orange.png", "word", 0.070, 0.888), ("botshare_emblem_orange.png", "emblem", 0.066, 0.8235)):
        shutil.copyfile(os.path.join(LOGO_SRC, f), os.path.join(MODEL, "logo", f))
        with open(os.path.join(LOGO_SRC, f), "rb") as fh:
            data = fh.read()
        wpx, hpx = int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")   # PNG IHDR
        out[key] = {"file": "logo/" + f, "w": w, "h": R(w * hpx / wpx, 5), "x": R(0.313 - COL_X + 0.0006, 5), "y": 0.0,
                    "z": zc, "sha256": hashlib.sha256(data).hexdigest()}
    return out


def write_lists():
    """cable_list_rev46.csv: the PRELIMINARY cables of both configurations (harness.py over the pack lists). Route lengths, no
    cut lengths (rev46_pack.py, ROUTE_COLUMN)."""
    from harness import preliminary_cables
    from rev46_pack import CABLE_HEAD
    rows = preliminary_cables(PACK, configs=(CFG["A"], CFG["B"]))
    for r in rows:
        r["variant"] = {"A and B": "A1 and B1", "A": "A1", "B": "B1"}[r["variant"]]
    cols = ["cable", "variant", "status"] + CABLE_HEAD[1:]
    with open(os.path.join(MODEL, "cable_list_rev46.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    sched = os.path.join(PACK, "assembly", "fastener_schedule.csv")   # fastener schedule per configuration, from the pack
    if os.path.isfile(sched):
        with open(sched, encoding="utf-8", newline="") as f:
            data = list(csv.reader(f))
        with open(os.path.join(MODEL, "fastener_schedule.csv"), "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(data)
    return rows


BOM_TEXT = {"part": "Component / assembly", "part_number": "Model / order code"}   # columns of bom_coverage.csv: keys of the page rows


def refresh_bom_text(rows):
    """Text columns of bom_coverage.csv from their sources: the PARTS rows of hardware.html (component, part number) with the
    texts that an owner decision supersedes (PAGE_OVERRIDE in bom717f.py, which rev46_pages.py writes on the page later in the
    same run) and bom_map.yaml (geometry source and the reason of a line that is not drawn). build.py writes the file; this
    step keeps its texts true between two runs of build.py."""
    import yaml
    from bom717f import PAGE_OVERRIDE
    from frames import REPO
    with open(os.path.join(REPO, "docs", "assets", "roadmap", "hardware.html"), encoding="utf-8") as f:
        page = f.read()
    parts = json.JSONDecoder().raw_decode(page, page.index("var PARTS=") + 10)[0]
    with open(os.path.join(HERE, "bom_map.yaml"), encoding="utf-8") as f:
        bmap = yaml.safe_load(f)
    for r in rows:
        p, m = dict(parts.get(r["id"]) or {}, **PAGE_OVERRIDE.get(r["id"], {})), bmap.get(r["id"]) or {}
        for col, key in BOM_TEXT.items():
            if p.get(key) is not None:
                r[col] = p[key][:90] if col == "part_number" else p[key]
        if r["geometry_source"] and m.get("geo"):
            r["geometry_source"] = m["geo"]
        if r["reason_not_drawn"] and m.get("reason"):
            r["reason_not_drawn"] = m["reason"]


def patch_bom_coverage(comps, gone, rel):
    """bom_coverage.csv of build.py: a row drawn by a component that the import removed points to the imported component
    that carries its BOM id, else it is marked as not drawn."""
    path = os.path.join(MODEL, "bom_coverage.csv")
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    cols = list(rows[0])
    by_bom = {}
    for c in comps:
        for b in re.split(r",\s*", c["bom"]):
            by_bom.setdefault(b, []).append(c["id"])
    changed = 0
    src = "%s %s CAD (%s)" % (rel["rev"], rel["issue"], rel["date"])
    base = {c["id"] for c in comps if "Configuration B1 only" not in c.get("label", "")}
    refresh_bom_text(rows)
    for r in rows:
        mc = [x.strip() for x in r["model_component"].split(",") if x.strip()]
        new = [x for x in mc if x not in gone]
        if r["id"] in by_bom:
            new = list(dict.fromkeys(new + by_bom[r["id"]]))
        if new != mc:
            changed += 1
            r["model_component"] = ", ".join(new)
        placed = r["class"] != "not drawn"   # bom_map.yaml: a row that names another part than the drawn one stays "not drawn"
        if placed and set(new) & {c["id"] for c in comps}:   # the sources of an imported row follow the issue at every run
            r["position_source"], r["geometry_source"] = src, "box of the body in the full assembly STEP"
        if placed and r["id"] in by_bom and set(by_bom[r["id"]]) & base:
            r["drawn"], r["reason_not_drawn"] = "y", ""
        elif not new and (mc or r["reason_not_drawn"].startswith("its drawn part was replaced")):
            r["drawn"] = "n"
            r["reason_not_drawn"] = "its drawn part was replaced by the hardware import; no imported body carries this BOM row"
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    return changed


def main():
    rel = release()
    pfile, efile = os.path.join(MODEL, "placement.json"), os.path.join(MODEL, "exploded.json")
    with open(pfile, encoding="utf-8") as f:
        P = json.load(f)
    with open(efile, encoding="utf-8") as f:
        E = json.load(f)
    old = P.pop("rev23", None)
    stale = set()
    if old:   # rerun on its own output (or on the output of the rev23 importer): restore the build.py state first
        for pid in old["added_parts"]:
            P["geometry"].pop(pid, None)
        P["components"] = [c for c in P["components"] if c["id"] not in old["added_components"]]
        P["geometry"].update(old["superseded"]["geometry"])
        P["components"].extend(old["superseded"]["components"])
        P["hide_glb"] = old["superseded"]["hide_glb"]
        stale = set(old["added_components"])
    parts, comp_parts, comp_vars, no_rule = build_parts()
    # parts of build.py that the import replaces
    replaced = {pid for c in P["components"] if c["id"] in REPLACE_COMPONENTS for pid in c.get("parts", [])}
    sup_geo = {pid: e for pid, e in P["geometry"].items()
               if (e["group"] == "base" and pid not in KEEP_BASE) or pid.startswith("harness_") or pid in SUPERSEDE_UPPER or pid in replaced}
    keep_ids = set(P["geometry"]) - set(sup_geo)
    sup_comp = [c for c in P["components"] if c.get("parts") and not (set(c["parts"]) & keep_ids)]
    for pid in sup_geo:
        del P["geometry"][pid]
    P["components"] = [c for c in P["components"] if c not in sup_comp]
    superseded = {"geometry": sup_geo, "components": sup_comp, "hide_glb": list(P.get("hide_glb", []))}
    P["hide_glb"] = sorted(set(P.get("hide_glb", [])) | set(HIDE_GLB))
    P["geometry"].update({pid: {"group": e["group"], "prims": e["prims"]} for pid, e in parts.items()})
    with open(os.path.join(PACK, "cad", "frames_%s.json" % CFG["A"]), encoding="utf-8") as f:
        FA = json.load(f)
    comps, variants = [], {}
    title = "Hardware %s %s (%s)" % (rel["rev"], rel["issue"], rel["date"])
    table = [(c[0], c[1], c[2], c[3], c[6], c[7]) for c in COMPONENTS]
    table += [(u[0], u[1], u[2], u[3], u[5], u[6]) for u in PATH_UNITS if u[1]]
    table.append((HARNESS_ID, "Harness, PRELIMINARY (per configuration)", 9, "base", "WIR-001",
                  "Loom segments of the PRELIMINARY harness, per configuration; not confirmed by the electrical lead."))
    stages = {}
    for cid, cname, stage, group, bom, purpose in table:
        ps = comp_parts.get(cid, [])
        if not ps:
            if cid in OPTIONAL:
                continue
            raise SystemExit("rev46.py: component %s matched no body of the pack" % cid)
        vs = comp_vars[cid]
        c = {"id": cid, "name": cname, "qty": 1, "geometry": "primitive", "bom": bom, "purpose": purpose,
             "source": "%s: boxes of cad/bodies_%s.csv and bodies_%s.csv%s" % (
                 title, CFG["A"], CFG["B"], "; harness/segment_boxes_ros_%s.json and _%s.json (PRELIMINARY)" % (CFG["A"], CFG["B"]) if cid == HARNESS_ID else ""),
             "class": "CAD box", "position_source": "%s %s CAD (%s)" % (rel["rev"], rel["issue"], rel["date"]),
             "link": "https://github.com/openAMRobot/openamrobot-docs/blob/main/scripts/roadmap_model/rev46/README.md",
             "parts": ps, "rev23": True}
        if cid == "electronics_bridge":
            c["source"] += "; shape built from its box (no mesh in the pack)"
        if cid == HARNESS_ID:
            c["label"] = "PRELIMINARY: not confirmed by the electrical lead"
        elif "PRELIMINARY" in cname:
            c["label"] = "PRELIMINARY: drawn, waits for the input of the electrical lead"
        if vs == {"B"}:
            c["label"] = "Configuration B1 only; never fitted together with configuration A1"
        comps.append(c)
        stages[cid] = (stage, group)
        for pid in ps:
            variants[pid] = parts[pid]["variant"]
    P["components"] = [c for c in P["components"] if c["id"] not in {k["id"] for k in comps}] + comps
    lid = FA[GLB_PLACE["lidar"]]
    P["glb_place"] = {"lidar": {"centre": [R(v) for v in lid["centre"]], "min_z": R(lid["bbox_min"][2]),
                                "source": "frames_%s.json lidar_S3 (box of the LiDAR bodies)" % CFG["A"]}}
    P["variants"] = {"default": "A", "parts": variants,
                     "labels": {"A": "Configuration A1 (standard): " + rel["variants"]["A"],
                                "B": "Configuration B1: " + rel["variants"]["B"]},
                     "rule": "never both: a part of A1 only is hidden in B1 and the reverse"}
    P["registry_patch"] = {"drop": DROP_REGISTRY, "replace": sorted({c["id"] for c in comps} & {"compute", "base_controller", "imu", "battery_cells", "battery_tray"}),
                           "about": "hardware import: registry components of model.js dropped (their geometry is gone) or replaced by the imported component of the same id"}
    P["logo"] = logo()
    P["logo"]["part"] = comp_parts["chest_cover"][0]
    P["rev23"] = {"pack": title, "added_parts": sorted(parts), "added_components": [c["id"] for c in comps],
                  "superseded": superseded}
    P["meta"] = {k: v for k, v in P["meta"].items() if k not in DROP_REGISTRY}
    with open(pfile, "w", encoding="utf-8") as f:
        json.dump(P, f, separators=(",", ":"))
    # exploded.json
    gone = {c["id"] for c in sup_comp} | set(DROP_REGISTRY) | stale
    gone -= {c["id"] for c in comps}
    for cid in gone:
        E["components"].pop(cid, None)
        E["labels"].pop(cid, None)
    for c in comps:
        cid = c["id"]
        stage, group = stages[cid]
        off = STAGE_OFFSET.get(stage, [0, 0, 0.2])
        ent = {"stage": stage, "offsets": {pid: off for pid in comp_parts[cid]}}
        if group == "base" and stage != 9:
            ent["open"] = {pid: [0, 0, 0.1] for pid in comp_parts[cid]}
        E["components"][cid] = ent
        E["labels"][cid] = LABELS.get(cid) or E["labels"].get(cid) or c["name"]
    for n, t in STAGE_TEXT.items():
        E["stages"][n - 1]["text"] = t
    live = {c["id"] for c in comps}

    def remap(ids):
        out = []
        for h in ids:
            h = TOUR_MAP.get(h, h)
            if h and (h not in gone or h in live):
                out.append(h)
        return list(dict.fromkeys(out))

    times = [k["t"] for k in E["tour"]["keys"]]
    lost = [t for t in TOUR_CAPTION if times.count(t) != 1]
    if lost:
        raise SystemExit("rev46.py: TOUR_CAPTION names times without one key of the tour: %s" % lost)
    for k in E["tour"]["keys"]:
        if k["t"] in TOUR_CAPTION:
            k["caption"] = TOUR_CAPTION[k["t"]]
        for w in ("hide", "labels", "focus"):   # tour keys of earlier layouts point at the imported component that replaces the part
            if w in k:
                k[w] = remap(k[w])
        if isinstance(k.get("frame"), list):
            k["frame"] = remap(k["frame"])
    E["views"]["open_base"]["frame"] = [x for x in E["views"]["open_base"]["frame"] if x not in gone]
    E["generated"] = sorted((set(E.get("generated", [])) - gone) | live)
    with open(efile, "w", encoding="utf-8") as f:
        json.dump(E, f, indent=1, ensure_ascii=False)
        f.write("\n")
    write_lists()
    nbom = patch_bom_coverage(comps, gone | {c["id"] for c in sup_comp} - live, rel)
    summary = {"pack": title, "components": {c["id"]: {"parts": len(c["parts"]), "variants": sorted(comp_vars[c["id"]])} for c in comps},
               "superseded_parts": sorted(sup_geo), "superseded_components": sorted(c["id"] for c in sup_comp),
               "hidden_glb": P["hide_glb"], "dropped_registry": DROP_REGISTRY, "own_parts_without_finish_rule": no_rule,
               "bom_rows_repointed": nbom, "a_only": sorted(p for p, v in variants.items() if v == "A"), "b_only": sorted(p for p, v in variants.items() if v == "B")}
    with open(os.path.join(MODEL, "rev46_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1)
        f.write("\n")
    print("rev46: %d parts, %d components, %d superseded parts, A1 only %d, B1 only %d" % (
        len(parts), len(comps), len(sup_geo), len(summary["a_only"]), len(summary["b_only"])))


def mass():
    """model/rev46_mass.json: the mass figures of the package per configuration, as the block rev46 of facts.yaml records
    them with their source. Design values of the mass budget of the package, nothing weighed; no figure is computed here."""
    rel = release()
    m = rel.get("mass") or {}
    out = {"method": "Figures of the mass budget of the hardware package (%s %s), copied with their source. Design values, nothing weighed." % (rel["rev"], rel["issue"]),
           "source": m.get("source", ""), "variants": {}}
    for v in ("A", "B"):
        e = m.get(CFG[v]) or {}
        out["variants"][v] = {"configuration": CFG[v], "total_kg": e.get("total_kg"), "payload_limit_kg": e.get("payload_limit_kg"),
                              "note": e.get("note", "")}
    with open(os.path.join(MODEL, "rev46_mass.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print("rev46 mass:", {CFG[v]: out["variants"][v]["total_kg"] for v in ("A", "B")})


if __name__ == "__main__":
    mass() if "--mass" in sys.argv else main()
