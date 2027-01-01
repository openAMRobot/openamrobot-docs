#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Import the procurement BOM of 7 Dec 2026 (tabs "Option A" and "Option B") into hardware.html.

The workbook is a purchasing list issued by the electrical owner under the title "Final Procurement BOM". It has one
tab per drive option and one row per purchase item. It has no BOM row ids, no drawings, no disposition column and no
mechanical rows, and it calls its fuse values "the current 7.17-F allocation values". So it does not replace the row
record: BOM 7.17-F (bom717f.py) keeps PARTS, the diagram, the block tables and the row ids that the 3D model uses.
This importer adds the two procurement lists, kept apart, and a table of what the list changes against BOM 7.17-F.
The workbook is not in the repository (internal file); pass its path.

What is written (idempotent, a second run changes nothing):
  counts    one sentence between <!--PBOM:counts--> and <!--/PBOM:counts-->
  sections  between <!--PBOM:sections--> and <!--/PBOM:sections-->: the change table (CHANGES), the Option A list and
            the Option B list (its B only rows, and the shared rows that differ between the tabs)
Imported columns: Component Index, Importance, Function, Option, Component / Specification, Qty per Robot.
The column "Commercial Evidence" (prices, sellers, stock, quotes, order status) is never imported.

Checks (the import stops on any of them): each tab has exactly the expected header; the index is two digits, unique
and consecutive from 01; Importance is one of IMPORTANCE; Option is "Shared A/B" or the flag of the tab; a function
name is unique in its tab; the shared functions of the two tabs are the same set; every row named by PAGE_NOTE or
CHANGES is in the workbook (check_notes, row_refs); no forbidden text (price, seller, e-mail, first name, stock or quote note) is left in a
record after cleaning.
Usage: python3 scripts/roadmap_model/bom_procurement_2026_12_07.py <procurement BOM.xlsx> [docs/assets/roadmap/hardware.html]
"""
import html as H
import json
import os
import re
import sys

from bom715 import private_names, STOCK_RX, public
from bom717f import FORBIDDEN, PURCHASE_RX, BomError

HERE = os.path.dirname(os.path.abspath(__file__))


def load_yaml(path):
    """Read a YAML file. Kept local so that this module does not import frames.py (and numpy) at import time:
    the unit tests of the importer run before the parity dependencies are installed."""
    import yaml
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


SNAP = load_yaml(os.path.join(HERE, "facts.yaml"))["snapshot"]   # the page snapshot; every source line of a page ends with it
READ_ON = "8 Dec 2026"   # the day the workbook was read for the page

ISSUE = "procurement BOM of 7 Dec 2026"
ISSUE_DATE = "7 Dec 2026"
TITLE = "Final Procurement BOM"   # the title its author gave the workbook
ROW_RECORD = "BOM 7.17-F of 3 Dec 2026"
TABS = {"A": ("Option A", "A only"), "B": ("Option B", "B only")}
SHARED = "Shared A/B"
HEAD = ("Component Index", "Importance", "Function", "Option", "Component / Specification", "Qty per Robot", "Commercial Evidence")
IMPORTANCE = ("Critical", "High", "Standard")
INDEX_RE = re.compile(r"^\d{2}$")
ALLOC_RX = re.compile(r"(?i)\b(?:allocated|inventory)\b")

# Rows that a standing owner decision contradicts or leaves open; each is listed in conflicts.yaml.
PAGE_NOTE = {
    "Lift stop-sensor set": "Not fitted. The row contradicts the owner decisions of 26 Nov, 7 Dec and 8 Dec 2026: no inductive sensors and no fixed stop points; the "
                            "lift references on the Hall sensors inside its column and its limit switches. The decisions stand; the "
                            "electrical owner is to remove the row.",
    "Option A complete drivetrain": "Brake supply: a 24 V DC-DC converter is decided (owner decision of 7 Dec 2026). This list has no "
                                    "row for it; the part is to be named.",
    "Option A brake mating connectors and pigtails": "The brake coils stay unwired until the driver supplier confirms the brake "
                                                     "interface (hold point 5).",
    "Main traction contactors": "K1 and K2. BOM 7.17-F row SAF-003 calls them traction relays and marks them candidate on hold; this "
                                "list has no disposition column.",
    "Emergency stop": "BOM 7.17-F row SAF-001 left the order code open and named a 19.2 mm panel design.",
    "DOLD lifting column": "Order code as in BOM 7.17-F row MEC-018. Supplied directly from the battery bus (owner decision of 7 Dec 2026).",
    "Option B isolated traction supply": "Option B only. It is not the brake converter of Option A.",
    "CAN transceiver boards": "Superseded by the board KAmod CAN TJA1051 (KamamiLabs), decided by the electrical lead and approved by the owner "
                              "on 27 Dec 2026. Hardware rev 4.6 issue 8 holds four of them per robot.",
    "Traction battery and charging": "Charger voltage: 27.6 V (input of the electrical lead of 24 Dec 2026; "
                                     "openamr-platform-hw, 12_Electrical_drafts/Battery_pack_BMS_and_charger_specification_rev4.6.md); "
                                     "the voltage that the list names is superseded.",
}
# Rows whose part a later decision replaces: the label in front of the specification of the list.
SPEC_LABEL = {"CAN transceiver boards": "Superseded: "}
# A superseded value inside a specification: (text of the list, text of the page); the note of the row gives the value of now.
SPEC_TEXT = {"Traction battery and charging": ("28.4 V CC/CV", "CC/CV")}

# What the list changes against BOM 7.17-F: (item, BOM 7.17-F, procurement BOM, state). [A:Function] and [B:Function]
# become the row number of that function on the Option A or Option B tab; a function that is not there stops the import.
CHANGES = [
    ("Stop buttons", "Row SAF-001: two operators with two independent NC contacts each, 19.2 mm panel design, order code open",
     "[A:Emergency stop]: Schneider XB4BS8444, 22 mm complete emergency-stop unit, 2NC, trigger-latching, turn-to-release; 2 per robot",
     "Order code named. The CAD of 6 Dec 2026 has 19 mm operator placeholders at the front panel and on the junction-box lid; the list names 22 mm units. "
     "To follow: the panel openings; their diameters in the CAD were not measured. The seat of the "
     "second button follows the CAD (owner decision of 7 Dec 2026)"),
    ("RESET", "Row SAF-005: momentary operator with two NO contacts, exact code open",
     "[A:Manual RESET, two independent NO poles]: Schneider XB4BA31 22 mm momentary pushbutton, factory 1NO, plus one ZBE101 NO contact "
     "block; total 2NO", "Order code named; two independent NO poles as before"),
    ("K1 and K2", "Row SAF-003: K1 / K2 traction relays, two Albright SW80A-182 candidates, candidate on hold",
     "[A:Main traction contactors]: Albright SW80 SPST-NO double-break contactor, 28 V CO coil, standard A auxiliary, P6KE39CA "
     "bidirectional suppression; 2 per robot. [A:SW80 mounting bracket]: Albright 2126-48A, only for a unit without a coil bracket",
     "Same part family; coil, auxiliary contact and suppression are now named, and the row calls them contactors. The list has no "
     "disposition column: whether the hold of BOM 7.17-F is lifted is not stated"),
    ("KR and Kpre", "Rows SAF-004, SAF-004A, KR-RESET and KR-SOCKET: Finder 55.33.9.024.0000 with a 94.03 socket each",
     "[A:KR and Kpre relay sets]: Finder 55.33.9.024.0000 24 VDC 3PDT relay plus 94.03SPA socket; 2 sets", "Unchanged; socket suffix named"),
    ("Hub-motor brake supply (Option A)", "Row SAF-007: brake outputs of the driver, no converter",
     "No brake converter row. [A:Option A complete drivetrain]: the drivetrain set with motor, encoder and brake cables. "
     "[A:Option A brake mating connectors and pigtails]: two brake mating connector and pigtail sets, exact connector and pin "
     "numbering per the supplier response for the V4.2 driver",
     "Still differs from the owner decision of 7 Dec 2026: a 24 V DC-DC converter supplies the hub-motor brakes. To follow: the "
     "electrical owner names the converter part in the BOM"),
    ("Lift stop sensors", "History tab: LFT-001 to LFT-007 not fitted",
     "[A:Lift stop-sensor set] and [B:Lift stop-sensor set]: three inductive sensors with cables and brackets, plus rod, bracket and flag",
     "Contradicts the owner decisions of 26 Nov, 7 Dec and 8 Dec 2026: no inductive sensors and no fixed stop points; the lift references on the Hall sensors inside "
     "its column and its limit switches at the top and bottom positions. The decisions stand. To follow: the electrical owner removes "
     "the row. The set is not fitted and not drawn on these pages"),
    ("Lift column and lift supply", "Rows MEC-018 and F-LIFT: DOLD Hexalift V4 BS-HM240G350530-MFF24; 15 A fuse on the battery-bus fuse block",
     "[A:DOLD lifting column]: DOLD Hexalift BS-HM240G350530-MFF24. [A:Branch-fuse and holder set]: Blue Sea 5242 15 A for the lift. "
     "No converter for the lift",
     "Agrees with the owner decision of 7 Dec 2026: the lift is supplied directly from the battery bus. The row gives the order code "
     "only, no length"),
    ("Battery, BMS and charger", "Rows PWR-001, PWR-002 and PWR-005: 8S1P EVE LF105; BMS order suffix open; charger 20 A, its voltage is superseded",
     "[A:Traction battery and charging]: EVE LF105 x 8 in 8S1P; DALY DL-R25A-F08S100ATJ 8S common-port 100 A BMS; DALY 1000 W charger, "
     "CC/CV, 20 A maximum, its voltage is superseded; two 4-cell compression trays and a protected series link",
     "BMS code named. Manual charging, as decided on 28 Nov 2026; the list has no wireless charging row. Charger voltage now: 27.6 V (input of the "
     "electrical lead of 24 Dec 2026; openamr-platform-hw, 12_Electrical_drafts/Battery_pack_BMS_and_charger_specification_rev4.6.md)"),
    ("Charging tap and connector", "Rows PWR-022, F-CHG-H, PWR-019 and SB50-MATE: 30 A MIDI fuse with holder on the charge branch; SB50 inlet and mate, code open",
     "[A:W13 charging tap and fuse holder]: a Blue Sea 5112 / 5007100 fuse and holder set at the tap. [A:Branch-fuse and holder set]: "
     "Blue Sea 7720 charger MIDI holder and 30 A MIDI fuses. [A:SB50 charger connector]: Anderson 992 grey SB50 housings with 5952 contacts",
     "The fuse and holder set at the charging tap is new; connector codes named. The charge tap and backfeed review stays open (hold point 4)"),
    ("Branch fuses", "One row per fuse; most values without a part number",
     "[A:Branch-fuse and holder set]: one set with part numbers: Blue Sea 5241 10 A (compute), 5242 15 A (lift), 5239 5 A (converter), "
     "5237 3 A (panel, hub), 5236 2 A (fan, stop A, stop B); Littelfuse 0498030.M 30 A MIDI x 3; Option A only: 0498040.M 40 A traction",
     "Values unchanged; the list calls them the current 7.17-F allocation values"),
    ("Ultrasonic rangers and their regulator", "Rows SNS-002, PWR-032, PWR-032-CIN and PWR-032-COUT: four MB1240; LM3940IT-3.3; 0.47 uF input, at least 33 uF output",
     "[A:Ultrasonic sensors]: MaxBotix MB1240-000 x 4. [A:Ultrasonic 3.3 V regulator]: TI LM3940IT-3.3/NOPB. [A:Regulator output capacitor]: "
     "Panasonic EEU-FR1C680, 68 uF 16 V. [A:Regulator input capacitor]: 1 uF 50 V ceramic. [A:Regulator PCB terminals]: Phoenix Contact 1729128",
     "Capacitors and terminals named; the input capacitor value changes from 0.47 uF to 1 uF"),
    ("Tablet supply and tablet mount", "Row PWR-008: wide-input USB-C PD supply, part open. Row UI-002: tablet mount",
     "[A:ZX80 USB-C power]: Getac GAD6X4 65 W USB-C vehicle adapter, bare-wire version, 12 to 32 V input. No tablet mount row",
     "Supply part named. The tablet mount follows the full-robot CAD of 6 Dec 2026 (owner decision of 7 Dec 2026); BOM 7.17-F row "
     "UI-002 is to follow"),
    ("Fan, Wi-Fi and battery tray link", "Rows CMP-006, CMP-007 and PWR-018: parts open",
     "[A:Cooling fan]: ebm-papst 3214JH, 92 x 92 x 38 mm, 12 to 30 V. [A:Wi-Fi module and antennas]: Seeed 114993556 with two 114993587 "
     "antenna sets. [A:Inter-tray SBE160 housing]: Anderson SBE160 housing 2-8170G14", "Parts named"),
    ("Option B traction supply", "Row B-PWR: supply path open, no regulator part",
     "[B:Option B isolated traction supply]: Mean Well DDR-480B-24, isolated 24 V output, 20 A / 480 W continuous, set to 24.0 V; 1 per robot",
     "Part named, Option B only. Its 24.0 V setting is inside the published 19.2 to 28.8 V input range of the ZD drivers. It is not the "
     "brake converter of Option A"),
    ("Option B regeneration", "No row",
     "[B:Option B regeneration clamps]: two ODrive PWR-CLMP1-ST. [B:Option B dump resistors]: two Ohmite HS100 3R F, 3 ohm, 100 W, one per clamp",
     "New rows"),
    ("Option B encoder and control parts", "Rows B-ENC, B-IO and B-MECH: carrier, magnet and control interface open",
     "[B:Option B wheel encoder IC] to [B:Option B speed-command buffer] and [B:Option B shielded encoder cable] to "
     "[B:Option B encoder connectors]: encoder IC, magnet, carrier and hub cap, geared-wheel mounting sets, isolators, field supply, direction switches, "
     "speed-command buffer, cable, control-interface carrier and connectors",
     "Parts named; the control-interface carrier is a project assembly with no ready-made board selected"),
    ("Mechanical parts and mounts", "Rows MEC-001 to MEC-022, UI-002, ARM-011 and others: chassis, lift base plate, arm post, adapter plate, mounts",
     "No rows. The list holds electrical and electronic purchase items, the lift column and the arm kit",
     "BOM 7.17-F stays the row record. Arm post: 60 x 60 mm (owner decision of 7 Dec 2026); row MEC-003 still reads 60 x 120 mm"),
]


def public_text(t):
    """Workbook text for the public page: clauses about purchasing, stock or allocation dropped, no em dash."""
    t = (t or "").replace("\u2014", "-").replace("\u2019", "'").replace("\u00a0", " ")
    keep = [c.strip() for c in t.split(";") if c.strip() and not PURCHASE_RX.search(c) and not STOCK_RX.search(c) and not ALLOC_RX.search(c)]
    return re.sub(r"\s{2,}", " ", public("; ".join(keep))).strip(" ;,")


def check_rows(option, head, rows):
    """Records of one tab, in sheet order; BomError on a bad tab. option is "A" or "B"."""
    name, flag = TABS[option]
    got = [str(h or "").strip() for h in head]
    while got and got[-1] == "":
        got.pop()
    if got != list(HEAD):
        missing = [h for h in HEAD if h not in got]
        extra = [h for h in got if h not in HEAD]
        raise BomError("%s: header is not the expected one (missing: %s; unexpected: %s)" % (name, ", ".join(missing) or "none", ", ".join(extra) or "none"))
    out, errs, seen = [], [], set()
    for r in rows:
        if not r or all(v is None or str(v).strip() == "" for v in r):
            continue
        row = {h: ("" if v is None else str(v).strip()) for h, v in zip(HEAD, r)}
        k = row["Component Index"]
        want = "%02d" % (len(out) + 1)
        if not INDEX_RE.match(k):
            errs.append("%s %.20r: not a two-digit index" % (name, k))
            continue
        if k != want:
            errs.append("%s %s: index is not consecutive (expected %s)" % (name, k, want))
        if row["Importance"] not in IMPORTANCE:
            errs.append("%s %s: unknown Importance %.30r" % (name, k, row["Importance"]))
        if row["Option"] not in (SHARED, flag):
            errs.append("%s %s: Option %.30r is not %s or %s" % (name, k, row["Option"], SHARED, flag))
        if not row["Function"] or row["Function"] in seen:
            errs.append("%s %s: empty or duplicate function %.60r" % (name, k, row["Function"]))
        seen.add(row["Function"])
        for f in ("Component / Specification", "Qty per Robot"):
            if not row[f]:
                errs.append("%s %s: %s is empty" % (name, k, f))
        out.append(row)
    if errs:
        raise BomError("; ".join(errs))
    return out


def record(option, row):
    """The public page record of one row. The commercial evidence column is not read."""
    old, new = SPEC_TEXT.get(row["Function"], ("", ""))   # replacing an empty text by an empty text changes nothing
    rec = {"No": row["Component Index"], "Importance": row["Importance"], "Function": public_text(row["Function"]),
           "Option": row["Option"], "Specification": SPEC_LABEL.get(row["Function"], "") + public_text(row["Component / Specification"]).replace(old, new),
           "Qty": public_text(row["Qty per Robot"]), "Note": PAGE_NOTE.get(row["Function"], "")}
    bad = {f: v for f, v in rec.items() if FORBIDDEN.search(v) or STOCK_RX.search(v) or private_names.hits(v, required=True)}
    if bad or not rec["Specification"] or not rec["Qty"]:
        raise BomError("%s %s: text not fit for publication after cleaning, fields %s, strings %s of the private list"
                       % (TABS[option][0], rec["No"], sorted(bad) or "Specification or Qty is empty", sorted({i for v in bad.values() for i in private_names.hits(v, required=True)}) or "none"))
    return rec


def merge(rows_a, rows_b):
    """Public records of both tabs and the report {shared, a_only, b_only, differ}; BomError on a cross-tab mismatch."""
    a, b = [record("A", r) for r in rows_a], [record("B", r) for r in rows_b]
    sa = {r["Function"]: r for r in a if r["Option"] == SHARED}
    sb = {r["Function"]: r for r in b if r["Option"] == SHARED}
    if set(sa) != set(sb):
        raise BomError("shared rows differ between the tabs: %s" % ", ".join(sorted(set(sa) ^ set(sb))))
    differ = sorted(k for k in sa if (sa[k]["Specification"], sa[k]["Qty"]) != (sb[k]["Specification"], sb[k]["Qty"]))
    rep = {"option_a": len(a), "option_b": len(b), "shared": len(sa), "a_only": len(a) - len(sa), "b_only": len(b) - len(sb), "differ": differ}
    return a, b, rep


def check_notes(a, b):
    """BomError if PAGE_NOTE names a function that is on neither tab (a later issue dropped or renamed the row)."""
    have = {r["Function"] for r in a} | {r["Function"] for r in b}
    missing = sorted(k for k in PAGE_NOTE if k not in have)
    if missing:
        raise BomError("page note for a row that is not in the workbook: %s" % ", ".join(missing))


def row_refs(text, a, b):
    """Replace [A:Function] and [B:Function] by 'row NN' (Option A tab) or 'Option B row NN'."""
    num = {"A": {r["Function"]: r["No"] for r in a}, "B": {r["Function"]: r["No"] for r in b}}

    def one(m):
        tab, fn = m.group(1), m.group(2)
        if fn not in num[tab]:
            raise BomError("CHANGES names a row that is not in the workbook: %s tab, %s" % (tab, fn))
        return ("Row %s" if tab == "A" else "Option B row %s") % num[tab][fn]
    return re.sub(r"\[([AB]):([^\]]+)\]", one, text)


def read_bom(path):
    import openpyxl   # only the import needs it (tests use check_rows)
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    out = {}
    for option, (name, _flag) in TABS.items():
        if name not in wb.sheetnames:
            raise BomError("the workbook has no tab %r" % name)
        rows = list(wb[name].iter_rows(values_only=True))
        out[option] = check_rows(option, rows[0], rows[1:])
    return out["A"], out["B"]


# ---------------------------------------------------------------- page
THEAD = ('<thead><tr><th>No.</th><th>Importance</th><th>Function</th><th>Option</th><th>Component and specification</th>'
         '<th>Qty per robot</th><th>Note on this page</th></tr></thead>')


def tr(p):
    e = H.escape
    return ('<tr><td class="num">%s</td><td class="small">%s</td><td>%s</td><td class="small">%s</td><td class="small">%s</td>'
            '<td class="small">%s</td><td class="small">%s</td></tr>') % (e(p["No"]), e(p["Importance"]), e(p["Function"]), e(p["Option"]),
                                                                           e(p["Specification"]), e(p["Qty"]), e(p["Note"]))


def table(rows):
    return '<div class="tbl"><table>%s<tbody>%s</tbody></table></div>' % (THEAD, "".join(tr(p) for p in rows))


def counts_text(rep):
    return ("The %s has %d rows for Option A (%d shared with Option B, %d Option A only) and %d rows for Option B (%d shared, %d "
            "Option B only). It has no row ids." % (ISSUE, rep["option_a"], rep["shared"], rep["a_only"], rep["option_b"], rep["shared"], rep["b_only"]))


def sections(a, b, rep):
    e = H.escape
    o = ['<section class="card" id="pbom-changes"><h2>Procurement BOM of %s: what it changes against BOM 7.17-F</h2>'
         '<p class="small"><b>What this shows:</b> the newest BOM document as of 8 Dec 2026. The electrical owner issued it on %s as a purchasing list '
         'under the title "%s". It has one list per drive option, no row ids, no drawings, no disposition column and no mechanical '
         'rows, and it states no harness cut, power-on or motion release. %s and its drawings stay the row and drawing record of this '
         'page: the diagrams, the block tables and the row ids below are those of BOM 7.17-F. Where a row of the list differs from an '
         'owner decision, the decision is shown and the difference is listed here and under conflicts between sources. Prices, '
         'suppliers and purchasing status are not published.</p><p class="small"><b>Approval state:</b> submitted, not approved. The list was issued by the electrical owner; the project lead has not reviewed or approved it for either option. Two rows contradict owner decisions (the lift stop-sensor set, and the hub-motor brake supply without a converter). Questions on the list are open with the electrical owner since 8 Dec 2026, with no answer at the audit cutoff (8 Dec 2026, 03:52 UTC). One selection is supported by the project lead: the isolated 24 V supply of the Option B drives. A part on this page is therefore named in the procurement list; it is not approved, released or ordered by that. BOM 7.17-G of 7 Dec 2026, an engineering candidate filed earlier the same day, has the same 146 rows as BOM 7.17-F and adds a close-out queue of nine open items; it closes no hold point.</p><div class="tbl"><table><thead><tr><th>Item</th><th>BOM 7.17-F '
         '(3 Dec 2026)</th><th>Procurement BOM (%s)</th><th>State, and what is to follow</th></tr></thead><tbody>'
         % (ISSUE_DATE, ISSUE_DATE, TITLE, ROW_RECORD, ISSUE_DATE)]
    for item, was, now, state in CHANGES:
        o.append('<tr><td>%s</td><td class="small">%s</td><td class="small">%s</td><td class="small">%s</td></tr>'
                 % (e(item), e(was), e(row_refs(now, a, b)), e(row_refs(state, a, b))))
    o.append('</tbody></table></div><p class="src small mute">Source: procurement BOM of %s (tabs Option A and Option B), read on %s, against %s; owner '
             'decisions of 26 Nov to 8 Dec 2026 · %s</p></section>' % (ISSUE_DATE, READ_ON, ROW_RECORD, SNAP))
    o.append('<section class="card" id="pbom-a"><h2>Procurement list, Option A (%s; submitted, not approved)</h2><p class="small mute">%d rows: %d shared with '
             'Option B and %d Option A only. Quantities are per robot, as the list words them. A listed part is not an ordered part. '
             'The column of commercial evidence of the list is not published.</p><details><summary>All Option A rows <span '
             'class="pill">%d</span></summary><div class="in">%s</div></details></section>'
             % (ISSUE, rep["option_a"], rep["shared"], rep["a_only"], rep["option_a"], table(a)))
    b_only = [p for p in b if p["Option"] != SHARED]
    diff = [p for p in b if p["Function"] in rep["differ"]]
    o.append('<section class="card" id="pbom-b"><h2>Procurement list, Option B (%s; submitted, not approved)</h2><p class="small mute">Option B is a separate '
             'configuration (the existing lab robot, M1-Legacy bench path) and is not the robot shown on these pages. %d rows: the %d '
             'shared rows of the Option A list and %d Option B only rows. The Option A only rows are not part of Option B.</p>'
             '<details><summary>Option B only rows <span class="pill">%d</span></summary><div class="in">%s</div></details>'
             % (ISSUE, rep["option_b"], rep["shared"], rep["b_only"], rep["b_only"], table(b_only)))
    if diff:
        o.append('<details><summary>Shared rows that read differently on the Option B tab <span class="pill">%d</span></summary>'
                 '<div class="in">%s</div></details>' % (len(diff), table(diff)))
    o.append('</section>')
    return "".join(o)


def between(s, name, body):
    """Replace the text between the markers <!--PBOM:name--> and <!--/PBOM:name-->."""
    a, b = "<!--PBOM:%s-->" % name, "<!--/PBOM:%s-->" % name
    if a not in s or b not in s:
        raise BomError("the page has no %s ... %s markers" % (a, b))
    i, j = s.index(a) + len(a), s.index(b)
    return s[:i] + body + s[j:]


def apply(s, a, b, rep):
    s = between(s, "counts", counts_text(rep))
    return between(s, "sections", sections(a, b, rep))


def main():
    rows_a, rows_b = read_bom(sys.argv[1])
    page = sys.argv[2] if len(sys.argv) > 2 else "docs/assets/roadmap/hardware.html"
    a, b, rep = merge(rows_a, rows_b)
    check_notes(a, b)
    s = open(page, encoding="utf-8").read()
    t = apply(s, a, b, rep)
    open(page, "w", encoding="utf-8").write(t)
    print("%s: %s" % (ISSUE, json.dumps(rep)))
    print("  page %s" % ("changed" if t != s else "unchanged"))


if __name__ == "__main__":
    main()
