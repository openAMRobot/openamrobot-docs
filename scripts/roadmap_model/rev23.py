#!/usr/bin/env python3
"""Hardware rev23 (issue 2, 14 Dec 2026) into the roadmap model.

Reads the rev23 data pack copy in scripts/roadmap_model/rev23/ (boxes and frames, no meshes; README.md there) and
rewrites, after build.py:
  docs/assets/roadmap/model/placement.json  the base interior of rev23 (front electronics on bridge ELB-01 rev L,
                                            drive bridge, rear tower, battery trays, wheel brackets, panel parts),
                                            option B (Thor, converter, lower panel LWP-01) as its own group, the lift
                                            foot cover, the chest cover UPR-F01 with the Product Owner logo, the
                                            PRELIMINARY harness segments of both variants; the earlier base parts
                                            it replaces are kept under rev23.superseded so a rerun is idempotent
  docs/assets/roadmap/model/exploded.json   stages and offsets of the rev23 components (merged, generated ids)
  docs/assets/roadmap/model/logo/           the logo files of the Product Owner (copied, not redrawn)
  docs/assets/roadmap/model/rev23_summary.json  counts, the variant split and the checks of this step
Run by run_all.sh after build.py. Usage: python3 scripts/roadmap_model/rev23.py
Rules (decisions of the import, listed in the docs pull request):
- Every rev23 body is drawn as its box from bodies_rev23_A/B.csv; purchased sub-assemblies (J401, NUCLEO) as one box.
- Bridge ELB-01 rev L is built from its box and the change note dimensions (deck, side legs, two front legs 40 mm
  wide at y +/-0.144, flat trapezoidal tongue 148 / 84 / 61 mm with R6 tip corners), not from a mesh.
- A body is in A, in B or in both by its name and box in the two files; variant A is the default view.
- GLB nodes that rev23 replaces are hidden (hide_glb); the LiDAR GLB keeps its mesh and moves to its rev23 box.
- Purchased parts keep a neutral colour; own parts take the rule colour of model/finish.json by part number.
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

PACK = os.path.join(HERE, "rev23")
LOGO_SRC = os.path.join(PACK, "logo")
COL_X = 0.06          # column axis x of bp000 (model.js DIMS.BP.bp000): col and mov groups are in x from it
R = lambda v, n=4: round(float(v), n)

PURCHASED = "#4a4f55"
BOARD = "#2f6b3a"
HARNESS = {"P": "#c0392b", "S": "#2980b9"}

# component id, name, stage, group, body name regex (on the stripped name), merge (one box for all bodies),
# bom (BOM row or part number), purpose; matched in this order; a body takes the first match
COMPONENTS = [
    ("electronics_bridge", "Electronics bridge ELB-01 rev L", 4, "base", r"^ELB-01 front bracket", "bridge", "ELB-01",
     "Steel bridge over the front bay, 135 mm clear, two side legs and two front legs; the LiDAR sits on its flat tongue."),
    ("cartridges", "Cartridges ELP-L (compute) and ELP-R (control)", 4, "base", r"^ELP-[LR] ", None, "ELP-L, ELP-R",
     "Printed cartridges on the bridge deck: ELP-L carries the compute of variant A, ELP-R the control boards."),
    ("compute", "Compute (variant A: Jetson Orin on the J401 carrier; option B: Jetson AGX Thor Developer Kit)", 4, "base",
     r"(J401 PCBA|^NVIDIA Jetson AGX Thor)", "path", "CMP-001, CMP-002",
     "Runs the ROS 2 software. Variant A (default): Orin on the J401 carrier on cartridge ELP-L. Option B: Thor on the lower panel LWP-01."),
    ("compute_converter", "DC-DC converter Mean Well DDR-240B-24 (option B)", 4, "base", r"^Mean Well DDR-240B-24", None, "PWR-030",
     "24 V supply of the Thor in option B, upright on its DIN rail on the lower panel."),
    ("lower_panel", "Lower panel LWP-01 with clamps LWP-02 and DIN rails (option B)", 4, "base",
     r"^(LWP-0[12]\b|DIN rail NS 35)", None, "LWP-01-L, LWP-01-R, LWP-02",
     "Printed lower panel in two halves under the bridge: Thor seat, clamp posts, DIN rail walls. Option B only."),
    ("base_controller", "Base controller NUCLEO-H723ZG", 4, "base", r"NUCLEO-H723ZG", "path", "CTL-001",
     "Drive, sensors and IMU (Gate B), on cartridge ELP-R."),
    ("imu", "IMU", 4, "base", r"^IMU EV_ICM-42688-P", None, "IMU-001", "TDK EV_ICM-42688-P board on the bridge deck (Gate B)."),
    ("deck_boards", "Deck boards (5 V converter, 3.3 V regulator, CAN stack, LiDAR adapter, shield block, WAGO carriers)", 4, "base",
     r"^(5 V converter RSD-60G-5|3V3 regulator|CAN stack|LiDAR USB-UART|SH shield block|WAGO 221)", None,
     "PWR-007, PWR-032, CTL-003, NAV-003", "Boards and terminals on the two cartridges."),
    ("deck_connectors", "Deck connectors (J-PWR-L, J-RS, J-LIFT, J-FS, J-CAN1, J-IO, J-LID, J-5V, J-LDR, J-CMP)", 4, "base",
     r"^J-(PWR-L|RS|LIFT|FS|CAN1|IO|LID|5V|LDR|CMP)\b", None, "WIR-001",
     "Pluggable terminal blocks of the cartridges, the LiDAR junction and the compute feed connector J-CMP (envelope)."),
    ("lidar_plate", "LiDAR adapter plate LDR-04", 5, "base", r"^OAMR2-LDR-04", None, "OAMR2-LDR-04",
     "Steel plate of the LiDAR, screwed to the tongue of the bridge (0.7 mm higher than in rev22)."),
    ("drive_bridge", "Drive bridge ZB-01 with F-TRAC holder and brake supply", 2, "base",
     r"^(ZB-01 |F-TRAC |Mean Well SD-50B-24)", None, "ZB-01", "Bridge over the motor driver with the traction fuse holder and the brake supply (no BOM row for the brake supply yet)."),
    ("lane_parts", "Lane yokes LS-01 and riser duct RD-01", 9, "base", r"^(LS-01 |RD-01 )", None, "LS-01, RD-01",
     "Printed cable guides of the harness lanes."),
    ("wheel_brackets", "Wheel brackets WHB-01, WHB-02 and tyre guards WHB-03", 2, "base", r"^OAMR2-WHB-0[123]", None, "OAMR2-WHB-01, -02, -03",
     "Outboard and inboard brackets of the hub motors and the tyre guards."),
    ("rear_tower", "Rear tower TW-01, TW-02 and insulating plate PT-01", 3, "base", r"^(TW-0[12] |PT-01 )", None, "TW-01, TW-02, PT-01",
     "Sheet tower of the power section with its insulating plate."),
    ("rear_tower_parts", "Power and stop circuit parts in the rear tower (FB-A, F0, K1, K2, relays, terminals)", 3, "base",
     r"^(FB-A |F0 |K2 \+ K1|M link|negative stud bar|precharge|fuse holder FPG1|DIN rail TS35|end clamp|X-STOP|feed-through terminal|Kpre |KR |XM[12] |J-STOP|F-CHG )",
     None, "PWR-003, PWR-017, PWR-022, SAF-003, SAF-004",
     "Parts of the power section. The stop circuit is not approved by the electrical lead: drawn, not released for powered work."),
    ("bms", "Battery management Daly 8S", 3, "base", r"^Daly Smart BMS", None, "PWR-002", "Daly Smart 8S 100 A, upright in the right tray."),
    ("battery_cells", "Cells, 4 + 4 LF105 (envelopes)", 3, "base", r"^cell[1-4]", None, "PWR-001, PWR-023",
     "Eight cells in two trays in series (8S, 25.6 V). Envelopes, size not verified."),
    ("battery_tray", "Battery trays BT-L and BT-R", 3, "base", r"^Battery tray (left|right)", None, "BT-L, BT-R",
     "Printed trays of the two 4S groups."),
    ("panel_parts", "Panel parts (key switch, SB50, LED modules, panel connectors, label)", 1, "base",
     r"^(Key switch|Anderson SB50|3 LED RGB Module|J-FI |J-FP |J-RI |Sticker )", None, "PWR-004, PWR-019",
     "Parts in the front and rear panels that the base CAD of 6 Dec 2026 does not carry."),
    ("lift_backing_plate", "Arch backing plate MEC-022", 7, "base", r"^MEC-022 ", None, "MEC-022",
     "Backing plate under the arch top sheet; the lift base joint screws into it (4 x M8 x 25 with wedge-locking washers, 18 Nm proposed)."),
    ("lift_foot_cover", "Lift foot cover LFS-01, LFS-02, LFS-03", 7, "col", r"^LFS-0[123]\b", None, "LFS-01-A, LFS-01-B, LFS-02, LFS-03",
     "Printed cover around the lift foot; shell LFS-01-A rev B stores the 6 mm hex key of the lift base joint."),
    ("chest_cover", "Chest cover UPR-F01 with the logo", 8, "mov", r"^UPR-F01 ", None, "UPR-F01",
     "Printed chest cover on the arm post, black, with the orange logo of the Product Owner (word above the two lower screws, emblem below)."),
]
HARNESS_ID = "harness_rev23"
# placement parts of build.py that rev23 keeps (everything else in the base group is replaced by rev23 bodies)
KEEP_BASE = {"lift_base_plate"}
# parts of the lift groups that the rev23 harness replaces (the routed upper-body harness of build.py and its fittings)
SUPERSEDE_UPPER = {"dp_lift"}
# GLB nodes of the 6 Dec 2026 base CAD that rev23 replaces
HIDE_GLB = ["lidar_support", "lidar_spacer", "compute", "base_controller", "controller_plate", "electronics_bracket",
            "driver_mount", "imu"]
# registry components (model.js) whose geometry is gone in rev23; ids reused by rev23 components are replaced instead
DROP_REGISTRY = ["lidar_support", "lidar_spacer", "controller_plate", "electronics_bracket", "driver_mount"]
# the LiDAR GLB node moves to the box of the rev23 LiDAR (frames_rev23_A.json lidar_S3)
GLB_PLACE = {"lidar": "lidar_S3"}
STAGE_OFFSET = {1: [0, 0, 0.30], 2: [0, 0, -0.12], 3: [-0.25, 0, 0.30], 4: [0.10, 0, 0.42], 5: [0.18, 0, 0.36],
                7: [0, 0, 0.12], 8: [0.18, 0, 0.10], 9: [0, 0, 0.20]}
STAGE_TEXT = {
    1: "Steel deck (base R8), front, rear and side panels, four corner supports and the centre bracket, with the panel parts (key switch, SB50, LED modules).",
    2: "Two hub motor wheels with brakes on the wheel brackets WHB-01 and WHB-02 with the tyre guards WHB-03, four swivel castors, the motor driver under the drive bridge ZB-01.",
    3: "Rear tower TW-01 and TW-02 with the power and stop circuit parts (FB-A, F0, K1, K2, relays, terminals), 4 + 4 cells in two printed trays and the battery management. The stop circuit is not approved: no powered work.",
    4: "Bridge ELB-01 rev L, 135 mm clear, with the two cartridges: compute and base controller on the deck. Variant A (default): Orin on the J401 carrier on ELP-L. Option B: Thor and converter on the lower panel LWP-01 under the bridge. Never both.",
    5: "Sensors: LiDAR on the flat tongue of the bridge on its plate LDR-04, base camera, ultrasonic and ToF sensors in the panel inserts.",
}
TOUR_MAP = {"rear_plate": "rear_tower", "rz_f0": "rear_tower_parts", "rz_fbb": "rear_tower_parts", "rz_bms": "bms",
            "rz_pwr017": "rear_tower_parts", "rz_disc": "panel_parts", "tz_receiver": None, "battery_series_link": None,
            "rz_batcon": None, "side_plates": "cartridges", "bay_usbpd": "deck_boards", "bay_pwr032": "deck_boards",
            "bay_usbhub": "deck_boards", "bay_usbcan": "deck_boards", "bay_lidar_uart": "deck_boards",
            "wheel_guards": "wheel_brackets", "ch_central": HARNESS_ID, "harness_fittings": HARNESS_ID}
LABELS = {"electronics_bridge": "Bridge ELB-01 rev L", "cartridges": "Cartridges ELP-L, ELP-R",
          "compute": "Compute (A: Orin on J401; B: Thor)", "compute_converter": "DDR-240B-24 (option B)",
          "lower_panel": "Lower panel LWP-01 (option B)", "deck_boards": "Deck boards", "deck_connectors": "Deck connectors",
          "lidar_plate": "LiDAR plate LDR-04", "drive_bridge": "Drive bridge ZB-01", "lane_parts": "Lane yokes, riser duct",
          "wheel_brackets": "Wheel brackets", "rear_tower": "Rear tower", "rear_tower_parts": "Power section",
          "bms": "Battery management", "battery_cells": "Cells, 4 + 4 LF105", "battery_tray": "Battery trays",
          "panel_parts": "Panel parts", "lift_backing_plate": "Arch backing plate", "lift_foot_cover": "Lift foot cover",
          "chest_cover": "Chest cover UPR-F01", HARNESS_ID: "Harness, PRELIMINARY"}


def read_bodies(v):
    with open(os.path.join(PACK, "cad", "bodies_rev23_%s.csv" % v), encoding="utf-8") as f:
        return list(csv.DictReader(f))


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
    out.sort(key=lambda t: -len(t[0]))   # longest part number first (LWP-01-L before LWP-01)
    return out


NAME_PN = {r"^Battery tray left": "BT-L", r"^Battery tray right": "BT-R"}   # own parts named without their part number
PLATE = "#8a8f94"   # plates and profiles without a scheme rule (insulating plate PT-01, backing plate MEC-022) keep a neutral colour


def colour_of(r, rules):
    name, cls = r["name"].strip(), r["class"]
    for rx, pn in NAME_PN.items():
        if re.match(rx, name):
            name = pn + " " + name
    if cls in ("sheet", "printed", "plate_or_profile"):
        for pn, rname, srgb in rules:
            if re.match(r"(OAMR2-)?" + re.escape(pn.replace("OAMR2-", "")) + r"\b", name):
                return srgb, rname
        return (PLATE, "plate") if cls == "plate_or_profile" else (None, None)
    if re.search(r"NUCLEO|J401|IMU|RSD-60|regulator|CAN stack|USB-UART", name):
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


def bridge_mesh(lo, hi, c):
    """ELB-01 rev L from its box and the change note: deck, side legs, two front legs and the LiDAR tongue (1.2 mm sheet)."""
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
    return {"t": "mesh", "v": [R(v, 5) for v in V], "f": F, "c": c, "n": "ELB-01 rev L (built from its box)"}


# printed trays drawn as a floor and a perimeter wall (box of the body, floor thickness, wall thickness), so that the
# boards, cells and the Thor they carry stay visible; the real pockets, fences and posts are not in the pack
TRAYS = [(r"^ELP-[LR] ", 0.011, 0.002), (r"^LWP-01-[LR] ", 0.003, 0.004), (r"^Battery tray (left|right)", 0.003, 0.003)]


def tray_mesh(lo, hi, floor, wall, c, name):
    V, F = [], []
    mesh_box(V, F, lo, [hi[0], hi[1], lo[2] + floor])
    mesh_box(V, F, [lo[0], lo[1], lo[2]], [lo[0] + wall, hi[1], hi[2]])
    mesh_box(V, F, [hi[0] - wall, lo[1], lo[2]], [hi[0], hi[1], hi[2]])
    mesh_box(V, F, [lo[0], lo[1], lo[2]], [hi[0], lo[1] + wall, hi[2]])
    mesh_box(V, F, [lo[0], hi[1] - wall, lo[2]], [hi[0], hi[1], hi[2]])
    return {"t": "mesh", "v": [R(v, 5) for v in V], "f": F, "c": c, "n": (name + " (floor and walls drawn from its box)")[:80]}


def harness_prims(v):
    with open(os.path.join(PACK, "harness", "segment_boxes_ros_%s.json" % v), encoding="utf-8") as f:
        boxes = json.load(f)
    cls = {}
    with open(os.path.join(PACK, "harness", "cable_list_PRELIMINARY_%s.csv" % v), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cls[r["cable"].strip()] = r["class"].strip()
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
        cables = re.findall(r"\bC\d+[a-z]?\b", name.split(":")[-1])
        c = HARNESS["P"] if any(cls.get(k) == "P" for k in cables) else HARNESS["S"]
        out.append({"t": "tube", "pts": [[R(x) for x in a], [R(x) for x in bpt]], "r": R(d / 2, 5), "c": c, "n": name[:80]})
    return out


def build_parts():
    A, B = read_bodies("A"), read_bodies("B")
    ka, kb = {bkey(r) for r in A}, {bkey(r) for r in B}
    rules = finish_rules()
    parts, comp_parts, comp_vars = {}, {}, {}
    rows = [(r, "A") for r in A] + [(r, "B") for r in B if bkey(r) not in ka]
    merged = {}
    for r, src in rows:
        if r["class"] in ("fastener", "harness"):
            continue
        name = r["name"].strip()
        hay = name + " | " + r["assembly_path"]
        for cid, cname, stage, group, rx, merge, bom, purpose in COMPONENTS:
            if re.search(rx, name) or (merge == "path" and re.search(rx, r["assembly_path"])):
                break
        else:
            continue
        var = "AB" if (bkey(r) in ka and bkey(r) in kb) else src
        lo, hi = shift(*bbox(r), group)
        if merge == "path":
            key = (cid, var)
            m = merged.setdefault(key, {"lo": lo, "hi": hi, "group": group, "names": set()})
            m["lo"] = [min(a, b) for a, b in zip(m["lo"], lo)]
            m["hi"] = [max(a, b) for a, b in zip(m["hi"], hi)]
            m["names"].add(re.split(r" / ", r["assembly_path"].strip())[-1] if "J401" in hay else name)
            continue
        c, rule = colour_of(r, rules)
        if c is None:
            raise SystemExit("rev23.py: no finish rule for own part %r (add its part number to finish.json)" % name)
        pid = "r23_%s_%d" % (cid, int(r["index"])) if src == "A" else "r23_%s_b%d" % (cid, int(r["index"]))
        tray = [t for t in TRAYS if re.search(t[0], name)]
        if merge == "bridge":
            prim = bridge_mesh(lo, hi, c)
        elif tray:
            prim = tray_mesh(lo, hi, tray[0][1], tray[0][2], c, name)
        else:
            prim = box_prim(lo, hi, c, name)
        parts[pid] = {"group": group, "prims": [prim], "variant": var, "rule": rule, "name": name}
        comp_parts.setdefault(cid, []).append(pid)
        comp_vars.setdefault(cid, set()).add(var)
    for (cid, var), m in sorted(merged.items()):
        pid = "r23_%s_%s" % (cid, var.lower())
        label = "J401 carrier with the Orin module (one box over its bodies)" if cid == "compute" else "%s (one box over its bodies)" % cid
        parts[pid] = {"group": m["group"], "prims": [box_prim(m["lo"], m["hi"], BOARD, label)], "variant": var, "rule": "purchased",
                      "name": label}
        comp_parts.setdefault(cid, []).append(pid)
        comp_vars.setdefault(cid, set()).add(var)
    # Thor: B-only body, own box (matched by name above); harness of both variants
    for v in ("A", "B"):
        pid = "r23_harness_%s" % v.lower()
        parts[pid] = {"group": "base", "prims": harness_prims(v), "variant": v, "rule": "harness", "name": "harness " + v}
        comp_parts.setdefault(HARNESS_ID, []).append(pid)
        comp_vars.setdefault(HARNESS_ID, set()).add(v)
    return parts, comp_parts, comp_vars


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
    """cable_list_rev23.csv (PRELIMINARY, both variants, by harness.py), assembly_sequence.csv (assembly guide rev 3.0,
    31 steps) and fastener_schedule.csv (per variant) from the pack."""
    from harness import preliminary_cables
    rows = preliminary_cables(PACK)
    cols = ["cable", "variant", "status", "description", "cable_type", "od_mm", "class", "from", "to", "route_mm", "cut_mm"]
    with open(os.path.join(MODEL, "cable_list_rev23.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    for src, dst in (("assembly_sequence_31_steps.csv", "assembly_sequence.csv"), ("fastener_schedule_per_variant.csv", "fastener_schedule.csv")):
        with open(os.path.join(PACK, "assembly", src), encoding="utf-8") as f:
            data = list(csv.reader(f))
        with open(os.path.join(MODEL, dst), "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(data)
    return rows


def patch_bom_coverage(comps, gone):
    """bom_coverage.csv of build.py: a row drawn by a component that rev23 removed points to the rev23 component that carries
    its BOM id, else it is marked removed; MEC-008 (LiDAR support and spacer) is removed in rev23."""
    path = os.path.join(MODEL, "bom_coverage.csv")
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    cols = list(rows[0])
    by_bom = {}
    for c in comps:
        for b in re.split(r",\s*", c["bom"]):
            by_bom.setdefault(b, []).append(c["id"])
    changed = 0
    for r in rows:
        mc = [x.strip() for x in r["model_component"].split(",") if x.strip()]
        new = [x for x in mc if x not in gone]
        if r["id"] in by_bom:
            new = list(dict.fromkeys(new + by_bom[r["id"]]))
        if new != mc:
            changed += 1
            r["model_component"] = ", ".join(new)
            r["position_source"] = "rev23 CAD (data pack of 14 Dec 2026)" if new else r["position_source"]
            if not new:
                r["drawn"] = "n"
                r["reason_not_drawn"] = ("removed in rev23: the rev22 LiDAR support, spacer and shims; the LiDAR sits on the bridge tongue with plate LDR-04"
                                         if r["id"] == "MEC-008" else "its drawn part was replaced in rev23; no rev23 body carries this BOM row")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    return changed


def main():
    pfile, efile = os.path.join(MODEL, "placement.json"), os.path.join(MODEL, "exploded.json")
    with open(pfile, encoding="utf-8") as f:
        P = json.load(f)
    with open(efile, encoding="utf-8") as f:
        E = json.load(f)
    old = P.pop("rev23", None)
    if old:   # rerun on its own output: restore the build.py state first
        for pid in old["added_parts"]:
            P["geometry"].pop(pid, None)
        P["components"] = [c for c in P["components"] if c["id"] not in old["added_components"]]
        P["geometry"].update(old["superseded"]["geometry"])
        P["components"].extend(old["superseded"]["components"])
        P["hide_glb"] = old["superseded"]["hide_glb"]
    parts, comp_parts, comp_vars = build_parts()
    # parts of build.py that rev23 replaces
    sup_geo = {pid: e for pid, e in P["geometry"].items()
               if (e["group"] == "base" and pid not in KEEP_BASE) or pid.startswith("harness_") or pid in SUPERSEDE_UPPER}
    keep_ids = set(P["geometry"]) - set(sup_geo)
    sup_comp = [c for c in P["components"] if c.get("parts") and not (set(c["parts"]) & keep_ids)]
    for pid in sup_geo:
        del P["geometry"][pid]
    P["components"] = [c for c in P["components"] if c not in sup_comp]
    superseded = {"geometry": sup_geo, "components": sup_comp, "hide_glb": list(P.get("hide_glb", []))}
    P["hide_glb"] = sorted(set(P.get("hide_glb", [])) | set(HIDE_GLB))
    P["geometry"].update({pid: {"group": e["group"], "prims": e["prims"]} for pid, e in parts.items()})
    with open(os.path.join(PACK, "cad", "frames_rev23_A.json"), encoding="utf-8") as f:
        FA = json.load(f)
    comps, variants = [], {}
    pack_name = open(os.path.join(PACK, "SOURCE.txt"), encoding="utf-8").read().split("\n")[0].strip()
    for cid, cname, stage, group, rx, merge, bom, purpose in COMPONENTS + [(HARNESS_ID, "Harness, PRELIMINARY (rev22 cable numbers, per variant)", 9, "base", "", None, "WIR-001",
                                                                          "Loom segments of the PRELIMINARY harness of rev23, per variant; not confirmed by the electrical lead.")]:
        ps = comp_parts.get(cid, [])
        if not ps:
            raise SystemExit("rev23.py: component %s matched no rev23 body" % cid)
        vs = comp_vars[cid]
        c = {"id": cid, "name": cname, "qty": 1, "geometry": "primitive", "bom": bom, "purpose": purpose,
             "source": "Hardware rev23 issue 2 (%s): boxes of cad/bodies_rev23_A.csv and _B.csv%s" % (
                 pack_name, "; harness/segment_boxes_ros_A.json and _B.json (PRELIMINARY)" if cid == HARNESS_ID else ""),
             "class": "rev23 CAD box", "position_source": "rev23 CAD (data pack of 14 Dec 2026)",
             "link": "https://github.com/openAMRobot/openamrobot-docs/blob/main/scripts/roadmap_model/rev23/README.md",
             "parts": ps, "rev23": True}
        if cid == "electronics_bridge":
            c["source"] += "; shape built from its box and the change note dimensions (no mesh in the pack)"
        if cid == HARNESS_ID:
            c["label"] = "PRELIMINARY: rev22 cable numbers, not confirmed by the electrical lead"
        if vs == {"B"}:
            c["label"] = "Option B only (Thor, converter, lower panel); never fitted together with variant A"
        comps.append(c)
        for pid in ps:
            variants[pid] = parts[pid]["variant"]
    P["components"] = [c for c in P["components"] if c["id"] not in {k["id"] for k in comps}] + comps
    lid = FA[GLB_PLACE["lidar"]]
    P["glb_place"] = {"lidar": {"centre": [R(v) for v in lid["centre"]], "min_z": R(lid["bbox_min"][2]),
                                "source": "frames_rev23_A.json lidar_S3 (0.7 mm higher than rev22, same x and y)"}}
    P["variants"] = {"default": "A", "parts": variants,
                     "labels": {"A": "Variant A (standard): Orin on the J401 carrier on cartridge ELP-L",
                                "B": "Option B: Jetson AGX Thor Developer Kit with DDR-240B-24 on the lower panel LWP-01"},
                     "rule": "never both: a part of A only is hidden in B and the reverse"}
    P["registry_patch"] = {"drop": DROP_REGISTRY, "replace": sorted({c["id"] for c in comps} & {"compute", "base_controller", "imu", "battery_cells", "battery_tray"}),
                           "about": "rev23: registry components of model.js dropped (their geometry is gone) or replaced by the rev23 component of the same id"}
    P["logo"] = logo()
    P["logo"]["part"] = comp_parts["chest_cover"][0]
    P["rev23"] = {"pack": pack_name, "added_parts": sorted(parts), "added_components": [c["id"] for c in comps],
                  "superseded": superseded}
    P["meta"] = {k: v for k, v in P["meta"].items() if k not in DROP_REGISTRY}
    with open(pfile, "w", encoding="utf-8") as f:
        json.dump(P, f, separators=(",", ":"))
    # exploded.json
    gone = {c["id"] for c in sup_comp} | set(DROP_REGISTRY)
    gone -= {c["id"] for c in comps}
    for cid in gone:
        E["components"].pop(cid, None)
        E["labels"].pop(cid, None)
    for cid, cname, stage, group, *_ in COMPONENTS + [(HARNESS_ID, "Harness, PRELIMINARY", 9, "base")]:
        off = STAGE_OFFSET.get(stage, [0, 0, 0.2])
        ent = {"stage": stage, "offsets": {pid: off for pid in comp_parts[cid]}}
        if group == "base" and stage != 9:
            ent["open"] = {pid: [0, 0, 0.1] for pid in comp_parts[cid]}
        E["components"][cid] = ent
        E["labels"][cid] = LABELS.get(cid) or E["labels"].get(cid) or cname
    for n, t in STAGE_TEXT.items():
        E["stages"][n - 1]["text"] = t
    for k in E["tour"]["keys"]:
        if "hide" in k:
            k["hide"] = list(dict.fromkeys(TOUR_MAP.get(h, h) for h in k["hide"] if TOUR_MAP.get(h, h)))
        for w in ("labels", "focus"):   # tour keys of the build.py layout point at the rev23 component that replaces the part
            if w in k:
                k[w] = list(dict.fromkeys(TOUR_MAP.get(h, h) for h in k[w] if TOUR_MAP.get(h, h)))
        if isinstance(k.get("frame"), list):
            k["frame"] = list(dict.fromkeys(TOUR_MAP.get(h, h) for h in k["frame"] if TOUR_MAP.get(h, h)))
    E["views"]["open_base"]["frame"] = [x for x in E["views"]["open_base"]["frame"] if x not in gone]
    E["generated"] = sorted((set(E.get("generated", [])) - gone) | {c["id"] for c in comps})
    with open(efile, "w", encoding="utf-8") as f:
        json.dump(E, f, indent=1, ensure_ascii=False)
        f.write("\n")
    write_lists()
    nbom = patch_bom_coverage(comps, gone | {c["id"] for c in sup_comp} - {c["id"] for c in comps})
    summary = {"pack": pack_name, "components": {c["id"]: {"parts": len(c["parts"]), "variants": sorted(comp_vars[c["id"]])} for c in comps},
               "superseded_parts": sorted(sup_geo), "superseded_components": sorted(c["id"] for c in sup_comp),
               "hidden_glb": P["hide_glb"], "dropped_registry": DROP_REGISTRY,
               "bom_rows_repointed": nbom, "a_only": sorted(p for p, v in variants.items() if v == "A"), "b_only": sorted(p for p, v in variants.items() if v == "B")}
    with open(os.path.join(MODEL, "rev23_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1)
        f.write("\n")
    print("rev23: %d parts, %d components, %d superseded parts, A only %d, B only %d" % (
        len(parts), len(comps), len(sup_geo), len(summary["a_only"]), len(summary["b_only"])))


def mass():
    """model/rev23_mass.json: platform mass per compute variant (mass_ledger.yaml rev23 block over mass_summary.json)."""
    import yaml
    led = yaml.safe_load(open(os.path.join(HERE, "mass_ledger.yaml"), encoding="utf-8"))["rev23"]
    base = json.load(open(os.path.join(HERE, "mass_summary.json"), encoding="utf-8"))["totals"]["L1000"]["mass_kg"]
    out = {"method": "mass_summary.json total (8 Dec 2026 ledger, every part once, supplier masses kept) plus the rev23 change lines of "
                     "mass_ledger.yaml (BOM rev 3.0 sheet and printed masses added, deleted parts removed at their ledger value). "
                     "Design values, nothing weighed.", "ledger_total_kg": base, "variants": {}}
    for v in ("A", "B"):
        lines = [l for l in led if v in l["variant"]]
        delta = sum((1 if l["change"] == "add" else -1) * l["kg"] * l["qty"] for l in lines if l["kg"] is not None)
        out["variants"][v] = {"total_kg": round(base + delta, 2), "change_kg": round(delta, 3),
                              "missing": [l["pn"] + ": " + l["src"] for l in lines if l["kg"] is None],
                              "lines": [{k: l[k] for k in ("pn", "kg", "qty", "change", "src")} for l in lines]}
    with open(os.path.join(MODEL, "rev23_mass.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print("rev23 mass: A %.2f kg, B %.2f kg (B without the Thor)" % (out["variants"]["A"]["total_kg"], out["variants"]["B"]["total_kg"]))


if __name__ == "__main__":
    import sys
    mass() if "--mass" in sys.argv else main()
