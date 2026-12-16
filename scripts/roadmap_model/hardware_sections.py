#!/usr/bin/env python3
"""Write the generated sections of docs/assets/roadmap/hardware.html from the model outputs:
3D model coverage (bom_coverage.csv, analysis_summary.json, build_summary.json, cable_list.csv), the mechanical
parts table (design_intent/index.json), the geometry and hardware issues (geometry_issues.csv, sorted by severity)
and the conflicts list (conflicts.yaml). The sections sit between <!--GEN:name--> and <!--/GEN:name--> markers,
after the "Hardware values with known drift" section. Rerun after build.py and analyse.py.
"""
import collections
import csv
import html
import json
import os
import re

from frames import HERE, MODEL, REPO, load_yaml, tzbot_layout

PAGE = os.path.join(REPO, "docs", "assets", "roadmap", "hardware.html")
E = html.escape
SNAP = load_yaml(os.path.join(HERE, "facts.yaml"))["snapshot"]  # the page snapshot (facts.yaml)
A = lambda href, text: '<a href="%s" target="_blank" rel="noopener">%s</a>' % (E(href), E(text))
OWNER = '<a class="who" href="https://github.com/fridayali" target="_blank" rel="noopener">@fridayali</a> <span class="role">(mechanical CAD)</span>'


PAGE_BOM = "7.17-F"   # row record of the page (bom717f.py); the procurement BOM of 7 Dec 2026 has no row ids
PROC_BOM = "procurement BOM of 7 Dec 2026"   # newest BOM document (bom_procurement_2026_12_07.py)
PREV_SNAP, PREV_BOM = "9 Nov 2026", "Issue 7.15"
# Date of the last roadmap model build and analysis (build.py, analyse.py). The source lines of the model sections name it; the stamp
# at the end of every source line stays the page snapshot (check_roadmap.py compares these stamps across the pages). The audit of
# 8 Dec 2026 changed the snapshot and the conflicts list, not the model files. The rear-panel switch change of 8 Dec 2026 edited
# placement.json, harness_routes.json, cable_list.csv and bom_coverage.csv by hand; build.py and analyse.py were not rerun.
BUILD = "7 Dec 2026"
# Generated model files as committed for the previous snapshot (SHA-256, first 16 hex digits). A file that still has this
# content was not regenerated for the BOM in force on the page; every section built from it says so (model_note). When the
# pipeline regenerates a file its content changes and the note for it disappears without an edit here.
PREV_FILES = {
    "geometry_issues.csv": (MODEL, "8a29cdd280add908"), "mass_export.yaml": (MODEL, "51ae3fb64db3117d"),
    "parity_report.csv": (MODEL, "c429f66f9e3338e7"), "bom_coverage.csv": (MODEL, "909cc6ea22bafc20"),
    "cable_list.csv": (MODEL, "8d792cb26a1c0c85"), "harness_routes.json": (MODEL, "ecf167f896ff90cf"),
    "analysis_summary.json": (HERE, "221763b70b984d32"), "mass_summary.json": (HERE, "6832d52329283492"),
    "parity_summary.json": (HERE, "4bb6d6b215434f99"), "build_summary.json": (HERE, "d1dd0743bfe7f635"),
}
SECTION_INPUTS = {   # generated files each model section reads
    "decisions": ("analysis_summary.json", "build_summary.json", "geometry_issues.csv"),
    "frontbay": ("build_summary.json",),
    "model3d": ("bom_coverage.csv", "build_summary.json", "cable_list.csv", "harness_routes.json", "analysis_summary.json"),
    "mechparts": (),
    "geoissues": ("geometry_issues.csv",),
    "parity": ("parity_summary.json", "parity_report.csv", "mass_summary.json", "mass_export.yaml"),
}
MODEL_SECTIONS = tuple(SECTION_INPUTS)
NOT_FITTED = ("the safety relay unit, the contactors, the 24 V converters, the lift stop sensors with the flag rod, the wireless "
              "receiver, the CAN2 and bus-monitor boards")


def not_regenerated(names):
    """The names of the generated files that still have the content of the previous snapshot."""
    import hashlib
    old = []
    for n in names:
        folder, digest = PREV_FILES[n]
        try:
            with open(os.path.join(folder, n), "rb") as f:
                if hashlib.sha256(f.read()).hexdigest()[:16] == digest:
                    old.append(n)
        except OSError:
            old.append(n)
    return old


def model_note(sid):
    old = not_regenerated(SECTION_INPUTS[sid])
    if not old:
        return ""
    return ('<p class="banner phys">Model state: the figures of this section that come from %s are those of the %s model (BOM %s). '
            'These files were not regenerated for this snapshot and still count parts that BOM %s no longer fits (%s). They describe '
            'that model, not the BOM %s state. See <a href="#changes-717">what changed</a>.</p>'
            % (", ".join("<code>%s</code>" % E(n) for n in old), PREV_SNAP, PREV_BOM, PAGE_BOM, NOT_FITTED, PAGE_BOM))


def section(sid, title, body, src, when=None):
    if sid in MODEL_SECTIONS:
        body = model_note(sid) + body
    return ('<!--GEN:%s--><section class="card" id="%s"><h2>%s</h2>%s<p class="src small mute">Source: %s · %s</p></section><!--/GEN:%s-->'
            % (sid, sid, E(title), body, src, when or SNAP, sid))


def page_parts(s):
    i = s.index("var PARTS=") + 10
    return json.JSONDecoder().raw_decode(s, i)[0]


def state_notes(s):
    """The harness and mass sentences of the "what changed" section (between <!--NOTE:x--> markers), from the model files."""
    parts = page_parts(s)
    # harness: the routed cables of the roadmap model (cable_list.csv, harness_routes.json)
    with open(os.path.join(MODEL, "cable_list.csv"), encoding="utf-8") as f:
        cab = list(csv.DictReader(f))
    routed = sum(1 for c in cab if c.get("route_length_m"))
    if not_regenerated(("cable_list.csv", "harness_routes.json")):
        harness = ("The routed harness in the 3D model section below (trunks W01 to W09, cable_list.csv) is still the routing of the %s "
                   "roadmap model: its cables to parts that are no longer fitted do not apply, and its W numbers are a different numbering "
                   "scheme from the BOM %s register." % (PREV_SNAP, PAGE_BOM))
    else:
        harness = ("The routed harness in the 3D model section below (trunks W01 to W09, cable_list.csv) was rebuilt for this snapshot "
                   "without the cables to parts that are no longer fitted: %d of its %d cables are routed in the model, the others end at "
                   "parts that have no confirmed position yet or have no clear route in the current layout. It is a routing study of the "
                   "roadmap model, not the BOM %s register, and its W numbers are a different numbering scheme from that register."
                   % (routed, len(cab), PAGE_BOM))
    # mass: mass_export.yaml and mass_summary.json (mass_export.py)
    total = json.load(open(os.path.join(HERE, "mass_summary.json")))["totals"]["L1000"]["mass_kg"]
    export = open(os.path.join(MODEL, "mass_export.yaml"), encoding="utf-8").read()
    if not not_regenerated(("mass_export.yaml", "mass_summary.json")) and ("BOM %s masses" % PAGE_BOM) in export:
        mass = "The mass ledger and export are generated from BOM %s: %.1f kg, design values, not weighed." % (PAGE_BOM, total)
    else:
        # lines of the old export whose BOM id is no longer a row of the BOM in force
        gone = collections.OrderedDict()
        for g in load_yaml(os.path.join(MODEL, "mass_export.yaml"))["groups"].values():
            for link in g["links"].values():
                for it in link["items"]:
                    bid = str(it.get("bom") or "").split(":")[0]
                    if bid and bid not in parts:
                        e = gone.setdefault(bid, [0.0, False])
                        e[0] += float(it["mass_kg"])
                        e[1] = e[1] or bool(re.match(r"^\d+ x [\d.]+ kg:", str(it.get("source"))))
        ds = [(k, v[0]) for k, v in gone.items() if v[1]]
        est = sorted((k, v[0]) for k, v in gone.items() if not v[1])
        mass = ("The mass ledger, the mass export and the totals on this page (%.1f kg, design values, not weighed) are still those of the "
                "%s model (BOM %s). Lines that BOM %s no longer fits and that carry a datasheet mass: %s, %.2f kg together. Further lines no longer "
                "fitted carry estimates only: %d lines, %.2f kg together (%s). The relays that replace the contactors, the repeater relay, "
                "the sockets and fuse holders and the MB1240 rangers have no datasheet mass in the sources. No new total is published "
                "until the ledger is regenerated from BOM %s."
                % (total, PREV_SNAP, PREV_BOM, PAGE_BOM, E("; ".join("%s %.3f kg" % kv for kv in ds)) or "none",
                   sum(v for _, v in ds), len(est), sum(v for _, v in est), E(", ".join(k for k, _ in est)), PAGE_BOM))
    for name, text in (("harness", harness), ("mass", mass)):
        s = re.sub(r"<!--NOTE:%s-->.*?<!--/NOTE:%s-->" % (name, name), lambda m: "<!--NOTE:%s-->%s<!--/NOTE:%s-->" % (name, text, name), s, flags=re.S)
    return s


def table(head, rows, cls="tbl"):
    h = "".join("<th>%s</th>" % E(x) for x in head)
    b = "".join("<tr>%s</tr>" % "".join("<td%s>%s</td>" % (' class="small"' if i else "", c) for i, c in enumerate(r)) for r in rows)
    return '<div class="%s"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (cls, h, b)


def harness_table(hr, cab):
    """One row per named harness: route, cables (routed / all), length with margin, smallest bend radius held, tie points."""
    if not hr.get("harnesses"):
        return ""
    rows = []
    for h in hr["harnesses"]:
        mine = [c for c in cab if c.get("harness") == h["id"]]
        rt = [c for c in mine if c["route_length_m"]]
        radii = [float(c["route_min_radius_mm"]) for c in rt if c.get("route_min_radius_mm") not in ("", "straight")]
        ties = sum(1 for t in hr.get("ties", []) if any(x in h.get("all_cables", []) for x in t["cables"]))
        rows.append([E(h["id"]), E(h["name"]), E(h["route"]), "%d / %d" % (len(rt), len(mine)), "%.1f" % sum(float(c["length_with_margin_m"]) for c in rt),
                     "%.0f" % min(radii) if radii else "-", str(ties)])
    ch = hr.get("chain") or {}
    b = ch.get("bundle", {})
    if not ch.get("stops"):  # 7 Dec 2026: the chain is the envelope of the CAD chain, no cable is routed in it and it is not checked over the stroke
        return (table(["Harness", "Name", "Route", "Cables routed / all", "Length m (10 % margin)", "Smallest bend radius held, mm", "Tie points"], rows) +
                "<p><b>Lift cable chain:</b> %s; %d links, %.3f m, bend radius %.0f mm; %s</p>" % (
                    E(ch.get("type", "")), ch.get("links", 0), ch.get("length", 0), ch.get("R", 0) * 1000, E(ch.get("note", ""))))
    return (table(["Harness", "Name", "Route", "Cables routed / all", "Length m (10 % margin)", "Smallest bend radius held, mm", "Tie points"], rows) +
            "<p><b>Lift energy chain:</b> %s; %d links, %.3f m, bend radius %.0f mm; %d cables in it (%.0f mm² of %.0f mm² inner section, %.0f %% fill, "
            "largest OD %.1f mm, continuous-flex minimum %d mm). Fixed end at z %.3f on the static column, loop bottom %.0f mm at L1000 and %.0f mm at L1350 "
            "above the floor, fixed run %.0f mm at L1350; %s at the 25 mm steps of the stroke.</p>" % (
                E(ch.get("type", "")), ch.get("links", 0), ch.get("length", 0), ch.get("R", 0) * 1000, b.get("count", 0), b.get("area_mm2", 0), 38 * 25,
                b.get("fill_pct", 0), b.get("max_od_mm", 0), b.get("flex_min_mm", 0), ch.get("fixed_z", 0),
                ch["stops"][0]["loop_bottom_z"] * 1000 if ch.get("stops") else 0, ch["stops"][-1]["loop_bottom_z"] * 1000 if ch.get("stops") else 0,
                ch["stops"][-1]["fixed_run_m"] * 1000 if ch.get("stops") else 0,
                "no contact with the column, the lift node, DP-LIFT-L/R or the cover" if not any(st_["clash"] for st_ in ch.get("stops", [])) else
                "contact: " + E(", ".join(sorted({c_ for st_ in ch["stops"] for c_ in st_["clash"]})))))


def model_section():
    cov = list(csv.DictReader(open(os.path.join(MODEL, "bom_coverage.csv"))))
    an = json.load(open(os.path.join(HERE, "analysis_summary.json")))
    bs = json.load(open(os.path.join(HERE, "build_summary.json")))
    cab = list(csv.DictReader(open(os.path.join(MODEL, "cable_list.csv"))))
    try:
        hr = json.load(open(os.path.join(MODEL, "harness_routes.json"), encoding="utf-8"))
    except (OSError, ValueError):
        hr = {}
    fas = list(csv.DictReader(open(os.path.join(MODEL, "fastener_schedule.csv"))))
    on = [r for r in cov if r["onboard"] == "y"]
    cnt = collections.Counter(r["class"] for r in on)
    drawn = sum(1 for r in on if r["drawn"] == "y")
    qmis = [r["id"] for r in on if r["drawn"] == "y" and r["model_qty"] not in ("", r["qty"])]
    rows = [[E(k), str(v)] for k, v in sorted(cnt.items(), key=lambda kv: -kv[1])]
    m = an["mass"]
    st = an["stability"]
    ld = an["loads"]
    routed = [c for c in cab if c["route_length_m"]]
    total_len = sum(float(c["length_with_margin_m"]) for c in routed)
    nofit = bs["nofit"]
    # K1 and K2 as the build reports them: the part, whether it was placed and fits (None: not placed), and the note
    k1k2 = ["%s: %s%s" % (v.get("part", name), {True: "fits", False: "does not fit", None: "not placed"}[v.get("fits")],
                         " (%s)" % v["note"] if v.get("note") else "") for name, v in bs["k1k2_options"].items()]
    cov_bom = PAGE_BOM if not not_regenerated(("bom_coverage.csv",)) else PREV_BOM
    an_state = (" of the %s model, not regenerated for this snapshot" % PREV_SNAP) if not_regenerated(("analysis_summary.json",)) else ""
    docs = load_yaml(os.path.join(HERE, "facts.yaml"))["documents"]
    body = (
        '<p>The shared model draws every onboard Option A line of BOM %s that it has a geometry or position source for. '
        'Positions come from datums.yaml (%s), sensor_frames.yaml and the section B facts through '
        '<code>scripts/roadmap_model/build.py</code>; nothing is placed by hand. A part without a position source is drawn '
        'provisional with a label; parts the model proposes (front bay, rear zone, harness, fasteners) are marked proposed.</p>'
        % (cov_bom, E(an.get("datums_revision", "2026-11-01.c"))) +
        "<p><b>Coverage:</b> %d BOM records, %d onboard for Option A by the model rule (rows off the robot, Option B rows, quantity 0 and "
        "the fallback lift excluded); %d onboard lines drawn, %d not drawn (a line is not drawn when no outline or position is confirmed; "
        "its reason is in bom_coverage.csv). Model quantity differs from the BOM quantity on: %s.</p>"
        % (len(cov), len(on), drawn, len(on) - drawn, E(", ".join(qmis)) or "none") +
        table(["Class (onboard lines)", "Lines"], rows) +
        "<p><b>Mass and centre of mass</b>%s (coverage roll-up, MEC-001 from the CAD volume as steel, %.1f kg): %.1f kg against the 120 kg cap. "
        "COM at L1000 x %.0f, y %.0f, z %.0f mm; at L1350 z %.0f mm. Static tip-over margins to the castor polygon: fore %.0f, aft %.0f, lateral %.0f mm; "
        "maximum deceleration before tip-over %.1f m/s² at L1000 and %.1f m/s² at L1350 (fore), %.1f m/s² lateral at L1350. "
        "Drive pair load by the lever rule %.0f kg (rating 120 kg per pair).</p>" % (
            an_state, an["steel_chassis_kg"], m["L1000"]["mass"], m["L1000"]["com"][0] * 1000, m["L1000"]["com"][1] * 1000, m["L1000"]["com"][2] * 1000,
            m["L1350"]["com"][2] * 1000, st["L1000"]["margin_fore_m"] * 1000, st["L1000"]["margin_aft_m"] * 1000, st["L1000"]["margin_lat_m"] * 1000,
            st["L1000"]["a_max_fore"], st["L1350"]["a_max_fore"], st["L1350"]["a_max_lat"], ld["L1350"]["drive_pair_kg"]) +
        "<p><b>Front electronics bay</b> (one layout, owner correction A2): %s, %d parts placed, not placed: %s; see the front bay section below.</p>" % (
            E(bs["front_bay"]["single"]["fit"].get("layout", "")), bs["front_bay"]["single"]["fit"]["placed"], E(", ".join(bs["front_bay"]["single"]["fit"]["not_placed"])) or "none") +
        "<p><b>Rear section</b> (owner correction A1 and the receiver position of 2 Nov 2026): 8 x LF105 upright, 4 per side pocket (8S); power electronics on "
        "the MEC-006 plate above the space reserved for a wireless charging receiver (not fitted), underside 122 mm above the floor, with a second level "
        "allowed for the BMS and PWR-017 and nothing above a fuse. Not placed: %s (geometry issue %s). K1 and K2: %s.</p>"
        % (E(", ".join(nofit)) or "none", gi("Rear layout"), E("; ".join(k1k2))) +
        "<p><b>Harness:</b> %d cables in %d named harnesses (W01 to W09), %d on supported routes (%.1f m with the 10 %% service margin); "
        "%d partly routed or not routed (endpoint not placed, no compliant passage in the rear layout, or a lift or upper-body cable: see below and "
        "the geometry issues). Routes run along the floor, the side panels and the uprights, branch inward at each consumer and cross the drive "
        "section on the two over-wheel guards. %d tie points at 150 mm or less "
        "and within 50 mm of every connector and branch, %d grommets or split entries. Lift and upper body (harnesses W08 and W09), owner decision of "
        "7 Dec 2026: the cable channels beside the lift are cancelled (the two lift cable openings left and right of the lift, DP-LIFT-L and DP-LIFT-R, "
        "the sleeve on the static column and the trunk under the adapter plate of the 9 Nov 2026 model) and all cables enter from the rear. Shown: the "
        "%s (%d links, R %.0f mm); cable route at the rear as in the CAD; not routed in this model. Labels at both ends of every cable. "
        "<b>Fasteners:</b> %d schedule rows (named and proposed), the start of MEC-014; small parts load with High quality only.</p>" % (
            len(cab), len(hr.get("harnesses", [])), len(routed), total_len, len(cab) - len(routed), len(hr.get("ties", [])), len(hr.get("grommets", [])),
            E(hr["chain"]["type"].split(" (")[0]) if hr.get("chain") else "-", hr["chain"]["links"] if hr.get("chain") else 0,
            hr["chain"]["R"] * 1000 if hr.get("chain") else 0, len(fas)) +
        harness_table(hr, cab) +
        "<p>Files: %s, %s, %s, %s, %s, %s, %s; layout STEP for SolidWorks: %s.</p>" % (
            A("model/bom_coverage.csv", "bom_coverage.csv"), A("model/fastener_schedule.csv", "fastener_schedule.csv"),
            A("model/cable_list.csv", "cable_list.csv"), A("model/harness_routes.json", "harness_routes.json"),
            A("model/harness_cad_changes.csv", "harness_cad_changes.csv"), A("model/assembly_sequence.csv", "assembly_sequence.csv"),
            A("model/geometry_issues.csv", "geometry_issues.csv"),
            A("model/export/openamrobot2_layout.step", "openamrobot2_layout.step") + " (the layout of 9 Nov 2026, not regenerated: it still contains "
            "the parts that are no longer fitted)"))
    return section("model3d", "3D model: BOM coverage, front bay, rear zone and harness", body,
                   "roadmap model build of %s (scripts/roadmap_model), BOM %s (Hardware BOM sheet, Option A quantities), %s, %s"
                   % (BUILD, cov_bom, E(str(docs["datums"]).split(" (")[0]), E(str(docs["sensor_frames"]))))


def mech_section():
    di = json.load(open(os.path.join(MODEL, "design_intent", "index.json")))
    di = di if isinstance(di, list) else di["items"]
    names = {"tof_mount": "a. TF-Luna mounts, front and rear", "ultrasonic_mount": "b. Ultrasonic ranger mounts (4), drawn for the MB7060 of the 9 Nov 2026 design", "gemini_mount": "c. Gemini 336L mount",
             "zed_bracket": "d. ZED Mini bracket on the post top", "getac_pocket": "e. Getac ZX80 pocket and light-bar plate",
             "lift_base_plate": "f. Lift base plate on the centre-frame arch", "adapter_post": "g. One-piece adapter plate with the rear extension, HFS6-60120 post, upright, stiffener",
             "rear_estop_housing": "h. Second E-stop housing on the adapter plate, button up (A5)", "motor_bracket": "i. Hub motor shaft-flat brackets", "lift_sensor_set": "j. Lift stop sensor set on the column rear face (A6 of 2 Nov 2026; not fitted since 26 Nov 2026)",
             "battery_tray": "k. Battery tray"}
    rows = []
    for d in di:
        status = d.get("status", "design intent") + ("; CAD exists for the fixed-angle version" if d.get("existing_cad") else "")
        if d["item"] == "ultrasonic_mount":
            status += ("; superseded: BOM %s fits MB1240 rangers and a new retention frame (MEC-011), and the MEC-021 lock nut is not fitted"
                       % PAGE_BOM)
        src = "%s, %s, %s mm; %s" % ("design_intent/%s.step" % d["files"][0]["variant"], d.get("method", ""), d.get("thickness_mm", ""), d.get("existing_cad") or "no CAD in openamr-platform-hw or openamr-upperbody-hw")
        rows.append([E(names.get(d["item"], d["item"])), E(d.get("bom", "")), E(status), E(src), E(d.get("next_step", "CAD owner to model from the design intent")), OWNER])
    rows.append([E("Layout STEP of the whole robot"), "", E("design intent"), E("export/openamrobot2_layout.step: design-intent solids plus one box per drawn part, named by BOM id, base_footprint. "
                                                                     "The file is the layout of 9 Nov 2026 and was not regenerated: it still contains the parts that are no longer fitted"),
                 E("open in SolidWorks as the skeleton for M-02 to M-09"), OWNER])
    rows.append([E("M-09 positions (Getac, light, second E-stop)"), "UI-001, AUX-001, SAF-001", E("not started; superseded on 7 Dec 2026: these positions follow the full-robot CAD of 6 Dec 2026"),
                 E("placeholders from datums.yaml; no CAD commit since 16 Oct (6c32fba)"), E("state of 9 Nov 2026: confirm the absolute positions; CAD fixes promised 31 Oct are not pushed"), OWNER])
    body = ("<p>Parametric design-intent parts (CadQuery, one script per item in <code>scripts/roadmap_model/design_intent/</code>, change a value and "
            "rerun <code>run_all.py</code>), exported as STEP and STL. They are proposals from B7 and the datasheets, class provisional, not CAD. "
            "Work packages M-02, M-03, M-04, M-05, M-07 and M-09. The STEP and STL files are those generated for the 9 Nov 2026 model; "
            "they were not regenerated for this snapshot, and the status column says where an item is superseded.</p>" + table(["Item", "BOM ID", "Status", "Source", "Next step", "Owner"], rows))
    return section("mechparts", "Mechanical parts (design-intent files of 9 Nov 2026)", body, "M-01 rev19.7, P-03 rev20.2, decisions.yaml 5ed600e, design_intent/index.json (files of 9 Nov 2026, not regenerated)")


FINISH_STATE = "decided 14 Dec 2026; not yet in the drawings and BOM"


def finish_section():
    """Finish table (part group, target colour, state) from the rules of model/finish.json, the one source of the model colours."""
    fin = json.load(open(os.path.join(MODEL, "finish.json"), encoding="utf-8"))
    col, fns = fin["colours"], fin["finishes"]

    def colour(r):
        c = col[r["colour"]]
        return ('<span class="sw2" style="background:%s;border-color:#26323a"></span>%s, %s (sRGB %s)'
                % (E(c["srgb"]), E(c["name"]), E(r["finish"]), E(c["srgb"])))
    rows = []
    for name, r in fin["rules"].items():
        for v in r.get("variants", {}).values():
            rows.append([E("%s: %s" % (r["label"], v["label"])), colour(v), E(FINISH_STATE)])
        rows.append([E("%s: %s" % (r["label"], r["parts_label"])), colour(r), E(FINISH_STATE)])
    rows.append([E("Arms, lift profiles, wheels, buttons; base plate"), E("unchanged"), E("unchanged")])
    rows.append([E("Purchased components"), E("their own colour"), E("unchanged")])
    rows.append([E("Logo on the chest"), E("brand orange"), E("decided 14 Dec 2026; not drawn in the model views (no chest plate part and no logo mark file in this repository)")])
    body = ("<p>Target look of the robot, Product Owner decision of 14 Dec 2026. %s Every 3D view, exploded view, still and poster of "
            "the roadmap takes its colours from the four part-class rules of %s; no page sets a colour by hand. Colours are sRGB values "
            "for the screen; no paint code is chosen yet.</p>"
            % (E(fin["scheme"]["state"]), A("model/finish.json", "model/finish.json"))) + table(["Part group", "Target colour", "State"], rows)
    return section("finish", "Finish (colour scheme of 14 Dec 2026)", body, "Product Owner decision of 14 Dec 2026; model/finish.json")


def new_note(rows):
    """Note on the issues that the build of 7 Dec 2026 added (shown while they are in the file)."""
    ids = {r["id"] for r in rows}
    if "GI-167" not in ids:
        return ""
    return ('<p class="small mute">New in the build of 7 Dec 2026 and not yet reviewed by their owners: GI-167 to GI-182. '
            "GI-167 to GI-170 are four cables for which the router finds no compliant route in the rebuilt model. "
            "GI-171 to GI-175 and GI-059 touch the one-piece front and rear sensor inserts taken from the CAD of 6 Dec 2026; the model keeps the "
            "camera, ranger and ultrasonic mounts as regions of those inserts, so an overlap between two regions of the same insert may be an "
            "artefact of that representation and not a clash.</p>")


def issues_section():
    rows = list(csv.DictReader(open(os.path.join(MODEL, "geometry_issues.csv"))))
    big = [r for r in rows if r["severity"] in ("blocker", "major")]
    small = [r for r in rows if r["severity"] == "minor"]
    who = lambda h: '<a class="who" href="https://github.com/%s" target="_blank" rel="noopener">@%s</a>' % (E(h), E(h))
    mk = lambda rs: [[E(r["id"]), E(r["severity"]), E(r["parts"]), E(r["configuration"]), E(r["measured"]), E(r["limit"]), E(r["suggested_fix"]), who(r["owner"])] for r in rs]
    head = ["ID", "Severity", "Parts", "Configuration", "Measured", "Limit", "Suggested fix", "Owner"]
    c = collections.Counter(r["severity"] for r in rows)
    body = ("<p>Generated from %s by <code>scripts/roadmap_model/analyse.py</code> on the shared model: interference of all part pairs at L1000, L1175 and "
            "L1350, bp000 and bp050, hp15 to hp35 and both Getac positions; a single-joint arm sweep through the URDF limits at 10 deg steps at L1000 and "
            "L1350; the Gemini 336L and ZED Mini views and the LiDAR plane; mass, stability, the TZBOT receiver, service access and the K1/K2 fit. "
            "Box parts are tested exactly, meshes on 0.75 mm surface samples. %d blocker, %d major, %d minor.</p>" % (A("model/geometry_issues.csv", "geometry_issues.csv"), c["blocker"], c["major"], c["minor"]) +
            new_note(rows) +
            table(head, mk(big)) + "<details><summary>%d minor issues</summary>%s</details>" % (len(small), table(head, mk(small))) + closed_html())
    return section("geoissues", "Geometry and hardware issues", body, "roadmap model analysis of %s; B8 simulation findings of 29 Oct 2026" % BUILD)


def conflicts_section():
    C = load_yaml(os.path.join(HERE, "conflicts.yaml"))
    rows = [[E(c["item"]), E(c["a"]), E(c["b"]), E(c["status"])] for c in C["conflicts"]]
    body = ("<p>Where documents disagree, the newer explicit owner decision is shown and the conflict is listed here with the decision "
            "it needs. Where a repository disagrees with the documents in force, the document wins unless the repository change is later. "
            "The first %d rows are those of the refresh of 7 and 8 Dec 2026 and of the audit of 8 Dec 2026 (BOM 7.17-F, the procurement BOM of 7 Dec 2026, the full-robot CAD of 6 Dec 2026, the firmware under review and the owner decisions of "
            "26 Nov to 8 Dec 2026 against P-03 rev20.6, the decisions register and the software datums); the rows after them are the record "
            "of 9 Nov 2026 and earlier. A row that an owner decision of 7 or 8 Dec 2026 settled starts with \"decided 7 Dec 2026\" or \"decided 8 Dec 2026\" and names the "
            "documents that are to follow; it stays listed until they do.</p>"
            % open(os.path.join(HERE, "conflicts.yaml"), encoding="utf-8").read().split("# 9 Nov 2026 and earlier")[0].count("\n  - {item:")
            + table(["Item", "One source says", "The other says", "State, and what is needed or to follow"], rows))
    return section("conflicts", "Conflicts between sources", body,
                   "BOM 7.17-F and its drawings (3 Dec 2026), " + PROC_BOM + ", owner decisions of 26 Nov to 8 Dec 2026, P-03 rev20.6, E-01 rev1.8, M-01 rev19.10, "
                   "BOM Issue 7.15, decisions.yaml 87c8486, repository heads as read on 8 Dec 2026")


def decisions_section():
    an = json.load(open(os.path.join(HERE, "analysis_summary.json")))
    ep = an["estop"]
    pl = an["lift_base_plate"]
    tz = an["tzbot"]
    ic = an["intended_contacts"][0]
    lp = load_yaml(os.path.join(HERE, "facts.yaml"))["lift_plate"]
    # A5 second E-stop
    ep = an["estop"]
    t_estop = table(["Position", "Actuator centre at L1000 / L1175 / L1350 (m)", "0.90 to 1.50 m at every stop", "Arms (valid poses)", "Cable"],
                    [[E(ep["position"]), E(" / ".join("%.3f" % v for v in ep["actuator_centre_m"].values())), E("yes" if all(0.90 <= v <= 1.50 for v in ep["actuator_centre_m"].values()) else "no"),
                      E("clear" if not any("second_estop" in k for k in an["sweep"]) else "hit"), E(ep["cable"])]])
    # B3 load check
    rows = []
    for c in pl["cases"]:
        rows.append([E(c["case"]), E(c["bp"]), "%.1f" % max(c["bolt_tension_per_bolt_N"].values()), "%.1f" % c["bolt_shear_per_bolt_N"], "%.2f" % c["bolt_utilisation"],
                     "%.2f" % c["rivet_nut_pull_through_utilisation"], "%.0f (%.2f)" % (c["plate_stress_MPa"], c["plate_utilisation"]),
                     "%.0f (%.2f)" % (c["arch_sheet_stress_MPa"], c["arch_sheet_utilisation"]), "%.3f" % c["plate_deflection_at_column_front_mm"], "%.2f" % c["column_tilt_deg"]])
    t_plate = table(["Load case", "Plate hole set", "Bolt tension (N, worst)", "Bolt shear (N)", "Bolt (EN 1993-1-8)", "Rivet-nut pull-through", "Plate stress MPa (Rp0.2 255)", "Arch sheet stress MPa (fy 235)", "Plate deflection at the column front (mm)", "Column tilt (deg)"], rows)
    ab = pl["above_plate"]
    mu = pl["max_utilisation"]
    ok = max(mu.values()) <= 0.67
    # A1 rear section and the prepared receiver
    rl = tz["rear_layout"]
    me = rl["measured"]
    t_dim = table(["Dimension", "CAD v0.2 (base GLB), the reference (A9)"], [
        [E("between the two side walls (inner faces)"), "%.0f mm" % me["between_side_walls_mm"]],
        [E("between the rear top-cover supports (inner faces)"), "%.1f mm" % me["between_supports_mm"]],
        [E("rear panel inner face to the edge of the central arch"), "%.0f mm (supports %.0f mm deep)" % (me["rear_panel_to_arch_mm"], me["support_depth_from_rear_panel_mm"])],
        [E("side pocket across (side-wall width - 150) / 2, minus the 20 mm margin"), "%.0f mm (%.0f mm before the margin)" % (rl["pocket_free"]["y_mm"], rl["pocket_free"]["y_formula_mm"])]])
    t_rx = table(["Rear body", "Clearance to the receiver (mm)", "Inside the metal-free frame (20 mm on the sides, 15 mm above)"],
                 [[E(k), "%.1f" % v, "yes" if v < 20 else "no"] for k, v in tz["position"]["clearance_to_rear_bodies_mm"].items()])
    body = (
        "<p>Decisions of 2 Nov 2026 by the robot owner, to be entered in P-03 and M-01. Values below are generated by "
        "<code>scripts/roadmap_model/analyse.py</code>, <code>rear_layout.py</code>, <code>front_bay.py</code> and <code>lift_plate_check.py</code>.</p>"
        "<h3>Wheel and axle (B1)</h3><p>The drive wheels are rubber, radius 0.100 m, with the axle (base_link) at 0.098 m: the 2 mm is intended tyre "
        "compression under load and levels the rigid chassis, which has no suspension. The model shows it as an intended contact (wheel-to-floor overlap "
        "%.1f mm, limit 2 mm), not as a conflict.</p>" % ic["overlap_mm"] +
        "<h3>Second E-stop (A5)</h3><p>One position: on top of the adapter plate (the moving plate on the lift carriage that carries the post and the arms), "
        "centred in y, in the free part of the plate behind the post, above the column; button facing up in a small housing on the plate, so the contact "
        "blocks sit above the plate (design_intent/rear_estop_housing). The cable runs through the plate into the lift cable chain with the arm cables. "
        "Arm reach checks use only physically valid poses: inside the joint limits, no self-collision, motion stopped at the first contact with the robot body; only contacts that a valid pose produces are reported.</p>" + t_estop +
        "<h3>Lift base plate (B3)</h3><p>One 10 mm 6082-T6 plate, %.0f x %.0f mm, on the top of the centre-frame arch (top 304 mm). The arch top (2 mm "
        "S235JR, CAD MMP.04.00.00.000) carries 8 x M8 blind rivet nuts in two patterns: 120 x 100 mm (x +/-0.060, y +/-0.050) and 190 x 300 mm "
        "(x +/-0.095, y +/-0.150); the plate uses the inner one and is bolted from above with 4 x ISO 4762 M8 x 25 class 8.8 through the arch top sheet into "
        "the backing plate (GI-082 fix, decision D-21: a tapped steel plate if the mechanical owner confirms the space, else 5 mm S235 with press-in nuts). The DOLD column "
        "stands forward of the arch centre on the plate. Decision D-20: the foot is fixed from above through its four tab holes (260 x 30 mm) with 4 x DIN 7984 "
        "M8 x 14 8.8, no washer, medium threadlocker, into M8 tapped through the plate (9.5 mm engagement), with hole sets for bp000 (x 0.060) and bp050 "
        "(x 0.110); the 224 x 40 mm pattern is DOLD-internal. Length: the foot ends plus 10 mm at each end (x -0.090 to 0.260). Assembly: the column onto the "
        "plate from above, on the bench; then the plate onto the arch from above. Machining only after the DOLD drawing and a dry fit (designed, not built). The column front overhangs the arch front wall by %.0f mm at bp050 (%.0f mm at bp000).</p>" % (
            lp["size"][0] * 1000, lp["size"][1] * 1000, pl["overhang"]["bp050"]["column_front_ahead_of_arch_front_wall_m"] * 1000,
            pl["overhang"]["bp000"]["column_front_ahead_of_arch_front_wall_m"] * 1000) +
        "<p>Load check (above the plate %.1f kg, COM x %.3f, z %.3f m at L1350; braking at %.2f m/s2, the tip-over limit at L1350; arms at full forward "
        "reach with 2 x 4.1 kg: %.1f kg, COM x %.3f, z %.3f m). Sources: 6082-T6 Rp0.2 255 MPa (EN 485-2), S235JR fy 235 MPa (EN 10025-2), M8 8.8 "
        "Ft,Rd %.1f kN and Fv,Rd %.1f kN, rivet-nut flange pull-through Bp,Rd %.1f kN (EN 1993-1-8 Table 3.4). Largest utilisation: bolts %.2f, rivet-nut "
        "pull-through %.2f, plate %.2f, arch top sheet %.2f; column tilt up to %.2f deg. %s</p>" % (
            ab["L1350"]["mass_kg"], ab["L1350"]["com_m"][0], ab["L1350"]["com_m"][2], pl["decel_m_s2"], pl["arms_forward"]["mass_kg"], pl["arms_forward"]["com_m"][0],
            pl["arms_forward"]["com_m"][2], pl["cases"][0]["bolt_Ft_Rd_kN"], pl["cases"][0]["bolt_Fv_Rd_kN"], pl["cases"][0]["Bp_Rd_kN"], mu["bolt_utilisation"],
            mu["rivet_nut_pull_through_utilisation"], mu["plate_utilisation"], mu["arch_sheet_utilisation"], pl["max_column_tilt_deg"],
            "The load path goes into the arch with margin." if ok else "The 2 mm arch top sheet is the limit: it is over its yield in the worst case. Decided fix (A7, D-21): through-bolts with a backing plate under the arch top sheet (tapped plate or 5 mm S235 with press-in nuts, the mechanical owner confirms); drawing pending (%s)." % gi("Lift base plate MEC-019")) + t_plate + lift_rear_html(an) +
        "<h3>TZBOT WCM-500-24 receiver, prepared in 2.0, installed later (A1)</h3><p class=\"note\">Wireless charging with the TZBOT WCM-500-24 is prepared in OpenAMRobot 2.0: the receiver position at the rear panel on the centre line, the base-sheet cut-out and the charge wiring are in the design; the receiver unit is installed later. Manual charging through the SB50 connector works at any time. Docking for wireless charging will approach the station, turn 180 degrees and reverse onto the transmitter.</p>"
        "<p>Prepared in 2.0 (class \"prepared, installed later\"): the base-sheet cut-out, the F-CHG 30 A charge branch, the KCHG charge relay and the start and fault lines to the controller (CBL-P31). "
        "Manual charging through SB50 with the Daly 28.4 V / 20 A charger (PWR-005) stays available.</p>"
        "<p>Receiver (manual V2.5, 170 x 150 x 52 mm, about 1.5 kg; installed later) 170 mm along x and 150 mm across y, centred on the long axis, "
        "x %.3f to %.3f, as close to the rear panel inner face as possible without touching the rear TF-Luna, the rear MB7060s, their mounts or the rear "
        "panel flange; bottom 50 mm above the floor (2 mm below the base sheet). The metal-free frame (20 mm on the sides, 15 mm above) and the base-sheet cut-out are drawn; no transmitter "
        "is drawn. Charging gap with a 52 mm floor transmitter: %.0f mm (to solve before the receiver is installed, %s).</p>" % (
            tz["position"]["x_m"][0], tz["position"]["x_m"][1], tz["floor_gap"]["gap_mm"], gi("TZBOT receiver / floor transmitter")) + t_rx + t_dim +
        "<p>Cells: 4 + 4 LF105 upright (%s, tray %s mm); clear of the side-panel return flanges: %s (%s).</p>" % (
            E(rl["pockets"].get("arrangement", "")), " x ".join("%.0f" % v for v in rl["pockets"].get("tray_mm", [])), "yes" if rl["pockets"].get("clears_flanges") else "no", gi("Rear side pockets")) +
        rear_a9_html())
    body = ("<p class=\"banner phys\">Dated record of the owner decisions of 2 Nov 2026 as analysed for the 9 Nov 2026 model. Superseded since, by "
            "the owner decisions of 26 and 28 Nov 2026 carried in BOM " + PAGE_BOM + ": the lift stop sensors and the flag rod (A6) are not fitted; "
            "the rear section no longer holds the safety relay unit, the contactors or the 24 V converters; the wireless charging "
            "receiver is not fitted and only its space stays reserved. The owner decision of 7 Dec 2026 (the upper body follows the latest "
            "full-robot CAD, today the CAD of 6 Dec 2026) supersedes the second E-stop seat (A5) and the tablet and head camera positions "
            "of this record where that CAD differs. The wheel, lift base plate and battery decisions stand.</p>" + body)
    return section("decisions", "Owner decisions of 2 Nov 2026: wheels, second E-stop, lift base plate, lift sensors, rear section, wireless charging", body,
                   "owner decisions of 2 Nov 2026; roadmap model analysis; CAD MMP.04.00.00.000 and the full assembly STEP (openamr-platform-hw main)")


def lift_rear_html(an):
    """A6: lift stop sensors on the rear face of the static column, the one-piece adapter plate with its rear extension, the flag rod."""
    lr = an["lift_rear"]
    if "removed" in lr:   # owner decision of 7 Dec 2026 (and hardware rev23): no lift stop sensors and no flag rod
        return "<h3>Lift stop sensors and flag rod (A6)</h3><p>Removed: %s. Hardware rev23 has no lift stop sensors either.</p>" % E(lr["removed"])
    L = lr["layout"]
    f = load_yaml(os.path.join(HERE, "facts.yaml"))["lift_rear"]
    cl = lr["clearances_mm"]
    worst = {}
    for nm, d in cl.items():
        for k, v in d.items():
            if v is None:
                worst.setdefault(k, (None, "all stops"))
            elif worst.get(k, (None,))[0] is None or v < worst[k][0]:
                worst[k] = (v, nm)
    t = table(["Part", "Smallest clearance to the rod, flag and corner bracket over L1000 to L1350 (mm)", "At"],
              [[E(k), "more than 50" if v[0] is None else "%.1f" % v[0], E(v[1])] for k, v in sorted(worst.items())])
    return ("<h3>Lift stop sensors and flag rod (A6)</h3><p>The three M12 inductive sensors sit on the rear face of the static DOLD column (x %.3f m), "
            "centred in y, at z %s mm; their SICK DOL-1204-G02M cables run down the static column. The flag (%s mm) moves with the adapter plate, %.0f mm "
            "off the sensor faces, on a 20 x 20 mm rod L%.0f bolted with M5 under the plate extension and a corner bracket. The adapter plate is one part, "
            "6082-T6, %.0f x %.0f x %.0f mm (x %.3f to %.3f m on the carriage), %.0f mm behind the column rear face: the extension length is the sum of the "
            "sensor face, the %.0f mm flag gap, the %.0f mm rod clearance, the rod and the %.0f mm bolt edge distance. No separate rod bracket. The plate is no "
            "longer flush with the column rear face (P-03 rev20.1 item 25 D2: intended pending difference). Rod bottom at L1000: %.0f mm above the floor, "
            "%.0f mm above the top cover. The E-stop housing is %.0f mm from the rod mount area.</p>" % (
                f["column_rear_x"], " / ".join("%.0f" % (z * 1000) for z in f["sensor_z"]), " x ".join("%.0f" % (v * 1000) for v in f["flag"]), f["gap"] * 1000,
                f["rod"]["len"] * 1000, L["plate_len"] * 1000, L["plate_width"] * 1000, L["plate_t"] * 1000, L["plate_rear_x"], L["plate_rear_x"] + L["plate_len"],
                L["extension"] * 1000, f["gap"] * 1000, f["rod_clear"] * 1000, f["bolt_edge"] * 1000, lr["rod_bottom_L1000_mm"], lr["rod_bottom_above_cover_L1000_mm"],
                lr.get("estop_to_rod_mount_mm", 0)) + t)


def rear_a9_html():
    """Rear power module (rear_power.py): levels, the 25 mm² main path and busbars, the adaptations of the owner report, the trays."""
    bs = json.load(open(os.path.join(HERE, "build_summary.json")))
    g = bs.get("gi080", {})
    lv = g.get("levels", {})
    t = table(["Path element", "Kind", "Length (mm)", "90 degree bends", "Section / legs"],
              [[E(m["id"]), E(m["kind"]), "%.0f" % m["polyline_mm"], str(m["bends_90"]), E(m.get("section", "legs " + " / ".join("%.0f" % v for v in m.get("legs_mm", []))))]
               for m in g.get("main_path", [])])
    ta = table(["Part", "Owner report rev 2", "Model", "Measured reason"], [[E(a["part"]), E(a["owner_report"]), E(a["model"]), E(a["reason"])] for a in g.get("adaptations", [])])
    fit = g.get("fit", {})
    tc = bs.get("battery_trays", {})
    return ("<h3>Rear power module (rear power owner report rev 2)</h3><p>Explicit layout in <code>scripts/roadmap_model/rear_power.py</code> (proposed; "
            "catalogue outlines to verify). Levels: receiver top %s mm, %s mm gap (owner decision of 3 Nov 2026), G10 power plate underside %s mm; stud and "
            "busbar plane %s mm; FB-B shelf %s mm; FB-A shelf %s mm at the rear panel; cover %s mm in the flat part. Everything inside the receiver metal-free zone is "
            "non-metallic (warning to verify with TZBOT): %s. Parts placed: %s; clashes below 5 mm: %s.</p>" % (
                lv.get("receiver_top_mm"), lv.get("gap_mm"), lv.get("plate_underside_mm"), lv.get("main_line_mm"), lv.get("fbb_shelf_mm"), lv.get("fba_shelf_mm"),
                lv.get("cover_flat_mm"), E(", ".join("%s %.1f mm" % (n["part"], n["gap_mm"]) for n in fit.get("within_20mm_of_receiver", []))),
                "all" if not g.get("final_nofit") else E(", ".join(g["final_nofit"]) + " not placed"), E(", ".join(fit.get("clashes", [])) or "none")) + t +
            "<p>Adaptations of the owner report, each with its measured reason:</p>" + ta +
            "<p>Battery: two removable trays (4 + 4 LF105), joined by the keyed, touch-protected main connector PWR-018 on the 8S series link; the "
            "cells go in from above with the cover off (%s); the trays come out after PWR-018 and the tray leads (DP-TRAY-L, DP-TRAY-R) are unplugged; nothing "
            "sits on the cells (%s).</p><p>Side-panel return flanges: decided fix (A9), notch the flanges at x -0.275 to -0.133 m; CAD pending (%s).</p>" % (
                "yes" if tc.get("cells_from_above") else "no", "yes" if tc.get("nothing_on_cells") else "no", gi("Rear side pockets")))


def closed_html():
    """Closed issue IDs (scripts/roadmap_model/issue_ids.yaml; IDs are stable and never renumbered)."""
    c = json.load(open(os.path.join(HERE, "analysis_summary.json"))).get("closed_issues", [])
    return ("<p><b>Closed issue IDs</b> (IDs are stable across reruns and never renumbered; new issues get new IDs): %s.</p>" %
            "; ".join("%s %s (%s)" % (E(x["id"]), E(x["key"].split("|", 1)[1]), E(x["reason"])) for x in c)) if c else ""


def gi(prefix):
    """ID of the geometry issue whose parts start with prefix (IDs are assigned by analyse.py)."""
    for r in csv.DictReader(open(os.path.join(MODEL, "geometry_issues.csv"))):
        if r["parts"].startswith(prefix):
            return r["id"]
    return "?"


def frontbay_section():
    bs = json.load(open(os.path.join(HERE, "build_summary.json")))
    f = bs["front_bay"]["single"]["fit"]
    t = table(["Layout", "Parts placed", "Not placed", "Margin to the cover (mm)", "Parts in the scan band", "Smallest gap (mm)"],
              [[E(f.get("layout", "")), str(f["placed"]), E(", ".join(f["not_placed"]) or "none"), "%.1f" % f["cover_margin_mm"], E(", ".join(f["scan_band_parts"]) or "none"), "%.1f" % f["min_gap_mm"]]])
    zones = "; ".join("%s: %s" % ({"A_lower": "lower plate", "A_upper": "upper shelf", "A_din": "DIN carrier", "bay": "plate"}.get(k, k), ", ".join(v)) for k, v in f["by_zone"].items())
    body = ("<p>One layout, no options (owner correction A2, 2 Nov 2026; to be entered in P-03 and M-01). The receiver is no longer at the front, so the "
            "MEC-005 plate lies on the base sheet and every front-bay part uses the full height up to the cover underside (0.290 m), clear of the LiDAR, its "
            "scan plane 222.05 mm +/-5 mm in the open sector, the Gemini 336L, the ultrasonic ranger and TF-Luna bodies, the E-stop and RESET bodies and the lift-plate "
            "top-access rule, with 10 mm air gaps around converters and top access to every fuse and terminal block. One plate is tried first; a second tier "
            "is used only because one plate does not take every part. The Jetson does not sit on bracket MMP.04.00.00.002; the EV_ICM-42688-P stays at "
            "imu_link with nothing heavy or vibrating on its bracket. Catalogue outlines and their sources are in <code>scripts/roadmap_model/parts.yaml</code> "
            "and <code>front_bay.py</code>.</p>" + t + "<p>Zones: %s.</p>" % E(zones))
    return section("frontbay", "Front bay: one layout (roadmap model, owner correction of 2 Nov 2026)", body, "front_bay.py; owner correction A2 (2 Nov 2026); P-03 rev20.2, E-01 rev1.6; layout of the roadmap model build of %s" % BUILD)


def parity_section():
    ps = json.load(open(os.path.join(HERE, "parity_summary.json")))
    ms = json.load(open(os.path.join(HERE, "mass_summary.json")))
    src = ps["sources"]
    srcs = ", ".join("%s %s" % (v["repository"].split("/")[-1], v["commit"][:7]) for v in src.values())
    rows = [[E(x)] for x in ps["out_list"]]
    pend = [[E(x)] for x in ps["pending_list"]]
    tot = ms["totals"]
    body = ("<p><b>Goal:</b> the roadmap becomes a renderer of the expanded combined_robot.xacro (openamr-upperbody-sw) at a pinned commit, with no "
            "hand-typed dimensions in model.js. One geometry, two presentations. URDF only: physics, inertials, collisions, ros2_control, MoveIt, Gazebo. "
            "Roadmap only: finishes, labels, exploded offsets, BOM classes, harness, fasteners, design-intent parts; a roadmap-only part always attaches to a "
            "URDF link with an offset.</p><p><b>Phases:</b> 1) warn-only parity report (this update); 2) URDF-to-GLB renderer plus an overlay file keyed by "
            "URDF link name; 3) the parity check fails CI above 0.5 mm, and the frozen fixture in openamr-upperbody-sw is removed; 4) the combined model "
            "feeds the lift joint, limits, mass, COM, collision reports and recorded MoveIt trajectories into the roadmap, and the roadmap feeds BOM masses, "
            "visual-only detail links and confirmed design-intent datums back.</p>"
            "<p><b>Phase 1 result</b> (combined model expanded with pip xacro and a minimal ament index at %s; bp000 and bp050, L1000, L1175 and L1350, hp30, "
            "arms at zero; tolerance 0.5 mm and 0.2 deg): %d mapped items, <b>%d matched</b>, <b>%d out of tolerance</b>, %d intended pending differences "
            "(%d mapped, %d roadmap-only), %d URDF links without a roadmap part, %d roadmap-only parts attached to URDF links. Report: %s; map: "
            "<code>scripts/roadmap_model/link_map.yaml</code>. CI runs it as a warning.</p>" % (
                E(srcs), ps["mapped_items"], ps["matched"], ps["out_of_tolerance"], ps["pending"], ps["pending_mapped"], ps["pending_roadmap_only"],
                ps["unmapped_urdf"], ps["roadmap_only"], A("model/parity_report.csv", "parity_report.csv")) +
            "<details><summary>Out of tolerance (%d)</summary>%s</details>" % (len(rows), table(["URDF link / roadmap part"], rows)) +
            "<details><summary>Intended pending differences (%d)</summary>%s</details>" % (len(pend), table(["Item and reason"], pend)) +
            "<p><b>Mass:</b> the combined model carries %.1f kg in total (base URDF %.1f kg); the roadmap model from BOM Issue 7.15 carries %.1f kg, COM "
            "(%.3f, %.3f, %.3f) m at L1000 and z %.3f m at L1350 (estimate, every part once from mass_ledger.yaml; designed, not weighed). %s gives the per-link masses that "
            "openamr-platform-sw and openamr-upperbody-sw read for every link with mass.</p>" % (
                ms["comparison"]["combined_model_total_kg"], ms["comparison"]["base_urdf_kg"], tot["L1000"]["mass_kg"], tot["L1000"]["com_m"][0], tot["L1000"]["com_m"][1],
                tot["L1000"]["com_m"][2], tot["L1350"]["com_m"][2], A("model/mass_export.yaml", "mass_export.yaml")))
    return section("parity", "Roadmap vs combined model", body, "combined_robot.xacro expanded at %s; scripts/roadmap_model/parity.py" % E(srcs))


def main():
    s = open(PAGE, encoding="utf-8").read()
    secs = [decisions_section(), frontbay_section(), model_section(), finish_section(), mech_section(), issues_section(), parity_section(), conflicts_section()]
    s = re.sub(r"<!--GEN:(\w+)-->.*?<!--/GEN:\1-->", "", s, flags=re.S)
    anchor = s.index('<section class="card" id="hwdrift">')
    end = s.index("</section>", anchor) + len("</section>")
    s = s[:end] + "".join(secs) + s[end:]
    s = state_notes(s)
    open(PAGE, "w", encoding="utf-8").write(s)
    print("hardware.html sections written")


if __name__ == "__main__":
    main()
