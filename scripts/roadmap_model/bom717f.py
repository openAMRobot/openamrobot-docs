#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Import the Hardware BOM tab of BOM 7.17-F (3 Dec 2026, Options A and B) into hardware.html.

BOM 7.17-F is a design issue, not a final BOM: no harness cut, power-on or motion release. One robot is the common
platform plus Option A or Option B; the workbook gives a complete quantity column for each option (never summed).
The page shows Option A (the depicted robot) and keeps Option B (the existing lab robot, M1-Legacy bench path) in its
own section. The workbook is not in the repository (internal plan-set file); pass its path.

The workbook is not read again when an owner decision changes a row: rev46_pages.py calls override_texts(), which writes the
texts of PAGE_OVERRIDE and HISTORY_OVERRIDE into the records and the tables of the page.

What is written (idempotent, a second run changes nothing):
  PARTS    one record per BOM row: ID, Subsystem, Component / assembly, Model / order code, Variant, Qty (Option A, a
           number or empty), Qty A, Qty B, Unit, Scope, Selection status (the engineering disposition), Release boundary.
           No price, seller, stock, quote, order, owner name, source-record or supplier-link field is imported.
  BLOCK    row to block map of the Option A rows fitted on the robot; BMETA, EDGES and the connection diagram (nodes
           per block, edges per the 7.17-F drawings sheets 01, 03 and 04: interface level, not a conductor list).
  tables   the per-block tables, the full Option A list, the off-robot rows, the Option B section and the rows the
           workbook lists as not fitted (tab "History - not to buy").

Checks (the import stops on any of them): the tab has the expected header; IDs match ID_RE and are unique; Variant is
one of VARIANTS; Qty A and Qty B are a number, empty or TBD; no forbidden text (price, seller, e-mail, first name,
stock or quote note) is left in a record after cleaning. The report lists added, changed and removed records against
the records on the page before the import.
Usage: python3 scripts/roadmap_model/bom717f.py <BOM 7.17-F.xlsx> [docs/assets/roadmap/hardware.html]
"""
import html as H
import json
import re
import sys

from bom714 import obj_span
from bom715 import STOCK_RX, private_names, public, script_json

ISSUE = "7.17-F"
ISSUE_DATE = "3 Dec 2026"
SHEET, HISTORY_SHEET = "Hardware BOM", "History - not to buy"
HEAD = ("BOM ID", "Variant", "Group", "Component / allocation", "Part number / functional configuration", "Qty A", "Qty B",
        "Unit", "Use / installation scope", "Engineering disposition", "Connection / release boundary")
VARIANTS = ("Shared", "A only", "Recheck on B", "B only")
# DRV-001, F-ARM-L, CTL-017-BRIDGE, PWR-015A, F0-SPARE, C1-FB, SB50-MATE, E-FUSEH-A/B
ID_RE = re.compile(r"^[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+(?:/[A-Z])?$")
QTY_RE = re.compile(r"^(?:\d+(?:\.\d+)?|TBD|)$")


class BomError(ValueError):
    pass


# ---------------------------------------------------------------- public text
# Purchasing notes are not published (owner decision of 10 Nov 2026, and the public text rules of the 7 Dec 2026 refresh).
PURCHASE_RX = re.compile(
    r"(?i)\b(?:no repeat PO|project order of|order line|RFQ|quot(?:e|es|ed|ation)\b|do not order|no duplicate|"
    r"active order|no order\b|regulator order|purchase\b|price|legacy stock|delivery date|availability)")
DISPOSITION = {"Selected for procurement": "Selected", "Wait for order code": "Order code open",
               "Included; no separate order": "Included in another line"}
SCOPE = {"Spare stock": "Spare, not installed", "Separate purchase": "Onboard", "": "Onboard"}
OFF_ROBOT = ("Capture station", "Validation fixture", "Commissioning tools", "Bench only", "Offboard dock", "Bench / tooling",
             "Offboard charger", "Workshop tooling", "Conditional station", "Development", "Spare, not installed",
             "Lift fallback only", "B planning allocation")
FORBIDDEN = re.compile(
    r"[€$£]\s?\d|\b(?:USD|EUR|GBP)\b|[\w.+-]+@[\w-]+\.\w|—|"
    r"\b(?:Digi-?Key|Mouser|Farnell|Conrad|Reichelt|AliExpress|Amazon)\b")


def public717(t):
    """Workbook text for the public page: no purchasing, stock, price, seller or first-name content, no em dash."""
    t = (t or "").replace("—", "-").replace("’", "'").replace(" ", " ")
    t = re.sub(r"(?i),?\s*out of stock\b", "", t)
    t = re.sub(r"(?i)\s+before (?:any )?order\b", "", t)
    t = re.sub(r"(?i);?\s*price on req\w*\.?", "", t)
    t = re.sub(r"(?i),?\s*any bench stock separate", "", t)
    t = re.sub(r"(?i)\bspare stock\b", "Spare", t)
    t = re.sub(r"(?i)\s*exact order suffix TBD", " exact suffix TBD", t)
    keep = [c for c in re.split(r"(?<=[.;])\s+", t) if c.strip() and not PURCHASE_RX.search(c) and not STOCK_RX.search(c)]
    t = public(" ".join(keep))
    t = t.replace("the mechanical owner/the project lead", "the mechanical owner and the project lead")
    t = re.sub(r"\b(released|pending) the mechanical owner (drawing|CAD)", r"\1 mechanical \2", t)
    t = re.sub(r"(^|[.;] )the (project lead|mechanical owner|electrical and firmware lead)\b", lambda m: m.group(1) + "The " + m.group(2), t)
    return re.sub(r"\s{2,}", " ", t).strip(" ;,")


def check_rows(head, rows):
    """BOM records {ID: {column: text}} from the header and data rows of the Hardware BOM tab; BomError on a bad tab."""
    head = [re.sub(r"[¹²³*]+$", "", str(h or "")).strip() for h in head]
    missing = [f for f in HEAD if f not in head]
    if missing:
        raise BomError("header lacks %s" % ", ".join(missing))
    out, errs = {}, []
    for r in rows:
        if not r or r[0] is None or str(r[0]).strip() == "":
            continue
        k = str(r[0]).strip()
        if not ID_RE.match(k):
            errs.append("%s: not a BOM ID" % k)
            continue
        if k in out:
            errs.append("%s: duplicate ID" % k)
            continue
        row = {h: ("" if v is None else str(v).strip()) for h, v in zip(head, r)}
        if row["Variant"] not in VARIANTS:
            errs.append("%s: unknown Variant %.30r" % (k, row["Variant"]))
        for q in ("Qty A", "Qty B"):
            if not QTY_RE.match(row[q]):
                errs.append("%s: %s is not a number or TBD: %.40r" % (k, q, row[q]))
        out[k] = row
    if errs:
        raise BomError("; ".join(errs))
    return out


def read_bom(path):
    import openpyxl   # only the import needs it (tests use check_rows)
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    rows = list(wb[SHEET].iter_rows(values_only=True))
    hi = next(i for i, r in enumerate(rows) if r and r[0] == "BOM ID")
    bom = check_rows(rows[hi], rows[hi + 1:])
    hist = []
    if HISTORY_SHEET in wb.sheetnames:
        hr = list(wb[HISTORY_SHEET].iter_rows(values_only=True))
        hi = next(i for i, r in enumerate(hr) if r and r[0] == "ID")
        for r in hr[hi + 1:]:
            if r and r[0]:
                k = str(r[0]).strip()
                hist.append({"ID": k, "Item": public717(str(r[1] or "")), "Disposition": HISTORY_OVERRIDE.get(k, public717(str(r[3] or "")))})
    return bom, hist


# Page corrections of BOM row text that a later explicit owner decision supersedes; each is listed in conflicts.yaml.
PAGE_OVERRIDE = {
    "UI-001": {"Release boundary": "Confirm USB-C Power Delivery charging from PWR-008 on F-PANEL. Mount: see UI-002."},
    "UI-002": {"Model / order code": "Fixed portrait mount for the ZX80 (149.8 mm wide x 234 mm tall), 10 mm above the head light, as in the "
                                     "decisions register (OPERATOR-PANEL, 2 Nov 2026). The BOM 7.17-F row text still describes the "
                                     "superseded rotatable mount of 1 Nov 2026; conflict listed, the project lead confirms.",
               "Release boundary": "Confirm exact ZX80 retention and the position above the head light."},
    "ARM-011": {"Model / order code": "Supplied mount holds the ZED Mini at its ends; Botshare pitch bracket on the profile top pivots on "
                                      "the lens line; pitch 15 to 35 degrees down in 5 degree steps, baseline 30 degrees down (hp30). Lens "
                                      "60 mm ahead of the arm mount point (owner decision of 8 Nov 2026); the BOM 7.17-F row text still "
                                      "gives an older, superseded lens position."},
    # CAN boards: decided by the electrical lead, approved by the owner (27 Dec 2026)
    "CTL-003": {"Model / order code": "KAmod CAN TJA1051 (KamamiLabs), not isolated. CAN1 → ZLAC node 0x01; 500 kbit/s proposed. Decided by the "
                                      "electrical lead, approved by the owner (27 Dec 2026); the board named in BOM 7.17-F is superseded."},
    "CTL-015": {"Model / order code": "Base end of CAN3: KAmod CAN TJA1051 (KamamiLabs); proposed 500 kbit/s / remote node 0x10. Decided by the "
                                      "electrical lead, approved by the owner (27 Dec 2026); the board family named in BOM 7.17-F is superseded."},
    "CTL-017-CAN": {"Model / order code": "KAmod CAN TJA1051 (KamamiLabs), lift end of CAN3; shared with either drivetrain. Decided by the "
                                          "electrical lead, approved by the owner (27 Dec 2026); the board named in BOM 7.17-F is superseded."},
    # compute wording: module and carrier SKU to be confirmed (conflicts.yaml, compute carrier)
    "CMP-007": {"Model / order code": "Wi-Fi kit compatible with the J401 carrier, or external access point"},
    # charging: owner ruling of 27 Dec 2026
    # charger voltage: input of the electrical lead of 24 Dec 2026
    "PWR-005": {"Model / order code": "Daly charger, 27.6 V / 20 A, through rear SB50 and F-CHG. Voltage: input of the electrical lead of 24 Dec 2026 "
                                      "(openamr-platform-hw, 12_Electrical_drafts/Battery_pack_BMS_and_charger_specification_rev4.6.md); "
                                      "the voltage named in BOM 7.17-F is superseded.",
                "Release boundary": "Label: Switch the robot off before charging. Manual charging only; there is no wireless charging now or later (owner ruling of 27 Dec 2026)."},
    "B-PWR": {"Release boundary": "29.2 V pack > 28.8 V published limit. Bound deceleration voltage, BMS isolation and current sink path. Charger "
                                  "voltage 27.6 V, see PWR-005; the charger profile named in BOM 7.17-F is superseded. Re-evaluate combined precharge."},
    "MEC-006": {"Release boundary": "All electronics remain inside the mobile platform. The lift carriage carries the arms and head "
                                    "camera. Position of the second stop button: open (BOM 7.17-F row SAF-001 and drawings sheet 01); "
                                    "the row text still names an older, superseded position."},
    "DOC-001": {"Release boundary": "2.0 positioning demonstration only: docked means accepted pose and stability within approved "
                                    "docking tolerances, not charge confirmation. There is no wireless charging now or later (owner ruling of 27 Dec 2026)."},
    "DOC-002": {"Release boundary": "2.0 positioning demonstration only: docked means accepted pose and stability within approved "
                                    "docking tolerances, not charge confirmation. There is no wireless charging now or later (owner ruling of 27 Dec 2026)."},
}


# Rows of the history tab: the disposition on this page where a later owner ruling is stronger than "next cycle".
SUPERSEDED = "Superseded: no wireless charging now or later (owner ruling of 27 Dec 2026)"
RELAY = ("Not fitted in BOM 7.17-F. The wire list of hardware rev 4.6 issue 8 holds no charge relay (KCHG), "
         "no start line and no fault line; none was created. Receiver not fitted (wireless charging removed, owner ruling of 27 Dec 2026)")
HISTORY_OVERRIDE = {"WCH-001": SUPERSEDED, "WCH-002": SUPERSEDED, "WCH-003": SUPERSEDED, "WCH-004": RELAY, "WCH-005": RELAY,
                    "WCH-006": SUPERSEDED, "WCH-007": SUPERSEDED}


def record(k, row):
    """The public page record of one BOM row."""
    qa, qb = row["Qty A"], row["Qty B"]
    scope = SCOPE.get(row["Use / installation scope"], row["Use / installation scope"])
    rec = {"ID": k, "Subsystem": public717(row["Group"]), "Component / assembly": public717(row["Component / allocation"]),
           "Model / order code": public717(row["Part number / functional configuration"]), "Variant": row["Variant"],
           "Qty": qa if re.fullmatch(r"\d+(?:\.\d+)?", qa) else "", "Qty A": qa or "not stated", "Qty B": qb or "not stated",
           "Unit": public717(row["Unit"]), "Scope": scope,
           "Selection status": DISPOSITION.get(row["Engineering disposition"], public717(row["Engineering disposition"])),
           "Release boundary": public717(row["Connection / release boundary"])}
    rec.update(PAGE_OVERRIDE.get(k, {}))
    bad = {f: v for f, v in rec.items() if FORBIDDEN.search(v) or private_names.hits(v, required=True) or (f != "Scope" and STOCK_RX.search(v))}
    if bad:
        raise BomError("%s: text not fit for publication after cleaning, fields %s, strings %s of the private list"
                       % (k, sorted(bad), sorted({i for v in bad.values() for i in private_names.hits(v, required=True)}) or "none"))
    return rec


def merge(old, bom):
    """New PARTS from the workbook and the report {added, changed, removed} against the records on the page."""
    parts = {k: record(k, row) for k, row in bom.items()}
    rep = {"added": sorted(k for k in parts if k not in old), "removed": sorted(k for k in old if k not in parts),
           "changed": sorted(k for k in parts if k in old and old[k] != parts[k]), "overridden": sorted(k for k in PAGE_OVERRIDE if k in parts)}
    return parts, rep


# ---------------------------------------------------------------- Option A blocks and the connection diagram
def on_robot_a(p):
    return p["Variant"] != "B only" and p["Qty A"] != "0" and p["Scope"] not in OFF_ROBOT


BLOCKS = [  # (id, name, status class, column of the diagram)
    ("charging", "Charging", "st-doc", 0), ("drive", "Drive (Option A)", "st-doc", 0), ("controller", "Base controller", "st-rev", 0),
    ("power", "Power", "st-doc", 1), ("sensors", "Sensors", "st-mun", 1),
    ("safety", "Stop chain", "st-doc", 2), ("compute", "Compute", "st-doc", 2),
    ("upper", "Upper body", "st-mat", 3)]
STATUS = {"st-mat": ("MERGED AND TESTED", "#1a7f37", "ic-mat"), "st-mun": ("MERGED UNTESTED", "#00707a", "ic-mun"),
          "st-rev": ("IN REVIEW", "#1f5fbf", "ic-rev"), "st-prog": ("IN PROGRESS", "#a64d00", "ic-prog"),
          "st-doc": ("DOCUMENTED ONLY", "#5b6770", "ic-doc"), "st-not": ("NOT STARTED", "#26323a", "ic-not"),
          "st-blk": ("BLOCKED", "#c0262d", "ic-blk")}
BLOCK_ROWS = {
    "charging": ["PWR-005", "SB50-MATE", "PWR-019", "PWR-022", "F-CHG-H"],
    "drive": ["DRV-001", "DRV-002", "DRV-003", "SAF-007", "F-TRAC", "MEC-015", "MEC-002", "MEC-016"],
    "controller": ["CTL-001", "CTL-003", "CTL-009", "WIR-002", "CTL-015", "CTL-016", "IMU-001", "CTL-012", "HOST-ETH"],
    "power": ["PWR-001", "PWR-002", "PWR-003", "PWR-004", "PWR-017", "PWR-018", "FB-A", "FB-B", "F-J401", "F-ARM-L", "F-ARM-R",
              "F-LIFT", "F-5V", "F-PANEL", "F-HUB", "F-FAN", "PWR-007"],
    "sensors": ["NAV-001", "NAV-003", "CAM-001", "CAM-002", "SNS-001", "SNS-002", "SNS-003", "PWR-032", "PWR-032-PCB", "PWR-032-CIN",
                "PWR-032-COUT", "MEC-008", "MEC-009", "MEC-010", "MEC-011"],
    "safety": ["SAF-001", "SAF-005", "KR-RESET", "KR-SOCKET", "SAF-003", "SAF-006", "SAF-004", "SAF-004A", "PWR-014", "PWR-015",
               "PWR-015A", "F-SAFE", "C1-FB", "E-FUSEH-A/B"],
    "compute": ["CMP-001", "CMP-002", "CMP-003", "CMP-005", "CMP-006", "CMP-007", "CMP-009", "UI-001", "UI-002", "UI-003", "PWR-008",
                "MEC-012"],
    "upper": ["MEC-018", "MEC-019", "MEC-022", "LFT-008", "MEC-003", "MEC-004", "CTL-017", "CTL-017-BRIDGE", "CTL-017-CAN", "ARM-001",
              "ARM-003", "ARM-004", "ARM-005", "ARM-006", "ARM-009", "ARM-010", "ARM-011", "AUX-001", "AUX-002", "AUX-003"]}
DIAGRAM_OFF_ROBOT = ("PWR-005",)   # the offboard charger is drawn in the charging block as the source of the charge path
# The page holds newer notes for six blocks (BMETA) and newer labels for six edges (EDGES) than this script (owner decisions of
# 7 Dec 2026, snapshots of 8 and 14 Dec 2026). Take them over from the page before the workbook is imported again.
BMETA = {
    "power": {"name": "Power", "delivery": "DOCUMENTED ONLY",
              "note": "BOM 7.17-F and its drawings sheet 01, a design issue: no harness cut, power-on or motion release. One battery bus at 22.4 to 29.2 V (8S LiFePO4, 25.6 V nominal) feeds the compute, both arms, the lift power stage, the 5 V supply, the panel, the hub and the fan through the fuse block FB-A. There is no regulated 24 V rail and no 24 V converter. Open: pack, fuse and cable coordination at F0, the second fuse block FB-B and its protection (hold point 2)."},
    "safety": {"name": "Stop chain", "delivery": "DOCUMENTED ONLY",
               "note": "Hardwired traction stop per the 7.17-F drawings sheets 01 and 04, under correction: two emergency-stop buttons with two normally closed contacts each, two normally open relays K1 and K2 in series, a precharge relay Kpre that bypasses K2 only, and a RESET repeater relay KR. Coil control is hardwired, without the microcontroller. There is no approved start, latch, stop and release sequence yet (hold point 1). K1 and K2 are candidate parts on hold. No performance level or category is claimed."},
    "drive": {"name": "Drive (Option A)", "delivery": "DOCUMENTED ONLY",
              "note": "Two ZLTECH hub motors on one ZLAC8015D driver over CANopen on CAN1. Firmware: open pull requests in openamr-platform-fw (85 to 89) and the branch fw6/integration-ab, not on main; host tests and image builds pass in CI, which is development evidence only. The brake outputs of the driver are not wired: pinout and voltage await the supplier (hold point 5). Nothing here is proven on a moving 2.0 robot."},
    "controller": {"name": "Base controller", "delivery": "IN REVIEW",
                   "note": "STM32H723ZG on NUCLEO-H723ZG for both drive options. On main of openamr-platform-fw: the generated board project (build passes in CI) and no application firmware. The application firmware is on open pull requests and on the branch fw6/integration-ab. CAN2 to the BMS and the bus-voltage monitor are not fitted in this cycle."},
    "sensors": {"name": "Sensors", "delivery": "MERGED UNTESTED",
                "note": "Delivery status as audited on 9 Nov 2026 (frames in the URDF on main, simulated sensors only); not re-audited for this snapshot. BOM 7.17-F changes the ultrasonic rangers to four MB1240 on a dedicated 3.3 V regulator."},
    "compute": {"name": "Compute", "delivery": "DOCUMENTED ONLY",
                "note": "Jetson Orin NX 8 GB, fed directly from the battery bus through F-J401 10 A. System image not pinned (audit of 9 Nov 2026, not re-audited for this snapshot)."},
    "upper": {"name": "Upper body", "delivery": "MERGED AND TESTED",
              "note": "Delivery status of the combined model as audited on 9 Nov 2026 (simulation only); not re-audited for this snapshot. BOM 7.17-F: the inductive lift stop sensors and the flag rod are not fitted; how the lift finds its reference is open (the two Hall inputs of the column are on hold until the supplier confirms them). The lift controller CTL-017 firmware is on an open pull request (openamr-upperbody-fw 21, everything except lift motion). The lift supply voltage is unconfirmed by the electrical owner."},
    "charging": {"name": "Charging", "delivery": "DOCUMENTED ONLY",
                 "note": "Manual charging only, through the rear SB50 connector with the offboard charger, main disconnect off. WARNING: the charge inlet and breaker -Q17 can be live with key switch -QS1 off. The cables that stay live also with fuse F0 out are listed on the page Electronics and wiring. There is no wireless charging now or later (owner ruling of 27 Dec 2026). Open: the charge tap and backfeed review (hold point 4)."},
}


def note_html(note):
    """The note of a block as HTML. The page Electronics and wiring becomes a link; the data of the diagram (BMETA) keeps plain text."""
    return H.escape(note).replace("the page Electronics and wiring", 'the page <a href="../../reference/openamrobot-2/electronics-and-wiring/">Electronics and wiring</a>')


EDGE_COLOUR = {"battery": "#ad531c", "actuator": "#cf2525", "5V": "#16884d", "charge": "#a63bab", "safety": "#ae164d",
               "CAN1": "#126eb4", "CAN3": "#0b6f8b", "CANFD": "#0b8f9b", "USB3": "#3158ca", "USB2": "#6577ad",
               "Ethernet": "#168372", "SPI": "#59610c", "GPIO": "#75495c", "UART": "#5d6b2f"}
LAYER_LABEL = {"battery": "battery bus", "actuator": "traction (SAFE bus)", "5V": "5 V and 3.3 V", "charge": "charge",
               "safety": "stop chain"}
EDGES = [  # (a, b, layer, label): 7.17-F drawings sheet 01 (power), sheet 04 (stop chain, interfaces), sheet 03 (buses)
    ("PWR-001", "PWR-003", "battery", "battery + to F0, 110 A Class T (candidate, on hold)"),
    ("PWR-003", "PWR-004", "battery", "F0 to the lockable disconnect QS1"),
    ("PWR-004", "FB-A", "battery", "QS1 to the battery bus, 22.4 to 29.2 V"),
    ("PWR-002", "PWR-017", "battery", "protected BAT- to the negative bus, no chassis return"),
    ("FB-A", "F-J401", "battery", "battery bus"), ("F-J401", "CMP-002", "battery", "10 A, direct supply of the compute"),
    ("FB-A", "F-ARM-L", "battery", "battery bus"), ("F-ARM-L", "ARM-001", "battery", "30 A, left arm; not switched by the stop"),
    ("FB-A", "F-ARM-R", "battery", "battery bus"), ("F-ARM-R", "ARM-001", "battery", "30 A, right arm; not switched by the stop"),
    ("FB-A", "F-LIFT", "battery", "battery bus"), ("F-LIFT", "CTL-017-BRIDGE", "battery", "15 A, lift power stage; supply voltage unconfirmed"),
    ("CTL-017-BRIDGE", "MEC-018", "battery", "motor A/B to the lift column"),
    ("FB-A", "F-5V", "battery", "battery bus"), ("F-5V", "PWR-007", "battery", "5 A, input of the 5 V supply"),
    ("FB-A", "F-PANEL", "battery", "battery bus"), ("F-PANEL", "PWR-008", "battery", "3 A, USB-PD module of the tablet"),
    ("PWR-008", "UI-001", "battery", "USB-C Power Delivery"), ("F-PANEL", "AUX-001", "battery", "head light, low-side switched (AUX-002)"),
    ("FB-A", "F-HUB", "battery", "battery bus"), ("F-HUB", "CMP-009", "battery", "3 A, externally powered USB hub"),
    ("FB-A", "F-FAN", "battery", "battery bus"), ("F-FAN", "CMP-006", "battery", "2 A, chassis fan"),
    ("FB-A", "SAF-003", "actuator", "K1, node M, K2 in series (candidate relays, on hold)"),
    ("SAF-003", "FB-B", "actuator", "SAFE bus after K2: traction only"),
    ("FB-B", "F-TRAC", "actuator", "SAFE bus"), ("F-TRAC", "DRV-002", "actuator", "40 A, traction driver"),
    ("DRV-002", "DRV-001", "actuator", "motor phases; encoders back to the driver"),
    ("DRV-002", "SAF-007", "actuator", "driver brake outputs: pinout and voltage pending, not wired"),
    ("SAF-003", "PWR-015", "actuator", "precharge branch from node M"), ("PWR-015", "PWR-014", "actuator", "2 A time-delay fuse"),
    ("PWR-014", "SAF-004", "actuator", "22 ohm, 100 W"), ("SAF-004", "FB-B", "actuator", "Kpre bypasses K2 only"),
    ("FB-A", "F-SAFE", "safety", "channel A feed, 2 A inline"), ("F-SAFE", "SAF-001", "safety", "channel A through one contact of each button"),
    ("SAF-003", "C1-FB", "safety", "channel B feed from node M, 2 A"), ("C1-FB", "SAF-001", "safety", "channel B through the other contact of each button"),
    ("SAF-001", "SAF-003", "safety", "either button drops K1, K2 and Kpre"),
    ("SAF-005", "KR-RESET", "safety", "RESET contact 1 drives the repeater relay KR"),
    ("KR-RESET", "SAF-003", "safety", "KR contacts in the K1 and K2 coil paths"),
    ("KR-RESET", "SAF-004", "safety", "KR contact in the Kpre coil path"),
    ("SAF-006", "SAF-003", "safety", "auxiliary contacts of K1 and K2: hold and sequence, no weld detection"),
    ("SAF-005", "CTL-001", "GPIO", "RESET contact 2: 5 s reboot timing input, pin not assigned"),
    ("PWR-005", "SB50-MATE", "charge", "offboard charger 27.6 V, 20 A (battery specification of hardware rev 4.6)"), ("SB50-MATE", "PWR-019", "charge", "rear SB50 inlet"),
    ("PWR-019", "PWR-022", "charge", "charge branch, 30 A fuse"),
    ("PWR-022", "PWR-003", "charge", "lands on the load side of F0, before QS1; backfeed review open"),
    ("PWR-007", "CTL-001", "5V", "5 V to the NUCLEO-H723ZG"), ("PWR-007", "IMU-001", "5V", "5 V to the IMU board"),
    ("PWR-007", "SNS-001", "5V", "5 V to the two TF-Luna"), ("PWR-007", "NAV-003", "5V", "5 V to the LiDAR"),
    ("PWR-007", "CTL-017", "5V", "5 V to the lift controller logic"), ("PWR-007", "PWR-032", "5V", "input of the 3.3 V regulator"),
    ("PWR-032", "SNS-002", "5V", "dedicated 3.3 V for the four MB1240"),
    ("CTL-001", "CTL-003", "CAN1", "FDCAN1 to the transceiver, 500 kbit/s"), ("CTL-003", "DRV-002", "CAN1", "CANopen, node 0x01 (Option A only)"),
    ("CTL-001", "CTL-015", "CAN3", "FDCAN3 to the transceiver, 500 kbit/s"), ("CTL-015", "CTL-017-CAN", "CAN3", "CAN3 through the lift cable route"),
    ("CTL-017-CAN", "CTL-017", "CAN3", "CANopen, node 0x10"),
    ("MEC-018", "CTL-017", "GPIO", "two Hall signals: not wired until the supplier confirms them"),
    ("CTL-001", "IMU-001", "SPI", "SPI4, mode 0"), ("SNS-002", "CTL-001", "UART", "four serial outputs, 9600 8N1, one trigger each"),
    ("SNS-001", "CTL-001", "UART", "two UARTs, 115200 8N1"),
    # owner ruling of 27 Dec 2026: Ethernet; superseded for the hardware, record of 8 Dec 2026: the USART3 serial port of the firmware under review
    ("CTL-001", "CMP-002", "Ethernet", "cable C106, micro-ROS over UDP (HOST-ETH): not implemented yet; the board serial port of the firmware under review is superseded for the hardware"),
    ("NAV-001", "NAV-003", "UART", "LiDAR serial, 1 Mbaud"), ("NAV-003", "CMP-002", "USB2", "USB to UART adapter"),
    ("CAM-001", "CMP-002", "USB3", "base camera"), ("ARM-003", "CMP-002", "USB3", "head camera"),
    ("CMP-009", "CMP-002", "USB3", "hub data uplink"), ("ARM-004", "CMP-009", "USB3", "two wrist cameras"),
    ("ARM-006", "CMP-009", "USB2", "two USB to CAN-FD adapters"), ("ARM-006", "ARM-001", "CANFD", "one CAN-FD bus per arm"),
]
W_COL, X_COL, NODE_H, PITCH, HEAD_H = 470, (30, 560, 1090, 1620), 34, 44, 62


def layout(blk_rows):
    """Block rectangles and node positions of the diagram: {block: (x, y, w, h)}, {id: (x, y, col)}, total height."""
    y = {0: 70, 1: 70, 2: 70, 3: 70}
    rect, pos = {}, {}
    for bid, _name, _st, col in BLOCKS:
        rows = blk_rows[bid]
        h = HEAD_H + PITCH * len(rows) + 8
        rect[bid] = (X_COL[col], y[col], W_COL, h)
        for i, k in enumerate(rows):
            pos[k] = (X_COL[col] + 14, y[col] + HEAD_H + PITCH * i, col)
        y[col] += h + 28
    return rect, pos, max(y.values()) + 2


def diagram(parts, blk_rows):
    """The connection diagram (svg element) of the Option A rows, and its height."""
    e = H.escape
    rect, pos, height = layout(blk_rows)
    o = ['<svg id="hwsvg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2120 %d" role="img" aria-label="Hardware connection '
         'diagram of Option A, eight blocks, BOM 7.17-F"><rect x="0" y="0" width="2120" height="%d" fill="#f8fafc"/>'
         '<text x="30" y="40" class="ttl">OpenAMRobot 2.0 hardware, Option A · BOM 7.17-F and its drawings (design issue, not '
         'final) · interface level, not a pin-released schematic</text>' % (height, height)]
    for bid, name, st, _col in BLOCKS:
        x, y, w, h = rect[bid]
        label, colour, icon = STATUS[st]
        o.append('<g class="blk" id="blk-%s" data-st="%s"><rect x="%d" y="%d" width="%d" height="%d" rx="10" class="blkbg"/>'
                 '<text x="%d" y="%d" class="bt">%s</text><rect x="%d" y="%d" width="9" height="%d" rx="2" fill="%s"/>'
                 '<use href="#%s" x="%d" y="%d" width="18" height="18" style="color:%s"/><text x="%d" y="%d" class="bs %s">'
                 '%s · physical: none recorded</text></g>'
                 % (bid, st, x, y, w, h, x + 14, y + 28, e(name), x, y, h, colour, icon, x + 14, y + 34, colour, x + 38, y + 48, st, label))
    for bid, _name, _st, _col in BLOCKS:
        for k in blk_rows[bid]:
            x, y, _c = pos[k]
            p = parts[k]
            text = "%s  %s" % (k, p["Component / assembly"])
            if len(text) > 50:
                text = text[:49].rstrip() + "…"
            o.append('<g class="node" id="n-%s" data-id="%s" tabindex="0" role="button" aria-label="%s: %s"><rect x="%d" y="%d" '
                     'width="442" height="%d" rx="5"/><text x="%d" y="%d">%s</text></g>'
                     % (e(k), e(k), e(k), e(p["Component / assembly"]), x, y, NODE_H, x + 10, y + 22, e(text)))
    o.append('<g id="edges">')
    for i, (a, b, t, label) in enumerate(EDGES):
        (ax, ay, ac), (bx, by, bc) = pos[a], pos[b]
        ay, by = ay + NODE_H / 2.0, by + NODE_H / 2.0
        if ac == bc:
            x = ax + 442
            c = x + 46 + 7 * (i % 6)
            d = "M%d,%.1f C%d,%.1f %d,%.1f %d,%.1f" % (x, ay, c, ay, c, by, x, by)
        else:
            x1, x2 = (ax + 442, bx) if ac < bc else (ax, bx + 442)
            m = (x1 + x2) / 2.0
            d = "M%d,%.1f C%.1f,%.1f %.1f,%.1f %d,%.1f" % (x1, ay, m, ay, m, by, x2, by)
        o.append('<g class="edge" id="e%d" data-a="%s" data-b="%s" data-t="%s"><path d="%s" stroke="%s"/><title>%s to %s: %s, %s'
                 '</title></g>' % (i, e(a), e(b), t, d, EDGE_COLOUR[t], e(a), e(b), e(LAYER_LABEL.get(t, t)), e(label)))
    o.append("</g></svg>")
    return "".join(o), height


def layers_html():
    used = []
    for _a, _b, t, _l in EDGES:
        if t not in used:
            used.append(t)
    lab = "".join('<label><input type="checkbox" checked data-layer="%s"> <span class="sw" style="background:%s"></span>%s</label>'
                  % (t, EDGE_COLOUR[t], H.escape(LAYER_LABEL.get(t, t))) for t in used)
    return ('<details open><summary>Connection layers</summary><div class="in" id="layers">%s<p class="small mute">A line is a '
            'functional connection per the BOM 7.17-F drawings (sheets 01, 03 and 04), not a conductor list. Option A only.</p>'
            '</div></details>' % lab)


def cstrip():
    """Status count strip above the diagram (one button per status in use)."""
    n = {}
    for _bid, _name, st, _col in BLOCKS:
        n[st] = n.get(st, 0) + 1
    o = ['<div class="cstrip" role="group" aria-label="Status count: %d items">' % len(BLOCKS)]
    for st in STATUS:
        if st in n:
            label, _colour, icon = STATUS[st]
            o.append('<button type="button" class="cs" data-hl="%s" aria-pressed="false"><span class="lbar %s"></span><svg class="ic" '
                     'aria-hidden="true"><use href="#%s"/></svg><b class="num">%d</b> %s</button>' % (st, st, icon, n[st], label.lower()))
    o.append('<span class="cs-t num">%d items</span></div>' % len(BLOCKS))
    return "".join(o)


# ---------------------------------------------------------------- tables
def tr(p):
    e = H.escape
    return ('<tr><td><code>%s</code></td><td>%s</td><td class="small">%s</td><td class="small">%s</td><td class="small">%s</td>'
            '<td class="small">%s</td></tr>') % (e(p["ID"]), e(p["Component / assembly"]), e(p["Model / order code"]),
                                                 e(p["Qty A"]), e(p["Selection status"]), e(p["Release boundary"]))


HISTORY_ROW = '<tr><td><code>%s</code></td><td>%s</td><td class="small">%s</td></tr>'
THEAD = ('<thead><tr><th>BOM ID</th><th>Component</th><th>Part number or configuration</th><th>Qty (Option A)</th>'
         '<th>Engineering disposition</th><th>Release boundary</th></tr></thead>')


def table(rows, head=THEAD, fn=tr):
    return '<div class="tbl"><table>%s<tbody>%s</tbody></table></div>' % (head, "".join(fn(p) for p in rows))


def sections(parts, hist):
    """The generated sections: full Option A list, off-robot rows, Option B, rows not fitted."""
    e = H.escape
    a_rows = [p for p in parts.values() if on_robot_a(p)]
    off = [p for p in parts.values() if p["Variant"] != "B only" and not on_robot_a(p)]
    b_only = [p for p in parts.values() if p["Variant"] == "B only"]
    recheck = [p for p in parts.values() if p["Variant"] == "Recheck on B"]
    a_only = [p for p in parts.values() if p["Variant"] == "A only"]
    groups = []
    for p in a_rows:
        if p["Subsystem"] not in groups:
            groups.append(p["Subsystem"])
    o = ['<section class="card" id="parts-a"><h2>Parts list, Option A (BOM %s)</h2><p class="small mute">Every row of BOM %s of %s '
         'that is fitted on an Option A robot: %d rows (%d shared with Option B, %d shared with a recheck on Option B, %d Option A '
         'only). Quantities are per robot. The BOM is a design issue and is not final: no harness cut, power-on or motion release. '
         'Rows marked candidate or hold are not released parts. Prices, suppliers and purchasing status are not published.</p>'
         % (ISSUE, ISSUE, ISSUE_DATE, len(a_rows), sum(p["Variant"] == "Shared" for p in a_rows),
            sum(p["Variant"] == "Recheck on B" for p in a_rows), sum(p["Variant"] == "A only" for p in a_rows))]
    for g in groups:
        rows = [p for p in a_rows if p["Subsystem"] == g]
        o.append('<details><summary>%s <span class="pill">%d</span></summary><div class="in">%s</div></details>' % (e(g), len(rows), table(rows)))
    o.append('</section>')
    o.append('<section class="card" id="parts-off"><h2>Not on the robot: bench, capture station, dock, tooling and conditional rows'
             '</h2><p class="small mute">%d rows of BOM %s that are not fitted on the Option A robot: bench and capture equipment, '
             'the dock, tooling, spares, and rows with quantity 0 or TBD that stay conditional.</p>%s</section>'
             % (len(off), ISSUE, table(off)))
    bhead = ('<thead><tr><th>BOM ID</th><th>Component</th><th>Part number or configuration</th><th>Qty (Option B)</th>'
             '<th>Engineering disposition</th><th>Release boundary</th></tr></thead>')

    def trb(p):
        return tr(dict(p, **{"Qty A": p["Qty B"]}))
    o.append('<section class="card" id="option-b"><h2>Option B: the existing lab robot (M1-Legacy bench path)</h2>'
             '<p>Option B is a separate configuration: the existing lab robot with two ZD ZBLD drives, two ZD motor and gearhead '
             'sets and two external AS5040 wheel encoders, driven by the same STM32H723 base controller. It is the bench path (M1-Legacy). Its dates are from the project plan of 7 Dec 2026 (document only): a first lab session with de-energised steps on 8 Dec, firmware complete and bench-tested by 11 Dec, and the lab robot running on Option B on 15 Dec 2026; powered motion needs the written approval of the electrical owner for each session. No result was recorded at the audit cutoff (8 Dec 2026, 03:52 UTC). '
             'It is not the robot shown in the 3D model, the exploded view or the diagrams above, and its parts '
             'are not part of the Option A lists.</p>'
             '<p class="small"><b>Status.</b> The Option B package of 6 Dec 2026 is for review and lab preparation only. Its '
             'electrical release register lists 13 items: 12 on hold and 1 not fitted. Open holds include: the published maximum '
             'input of the ZD driver is 28.8 V and the pack maximum is 29.2 V, so a direct pack connection is not allowed; the '
             'drive control pins and the encoder pins are not released; the supply path, fusing, precharge for two drives and the '
             'stop and hold behaviour are open in that package. The procurement BOM of 7 Dec 2026 is newer on the supply path: it names one isolated 24 V converter as the Option B traction supply, two regeneration clamps with dump resistors and the encoder and control parts (<a href="#pbom-b">Option B procurement list</a>); its two driver branches are still a proposal of 10 A each. Option B has no spring-applied wheel brake in the documents. Its wire schedule '
             'has 48 logical wires (46 on hold, 2 not fitted) and is not a cut list.</p>'
             '<p class="small"><b>What the firmware image can and cannot do.</b> The Option B image on the integration branch of openamr-platform-fw (fw6/integration-ab at 27ca0e6) builds in CI and passes its host tests. It has no physical output: the drive speed and direction pins are placeholders, every image uses a no-output adapter that records each request and touches no pin, and no permit provider is linked, so every wheel target is zero. Option B has no wheel brake: a zero command means that the drives coast, which is not a stop function (<a href="https://github.com/openAMRobot/openamr-platform-fw/blob/27ca0e6/docs/bringup/option-b-zd-pwm-encoder.md" target="_blank" rel="noopener">Option B bring-up note at 27ca0e6</a>). The review of 5 Dec 2026 on #89 requests changes: stale encoder feedback does not invalidate odometry, and the real output path cannot be implemented until the pins are released. The traction supply part is named in the procurement list of 7 Dec 2026 (one isolated 24 V converter, set to 24.0 V; the project lead supports this selection); the electrical release register of 6 Dec 2026 is not reissued, and the list as a whole is submitted, not approved. No bench step, unpowered or powered, is recorded.</p>'
             '<h3>Option B only rows (%d)</h3>%s'
             '<h3>Shared rows to recheck for Option B (%d)</h3><p class="small mute">Common stop and precharge parts whose '
             'qualification does not carry over: duty and combined inrush must be verified again for Option B.</p>%s'
             '<p class="small mute">The %d shared rows of the Option A list apply to Option B as well. The %d Option A only rows '
             '(%s) are not part of Option B.</p></section>'
             % (len(b_only), table(b_only, bhead, trb), len(recheck), table(recheck, bhead, trb),
                sum(p["Variant"] == "Shared" for p in parts.values()), len(a_only), ", ".join(p["ID"] for p in a_only)))
    if hist:
        o.append('<section class="card" id="not-fitted"><h2>Not fitted in this cycle (BOM %s history tab)</h2><p class="small mute">'
                 'Rows that earlier issues carried and BOM %s lists as not fitted: %d rows. They include the safety relay unit, the '
                 '24 V converters, the wireless charging set (superseded, no wireless charging now or later: owner ruling of 27 Dec '
                 '2026), the lift stop sensors with the flag rod, the CAN2 path to the BMS '
                 'and the bus-voltage monitor.</p><div class="tbl"><table><thead><tr><th>ID</th><th>Item</th><th>Disposition</th>'
                 '</tr></thead><tbody>%s</tbody></table></div></section>'
                 % (ISSUE, ISSUE, len(hist), "".join(HISTORY_ROW % (e(h["ID"]), e(h["Item"]), e(h["Disposition"])) for h in hist)))
    return "".join(o)


def counts(parts):
    v = lambda name: sum(p["Variant"] == name for p in parts.values())   # noqa: E731
    return {"total": len(parts), "shared": v("Shared"), "a_only": v("A only"), "recheck_b": v("Recheck on B"), "b_only": v("B only"),
            "option_a_on_robot": sum(on_robot_a(p) for p in parts.values()),
            "not_on_robot": sum(p["Variant"] != "B only" and not on_robot_a(p) for p in parts.values())}


def between(s, name, body):
    """Replace the text between the markers <!--BOM717F:name--> and <!--/BOM717F:name-->."""
    a, b = "<!--BOM717F:%s-->" % name, "<!--/BOM717F:%s-->" % name
    i, j = s.index(a) + len(a), s.index(b)
    return s[:i] + body + s[j:]


def apply(s, parts, hist):
    """The page with PARTS, BLOCK, BMETA, EDGES, the diagram, the block tables and the generated sections rewritten."""
    blk_rows = {b: [k for k in rows if k in parts and (on_robot_a(parts[k]) or k in DIAGRAM_OFF_ROBOT)] for b, rows in BLOCK_ROWS.items()}
    missing = sorted(k for rows in BLOCK_ROWS.values() for k in rows if k not in parts)
    if missing:
        raise BomError("block rows not in the workbook: %s" % ", ".join(missing))
    blk = {k: b for b, rows in blk_rows.items() for k in rows}
    a, b = obj_span(s, "var PARTS")
    s = s[:a] + script_json(parts) + s[b:]
    for name, obj in (("BLOCK", blk), ("BMETA", BMETA),
                      ("EDGES", [{"a": x, "b": y, "type": LAYER_LABEL.get(t, t), "label": l} for x, y, t, l in EDGES])):
        a, b = obj_span(s, name)
        s = s[:a] + script_json(obj) + s[b:]
    svg, height = diagram(parts, blk_rows)
    s = between(s, "diagram", '<div id="stage" class="hwstage" style="aspect-ratio:2120/%d" tabindex="0" aria-label="Hardware '
                'diagram of Option A. Wheel or buttons to zoom, drag to pan, Tab to move between components, Enter to pin, Escape '
                'to clear.">%s</div>' % (height, svg))
    s = between(s, "layers", layers_html())
    s = between(s, "cstrip", cstrip())
    for bid, name, st, _col in BLOCKS:
        label, _colour, icon = STATUS[st]
        d = s.index('<details id="b-%s"' % bid)
        t0, t1 = s.index('<div class="tbl">', d), s.index("</table></div>", d) + len("</table></div>")
        head = ('<details id="b-%s" data-st="%s"><summary>%s <span class="chip %s" data-st="%s"><svg class="ic" aria-hidden="true">'
                '<use href="#%s"/></svg>%s</span> <span class="phy" style="--pc:#5b6770" title="Physical acceptance: none recorded">'
                '<svg class="ic" aria-hidden="true"><use href="#ic-phys"/></svg>physical: none recorded</span></summary>'
                '<div class="in"><p>%s</p>' % (bid, st, H.escape(name), st, st, icon, label, note_html(BMETA[bid]["note"])))
        s = s[:d] + head + table([parts[k] for k in blk_rows[bid]]) + s[t1:]
    s = between(s, "sections", sections(parts, hist))
    c = counts(parts)
    s = between(s, "counts", "BOM %s of %s has %d component rows: %d shared by both options, %d shared with a recheck on Option B, "
                "%d Option A only and %d Option B only. %d rows are fitted on an Option A robot." % (
                    ISSUE, ISSUE_DATE, c["total"], c["shared"], c["recheck_b"], c["a_only"], c["b_only"], c["option_a_on_robot"]))
    return s


def override_texts(s):
    """Write PAGE_OVERRIDE and HISTORY_OVERRIDE into the page without the workbook: the records (PARTS), every table row made
    from a record (Option A, blocks, off robot, Option B) and the rows not fitted. BomError when a row is not on the page."""
    a, b = obj_span(s, "var PARTS")
    old = json.loads(s[a:b])
    lost = sorted(k for k in PAGE_OVERRIDE if k not in old)
    new = {k: dict(p, **PAGE_OVERRIDE.get(k, {})) for k, p in old.items()}
    s = s[:a] + script_json(new) + s[b:]
    for k in PAGE_OVERRIDE:
        if k in lost:
            continue
        for q in ("Qty A", "Qty B"):   # the Option B tables print Qty B in the quantity column
            s = s.replace(tr(dict(old[k], **{"Qty A": old[k][q]})), tr(dict(new[k], **{"Qty A": new[k][q]})))
        q = "Qty B" if new[k]["Variant"] == "B only" else "Qty A"   # a row of Option B only stands in the Option B tables alone
        if tr(dict(new[k], **{"Qty A": new[k][q]})) not in s:
            lost.append(k)
    for k, disposition in HISTORY_OVERRIDE.items():
        s, n = re.subn(HISTORY_ROW % (re.escape(k), "((?:(?!</td>).)*)", "(?:(?!</td>).)*"),
                       lambda m: HISTORY_ROW % (k, m.group(1), H.escape(disposition)), s)
        if n != 1:
            lost.append(k)
    if lost:
        raise BomError("override for a row that is not on the page: %s" % ", ".join(lost))
    return s


def main():
    bom, hist = read_bom(sys.argv[1])
    page = sys.argv[2] if len(sys.argv) > 2 else "docs/assets/roadmap/hardware.html"
    s = open(page, encoding="utf-8").read()
    a, b = obj_span(s, "var PARTS")
    old = json.loads(s[a:b])
    parts, rep = merge(old, bom)
    s = apply(s, parts, hist)
    open(page, "w", encoding="utf-8").write(s)
    print("PARTS records from BOM %s: %s" % (ISSUE, json.dumps(counts(parts))))
    for key in ("added", "changed", "removed", "overridden"):
        print("  %s (%d): %s" % (key, len(rep[key]), " ".join(rep[key])))
    print("  not fitted rows (history tab): %d" % len(hist))


if __name__ == "__main__":
    main()
