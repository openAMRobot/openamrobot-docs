#!/usr/bin/env python3
"""Build the roadmap data pack of hardware rev 4.6 (folder rev46/) from the public hardware package.

  python3 rev46_pack.py PACKAGE_DIR [--out rev46] [--cables CABLE_ROUTE_LIST.csv] [--kit KIT_BOXES.csv --kit-step KIT.step]
                        [--title "rev 4.6 issue 7 of 28 Dec 2026"] [--commit FULL_COMMIT_ID]

PACKAGE_DIR is the unpacked public package as published in openamr-platform-hw
(mechanical/cad/OpenAMRobot_2.0_rev4.6), --commit the commit of that repository that holds it. Nothing is read from
anywhere else and nothing is changed there.

What the pack holds (the same layout as the rev23 pack that rev23.py read):
  cad/bodies_A1.csv, cad/bodies_B1.csv   every body of the full assembly with its box, ROS frame, metres
  cad/frames_A1.json, cad/frames_B1.json boxes of the LiDAR, the IMU board and the compute unit
  cad/body_counts.json                   bodies per class and configuration
  harness/segment_boxes_ros_A1.json, _B1.json and cable_list_PRELIMINARY_A1.csv, _B1.csv   PRELIMINARY
  bom/sheet_parts.json, printed_parts.json, plates.json   every made part with name, revision, quantity, mass and state
  release/revision_table.csv             the made parts that are new, changed or not released, with their state
  SOURCE.txt                             the package files that were read, with their SHA-256, and the commit

The state of a made part (released, preliminary, hold) is the one of the revision table; a part without a row there is
released (rule of the table and of RELEASE.md in the package). Totals and remarks of the BOM tables are no parts.

The boxes are the bounding boxes of the bodies of the full assembly STEP as the package lists them in its
body manifest. An entry of the manifest without a solid has no box: it is left out, not counted as a body, and named
in SOURCE.txt. CAD frame of the package: X forward, Y up, Z right, millimetres, floor at Y = 0.
ROS frame of the pack: x forward, y left, z up, metres, origin on the floor under the robot centre.
"""
import argparse
import csv
import glob
import hashlib
import json
import os
import re
import sys

FASTENER = re.compile(
    r"(?i)^(screw|washer|spring lock washer|nut\b|hex nut|rivet nut|blind rivet|heat-set insert|wire thread insert|hex standoff"
    r"|hex key|star knob|iso \d|din \d|m\d+(\.\d+)?\s?x\s?\d+|cable tie)")
HARNESS = re.compile(r"^(Cable C\d|Harness bundle)")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def one(pattern, required=True):
    hits = sorted(glob.glob(pattern))
    if not hits:
        if required:
            raise SystemExit("rev46_pack.py: no file matches %s" % pattern)
        return None
    return hits[0]


def read_csv(path, delimiter=","):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=delimiter))


def stem(name):
    return re.sub(r":\d+$", "", name.strip()).strip()


def ros_box(r):
    """CAD box in mm (X forward, Y up, Z right) to the ROS box in m (x forward, y left, z up)."""
    x0, y0, z0, x1, y1, z1 = (float(r[k]) for k in ("xmin", "ymin", "zmin", "xmax", "ymax", "zmax"))
    return [round(v, 4) for v in (x0 / 1000, -z1 / 1000, y0 / 1000, x1 / 1000, -z0 / 1000, y1 / 1000)]


KIT_NAME = "Thor option kit: "   # rev46.py draws the kit bodies whose name starts so


def check_kit(rows):
    """Stop when no body of the kit has the name that rev46.py draws: the B1 view would show no kit and give no message."""
    if rows and not any(r[1] == "option_kit" and r[2].startswith(KIT_NAME) for r in rows):
        raise SystemExit("rev46_pack.py: %d kit bodies, no name starts with '%s': the kit would not be drawn" % (len(rows), KIT_NAME.strip()))


def has_solid(r):
    """False for an entry of the body manifest without a solid: all six box fields are empty. A box with only some fields is an error."""
    empty = [k for k in ("xmin", "ymin", "zmin", "xmax", "ymax", "zmax") if not (r.get(k) or "").strip()]
    if empty and len(empty) < 6:
        raise SystemExit("rev46_pack.py: the box of %s has no value for %s" % (r["body"], ", ".join(empty)))
    return not empty


def step_tables(pkg):
    """Class and colour of a body by its name, from the STEP content lists of the package."""
    cls, col = {}, {}
    for path in sorted(glob.glob(os.path.join(pkg, "01_Full_assembly", "STEP_contents_*.csv"))):
        for r in read_csv(path):
            if not r.get("body"):
                continue
            n = stem(r["name"])
            cls.setdefault(n, r.get("class", ""))
            try:
                rgb = [float(r[k]) for k in ("r", "g", "b")]
            except (KeyError, ValueError):
                continue
            col.setdefault(n, "#%02x%02x%02x" % tuple(max(0, min(255, round(v * 255 if max(rgb) <= 1.0 else v))) for v in rgb))
    return cls, col


def made_part(name, parts):
    """The made part that a body of the manifest is, or None. Words in brackets are remarks.

    Most names begin with the part number ("OAMR2-COV-01 R9 cover"). The manifest also has names with the number inside or
    without a number, where the STEP lists put number and revision in front: "Carrier CAR-01 rev D, compute" is "CAR-01 rev D
    Carrier, compute", "Battery tray left rev C" is "BT-L rev C Battery tray left". Then the revision and all other words
    must be those of the part."""
    head = re.sub(r"\s*[(\[].*$", "", name)
    for p in parts:
        pn = r"(?:OAMR2-)?%s(?![\w-]|\.\w)" % re.escape(p["pn"].replace("OAMR2-", ""))
        rev = (r"\b(?:rev )?%s\b" if re.fullmatch(r"R\d+", p["rev"]) else r"\brev %s\b") % re.escape(p["rev"])
        if not re.search(rev, head):
            continue
        rest = re.sub(rev, " ", re.sub(r"(?<![\w.-])" + pn, " ", head))
        if re.match(pn, head) or words(rest) == words(p["title"]):
            return p
    return None


def words(text):
    return re.findall(r"[\w./-]+", text.lower())


def check_made(cfg, parts, found):
    """Stop when a made part of the configuration has no body, or more bodies than pieces. Returns the parts whose pieces share a body."""
    shared = []
    for p in parts:
        want, have = int(p["qty"]) if p["configuration"] in ("all", cfg) else 0, found.get((p["pn"], p["rev"]), 0)
        if have > want or (want and not have):
            raise SystemExit("rev46_pack.py: %s rev %s has %d piece(s) in the BOM of %s and %d body(ies) in the full assembly" % (p["pn"], p["rev"], want, cfg, have))
        if have < want:
            shared.append("%s rev %s (%d pieces, %d body(ies))" % (p["pn"], p["rev"], want, have))
    return shared


def fastener_types(rows):
    """[type, pieces A1, pieces B1] of the BOM sheet Fasteners. Behind the types the sheet has totals, remarks and a second
    table: these are no fasteners. Stops when the totals of the sheet are not those of its rows."""
    types, totals = [], {}
    for r in rows:
        name, *qty = ((r.get(k) or "").strip() for k in ("Fastener (standard, size)", "Qty A1", "Qty B1"))
        if totals or name == "Types in the model":
            totals.setdefault(name, qty)
        elif name:
            if not all(q.isdigit() for q in qty):
                raise SystemExit("rev46_pack.py: the fastener '%s' has no whole number of pieces" % name)
            types.append([name] + [int(q) for q in qty])
    for name, want in (("Types in the model", [str(len(types)), ""]),
                       ("Pieces per configuration (sum of the rows)", [str(sum(t[i] for t in types)) for i in (1, 2)])):
        if totals.get(name) != want:
            raise SystemExit("rev46_pack.py: fastener sheet, '%s': the sheet says %s, its rows give %s" % (name, totals.get(name), want))
    return types


def classify(name, path, step_cls):
    """Class of a body that is no made part by its name: from the STEP lists, else by the name of a fastener, else purchased."""
    if "Harness PRELIMINARY" in path or HARNESS.match(name):
        return "harness"
    c = (step_cls.get(name) or step_cls.get(name[:60]) or "").lower()
    if c.startswith("fastener"):
        return "fastener"
    if c.startswith("cable"):
        return "harness"
    if c.startswith("printed"):
        return "printed"
    if "sheet metal" in c or c.startswith("base and corner"):
        return "sheet"
    if c.startswith("aluminium") or "plate" in c or "profile" in c:
        return "plate_or_profile"
    return "fastener" if FASTENER.match(name) else "purchased"


def body_class(name, path, step_cls, part):
    """Class of a body. A made part has the class of its BOM table; the STEP lists must not say otherwise."""
    cls = classify(name, path, step_cls)
    if part and cls not in (part["kind"], "purchased"):
        raise SystemExit("rev46_pack.py: the body '%s' is %s by the STEP lists and %s by the BOM" % (name, cls, part["kind"]))
    if not part and cls in ("sheet", "printed", "plate_or_profile"):
        raise SystemExit("rev46_pack.py: the body '%s' is a made part (%s) by the STEP lists, no BOM table has it" % (name, cls))
    return part["kind"] if part else cls


def body_colour(name, part, step_col):
    """Colour of a body in the STEP lists, for a made part also under the name that begins with its number and revision."""
    c = step_col.get(name) or step_col.get(name[:60])
    if not c and part:
        rx = re.compile(r"(OAMR2-)?%s rev %s\b" % (re.escape(part["pn"].replace("OAMR2-", "")), re.escape(part["rev"])))
        c = next((v for n, v in step_col.items() if rx.match(n)), "")
    return c or ""


def is_part_row(r, pn_col):
    """True for a line of a BOM table that is a part: a part number and a whole number of pieces.

    The tables end with totals and remarks, and some remarks begin with a part number. They are no parts: read as parts they
    would be counted, and shown as released, on the hardware page."""
    first = (r.get(pn_col) or "").split()
    if not first or not re.fullmatch(r"[A-Z][A-Z0-9]*[-.][A-Z0-9][A-Z0-9.-]*", first[0]):
        return False
    if not any(isinstance(v, str) and v.strip() for k, v in r.items() if k != pn_col):
        return False
    if not re.fullmatch(r"[1-9]\d*", (r.get("Qty") or "").strip()):
        raise SystemExit("rev46_pack.py: the BOM line of %s has no whole number of pieces: '%s'" % (first[0], r.get("Qty") or ""))
    return True


def part_name(pn, rev, step_names, files):
    """Name of a printed part, whose BOM table has no name column: from the STEP lists ("BT-L rev C Battery tray left (pockets
    for ...)", the words that all its bodies share), else from the file name (<part>_rev_<revision>_<name>)."""
    found = []
    for n in step_names:
        if re.match(r"(OAMR2-)?%s\s" % re.escape(pn), n) and re.search(r"\brev %s\b" % re.escape(rev), n):
            words = re.sub(r"\brev %s\b" % re.escape(rev), " ", re.sub(r"\s*[(\[].*$", "", n)).split()[1:]
            if words:
                found.append(words)
    if found:
        return (" ".join(os.path.commonprefix(found)) or " ".join(min(found))).strip(" ,")
    m = re.match(r"^\S+?_rev_[^_\s]+_(\S+)", files)
    return m.group(1).replace("_", " ") if m else ""


def own_parts(bom_dir, step_names=()):
    """Made parts of the public BOM export: part number, name, revision, quantity, mass, state (None where the table has no state)."""
    out = {"sheet": [], "printed": [], "plate_or_profile": []}
    for kind, pat, pn_col in (("sheet", "*__Sheet_metal.csv", "Part number"), ("printed", "*__Printed_parts.csv", "Part"),
                               ("plate_or_profile", "*__Aluminium_and_profile.csv", "Part")):
        path = one(os.path.join(bom_dir, pat), required=False)
        if not path:
            continue
        for r in read_csv(path):
            if not is_part_row(r, pn_col):
                continue
            m = re.match(r"^(\S+)(?:\s+rev\s+(\S+))?\s*(.*)$", r[pn_col].strip())
            state = next((v or "" for k, v in r.items() if k and k.startswith("State")), None)
            mass = next((v for k, v in r.items() if k and k.lower().startswith("mass each")), "")
            pn, rev = m.group(1) if kind == "sheet" else m.group(1).replace("OAMR2-", ""), (r.get("Rev") or m.group(2) or "").strip()
            name = (r.get("Title") or m.group(3) or "").strip() or part_name(pn, rev, step_names, next((v or "" for k, v in r.items() if k and k.startswith("Files")), ""))
            out[kind].append({"pn": pn, "rev": rev, "title": name[:1].upper() + name[1:], "qty": r["Qty"].strip(),
                              "mass_each": mass.strip(), "mass_unit": "kg" if kind == "sheet" else "g" if kind == "printed" else "",
                              "state": None if state is None else "hold" if "HOLD" in state else "preliminary" if "PRELIM" in state else "released",
                              "configuration": (r.get("Configuration") or "all").strip()})
    return out


def join_states(own, table):
    """Give every made part the state of the revision table: a part that is not released always has a row there (rule of the table).

    A BOM line with another state, or a row of the table whose part and revision no BOM line has, stops the script. So one
    part cannot stand on a page with two states."""
    # a row whose new revision is "removed" names a part that left the model (rule of the revision table since issue 8): it has
    # no BOM line and no state on the pages other than "removed"
    rows = {(r["part"].split()[0].replace("OAMR2-", ""), r["revision"]): r["state"] for r in table if r["state"] != "removed"}
    seen = set()
    for p in (p for parts in own.values() for p in parts):
        key = (p["pn"].replace("OAMR2-", ""), p["rev"])
        seen.add(key)
        state = rows.get(key, "released")
        if p["state"] not in (None, state):
            raise SystemExit("rev46_pack.py: %s rev %s is %s in the BOM and %s in the revision table" % (*key, p["state"], state))
        p["state"] = state
    lost = sorted("%s rev %s" % k for k in set(rows) - seen)
    if lost:
        raise SystemExit("rev46_pack.py: in the revision table, but in no BOM table: " + ", ".join(lost))


def revision_table(path):
    rows, kind, head = [], "", None
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("## "):
                kind, head = line[3:].strip(), None
                continue
            if not line.startswith("|"):
                head = None
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if head is None:
                head = [c.lower() for c in cells]
                continue
            if set("".join(cells)) <= set("-: "):
                continue
            row = dict(zip(head, cells))
            rev = next((row[k] for k in head if k.startswith("rev") and k != "rev 4.5"), "")
            state = (row.get("state") or "").upper()
            gone = rev.lower() == "removed" or state == "REMOVED"
            rows.append({"kind": kind, "part": row.get("part", ""), "revision": rev,
                         "state": "removed" if gone else "hold" if "HOLD" in state else "preliminary" if "PRELIM" in state else "released",
                         "change": row.get("kind of change", "")})
    return rows


# The route list gives no cut length: its total is the route with the service loops, without the end allowances for stripping
# and terminals. A column named cut_mm would make a reader cut too short.
ROUTE_COLUMN = "route_and_loops_mm_without_end_allowance"
CABLE_HEAD = ["cable", "description", "cable_type", "od_mm", "class", "from", "to", "route_mm", ROUTE_COLUMN]


def cable_rows(lines):
    """{"A1": rows, "B1": rows} of the PRELIMINARY cable route list (its lines), in the columns of CABLE_HEAD.

    route_mm is the length in the model, ROUTE_COLUMN the total of the list: the route with its service loops."""
    out = {"A1": [], "B1": []}
    start = next(i for i, l in enumerate(lines) if l.startswith("Cable;"))
    for r in csv.DictReader(lines[start:], delimiter=";"):
        cid = (r.get("Cable") or "").strip()
        if not re.match(r"^C\d", cid):
            continue
        conf = (r.get("Configuration") or "both").strip()
        for cfg in out:
            if conf not in ("both", cfg):
                continue
            out[cfg].append([cid, (r.get("Name (function)") or "").strip(), (r.get("Conductor size") or "").strip(), "",
                             "P" if (r.get("Class") or "").lower().startswith("power") else "S",
                             (r.get("From: device") or "").strip(), (r.get("To: device") or "").strip(),
                             (r.get("Length in the model, %s (mm)" % cfg) or "").strip(), (r.get("Total length, %s (mm)" % cfg) or "").strip()])
    return out


README = """# Hardware {title}: input of the roadmap model

This folder holds the data that the roadmap model reads from the public extract of the OpenAMRobot 2.0 hardware package
{title}. The package files are in openamr-platform-hw, folder `mechanical/cad/OpenAMRobot_2.0_rev4.6`. `SOURCE.txt` names
every file that was read, with its SHA-256. `rev46_pack.py` writes this folder; never edit it by hand.

Status of everything here: CAD and documents. Nothing was cut, printed, built, wired, powered or measured by the design team.

## Configurations

- **A1 (standard, the default in every view).**
- **B1: Jetson AGX Thor compute.** The Thor option kit (rear I/O panel and antennas) is a separate option on B1.
- Never both in one robot, view, table row or mass total. The model keys are `A` (A1) and `B` (B1).

## Contents

| Folder | What | Read by |
|---|---|---|
| `cad/` | every body of the full assembly with its box, class and CAD colour (`bodies_A1.csv`, `bodies_B1.csv`); the bodies of the Thor option kit from its own STEP (`bodies_kit_B1.csv`, a proposal on HOLD); frames of the LiDAR, the IMU and the compute; body counts per class | `rev46.py` |
| `harness/` | cable lists and harness segment boxes per configuration, PRELIMINARY (not confirmed by the electrical lead). Column `route_and_loops_mm_without_end_allowance`: Route length with service loops from the PRELIMINARY cable route list, without the end allowances for stripping and terminals. It is not a cut length. The PRELIMINARY cut lengths stand in the wire list of the hardware package; no cable is released for cutting | `harness.py`, `rev46.py` |
| `assembly/` | fastener schedule per configuration (BOM sheet Fasteners) | `rev46.py` |
| `bom/` | sheet metal parts, printed parts, plates and profile of the mechanical BOM: part number, name, revision, quantity, state (from the revision table). No prices | `rev46.py`, `rev46_pages.py` |
| `release/` | revision table of the package: part, revision, state (released, preliminary, hold) | `rev46_pages.py` |
| `logo/` | the Product Owner logo files (orange #FF9500) and their placement note | `rev46.py` |

Coordinates are in the ROS convention: x forward, y left, z up, metres, origin on the floor under the robot centre
(base_footprint). Boxes are axis-aligned body envelopes; sensor optical centres are not in the pack.
{note}
## How the model uses it

`run_all.sh` runs `build.py` (the earlier layout), then `rev46.py`, which replaces the base of the layout with the bodies of
this pack, writes the configuration split into `placement.json`, hides the base GLB nodes of removed or replaced parts and
rewrites `exploded.json`, `cable_list_rev46.csv`, `fastener_schedule.csv` and `rev46_summary.json`. `rev46.py --mass` writes
`rev46_mass.json` from `facts.yaml` (the package values, nothing is computed). `rev46_pages.py` writes the hardware sections
of the roadmap pages. The platform chassis stays one mesh (the base GLB).

## Update for a new package issue

1. Unpack the public extract of the package. Read the boxes of the Thor option kit with
   `python3 step_boxes.py <kit STEP> kit_boxes.csv` (needs the OCP module of the CAD environment), then run
   `python3 rev46_pack.py <package folder> --cables <cable route list CSV> --kit kit_boxes.csv --kit-step <kit STEP> --title "<issue and date>" --commit <full commit ID>`.
   The commit is the one of openamr-platform-hw that holds these files; `SOURCE.txt` names it.
2. Update the block `rev46` of `facts.yaml` (issue, date, status, open items, files).
3. Run `run_all.sh`, then render the stills (`evidence/2026-12-27-roadmap-hw-rev46/render/`) and run `rev46_pages.py` again.
"""

CARRIER_NOTE = """
Body names are labels of the STEP model and are copied as they are. The names of the four carriers CBC-01 say that the board
holes are drilled at the measured positions. The papers of the package hold instead: CBC-01 is not printed before the
delivered board is measured; the design team then confirms the files or issues a new revision (OP-502). The release notes
DOC-002 list this, and the text in the name of the charge inlet label, as known deviations.
"""


def carrier_note(names):
    """README note while a body name of the STEP asks to drill the carrier CBC-01; empty when no name does."""
    return CARRIER_NOTE if any(n.startswith("CBC-01") and "drill" in n for n in names) else ""


def commit_id(text):
    """A full Git commit ID: a short or mistyped one can name no commit, or another one later."""
    if not re.fullmatch(r"[0-9a-f]{40}", text):
        raise argparse.ArgumentTypeError("not a full commit ID of 40 characters: %s" % text)
    return text


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("package")
    ap.add_argument("--commit", type=commit_id, help="commit of openamr-platform-hw that holds the package files (for SOURCE.txt)")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "rev46"))
    ap.add_argument("--cables", help="cable route list CSV of the package (semicolon separated, PRELIMINARY)")
    ap.add_argument("--kit", help="boxes of the bodies of the Thor option kit STEP (CSV written by step_boxes.py); the kit is a proposal on HOLD")
    ap.add_argument("--kit-step", help="the Thor option kit STEP the --kit boxes were read from (for SOURCE.txt)")
    ap.add_argument("--title", default="rev 4.6", help="package name for README.md and SOURCE.txt, for example 'rev 4.6 issue 6 of 27 Dec 2026'")
    a = ap.parse_args(argv)
    pkg, out = a.package, a.out
    read = []   # package files that were read

    def src(path):
        read.append(path)
        return path

    manifest = src(one(os.path.join(pkg, "01_Full_assembly", "Body_manifest_*.csv")))
    step_cls, step_col = step_tables(pkg)
    for p in sorted(glob.glob(os.path.join(pkg, "01_Full_assembly", "STEP_contents_*.csv"))):
        src(p)
    bom_dir = os.path.join(pkg, "06_BOM")
    own = own_parts(bom_dir, sorted(step_cls))
    rt = one(os.path.join(pkg, "Revision_table_*.md"))
    table = revision_table(rt)
    join_states(own, table)
    for p in sorted(glob.glob(os.path.join(bom_dir, "*__Sheet_metal.csv")) + glob.glob(os.path.join(bom_dir, "*__Printed_parts.csv"))
                    + glob.glob(os.path.join(bom_dir, "*__Aluminium_and_profile.csv"))):
        src(p)
    parts, part_by_name = [dict(p, kind=k) for k, v in own.items() for p in v], {}

    for d in ("cad", "harness", "bom", "release"):
        os.makedirs(os.path.join(out, d), exist_ok=True)

    rows = read_csv(manifest)
    counts, frames, no_solid = {}, {}, {"A1": [], "B1": []}
    cols = ["index", "class", "name", "assembly_path", "x_min", "y_min", "z_min", "x_max", "y_max", "z_max", "colour"]
    for cfg, keep in (("A1", ("common", "A1 only")), ("B1", ("common", "B1 only"))):
        bodies, seg = [], {}
        cnt, found = {}, {}
        for r in rows:
            if r["class"] not in keep:
                continue
            name = stem(r["body"])
            path = " / ".join(stem(s) for s in r["assembly path"].split(" / "))
            if not has_solid(r):
                no_solid[cfg].append(" / ".join(x for x in (path, name) if x))
                continue
            if name not in part_by_name:
                part_by_name[name] = made_part(name, parts)
            part = part_by_name[name]
            cls = body_class(name, path, step_cls, part)
            box = ros_box(r)
            cnt[cls] = cnt.get(cls, 0) + 1
            if part:
                found[part["pn"], part["rev"]] = found.get((part["pn"], part["rev"]), 0) + 1
            bodies.append([len(bodies), cls, name, path] + box + [body_colour(name, part, step_col)])
            if cls == "harness":
                ext = sorted(h - l for l, h in zip(box[:3], box[3:]))
                d = max(3, min(25, round(ext[0] * 1000)))
                key = "%s (d %d)" % (name, d)
                while key in seg:
                    key += " "
                seg[key] = box
        shared = check_made(cfg, parts, found)
        print("made parts in %s: %d bodies of %d parts; several pieces in one body: %s" % (cfg, sum(found.values()), len(found), ", ".join(shared) or "none"))
        cnt["total"] = len(bodies)
        counts[cfg] = cnt
        with open(os.path.join(out, "cad", "bodies_%s.csv" % cfg), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(cols)
            w.writerows(bodies)
        with open(os.path.join(out, "harness", "segment_boxes_ros_%s.json" % cfg), "w", encoding="utf-8") as f:
            json.dump({k.rstrip() + ("" if k == k.rstrip() else " #%d" % (len(k) - len(k.rstrip()))): v for k, v in seg.items()}, f, indent=0)
            f.write("\n")
        fr = {}
        for key, rx in (("lidar_S3", r"SLAMTEC RPLIDAR S3"), ("imu", r"IMU EV_ICM-42688-P"),
                        ("compute", r"(Seeed reComputer|NVIDIA Jetson AGX Thor)")):
            sel = [b for b in bodies if re.search(rx, b[3]) or re.search(rx, b[2])]
            if sel:
                lo = [min(b[4 + i] for b in sel) for i in range(3)]
                hi = [max(b[7 + i] for b in sel) for i in range(3)]
                fr[key] = {"bodies": len(sel), "bbox_min": lo, "bbox_max": hi, "centre": [round((l + h) / 2, 4) for l, h in zip(lo, hi)]}
        frames[cfg] = fr
        with open(os.path.join(out, "cad", "frames_%s.json" % cfg), "w", encoding="utf-8") as f:
            json.dump(fr, f, indent=1)
            f.write("\n")
    with open(os.path.join(out, "cad", "body_counts.json"), "w", encoding="utf-8") as f:
        json.dump(counts, f, indent=1)
        f.write("\n")

    # Thor option kit: a proposal on HOLD, an option on B1, not part of the A1 and B1 models. Its bodies come from its
    # own STEP (same CAD frame as the full assembly), read with step_boxes.py; fasteners are listed but not drawn.
    kit = []
    if a.kit:
        for r in read_csv(src(a.kit)):
            name = stem(r["body"])
            cls = "fastener" if re.search(r"\b(Screw|Washer|T-slot nut)\b", name) else "option_kit"
            kit.append([90000 + len(kit), cls, name, " / ".join(stem(s) for s in r["assembly path"].split(" / "))] + ros_box(r) + [""])
        check_kit(kit)
        if a.kit_step:
            src(a.kit_step)
    with open(os.path.join(out, "cad", "bodies_kit_B1.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols)
        w.writerows(kit)
    counts["Thor option kit (proposal, HOLD)"] = {"total": len(kit), "fastener": sum(1 for b in kit if b[1] == "fastener")}
    with open(os.path.join(out, "cad", "body_counts.json"), "w", encoding="utf-8") as f:
        json.dump(counts, f, indent=1)
        f.write("\n")

    # cable lists, PRELIMINARY
    cables = a.cables or one(os.path.join(pkg, "**", "Cable_route_list*.csv"), required=False)
    lists = {"A1": [], "B1": []}
    if cables:
        src(cables)
        with open(cables, encoding="utf-8-sig", newline="") as f:
            lists = cable_rows(f.read().split("\n"))
    for cfg in ("A1", "B1"):
        with open(os.path.join(out, "harness", "cable_list_PRELIMINARY_%s.csv" % cfg), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(CABLE_HEAD)
            w.writerows(lists[cfg])

    for kind, name in (("sheet", "sheet_parts.json"), ("printed", "printed_parts.json"), ("plate_or_profile", "plates.json")):
        with open(os.path.join(out, "bom", name), "w", encoding="utf-8") as f:
            json.dump(own[kind], f, indent=0, ensure_ascii=False)
            f.write("\n")
    src(rt)
    with open(os.path.join(out, "release", "revision_table.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["kind", "part", "revision", "state", "change"], lineterminator="\n")
        w.writeheader()
        w.writerows(table)

    # fastener schedule per configuration (BOM sheet Fasteners)
    fas = one(os.path.join(bom_dir, "*__Fasteners.csv"), required=False)
    sched = fastener_types(read_csv(src(fas))) if fas else []
    os.makedirs(os.path.join(out, "assembly"), exist_ok=True)
    with open(os.path.join(out, "assembly", "fastener_schedule.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["fastener", "qty_A1", "qty_B1"])
        w.writerows(sched)

    with open(os.path.join(out, "README.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(README.format(title=a.title, note=carrier_note([r["body"] for r in rows])))

    # provenance: every file read, and the STEP archives the body manifest was made from
    steps = sorted(glob.glob(os.path.join(pkg, "01_Full_assembly", "*.step.zip")) + glob.glob(os.path.join(pkg, "01_Full_assembly", "*.step")))
    with open(os.path.join(out, "SOURCE.txt"), "w", encoding="utf-8") as f:
        f.write("OpenAMRobot 2.0 hardware package %s, public extract (openamr-platform-hw, mechanical/cad/OpenAMRobot_2.0_rev4.6)\n" % a.title)
        if a.commit:
            f.write("commit of openamr-platform-hw: %s\n" % a.commit)
        f.write("full assembly STEP of the package (the body manifest lists its bodies; not read by this script):\n")
        for p in steps:
            f.write("  %s  sha256 %s\n" % (os.path.relpath(p, pkg).replace(os.sep, "/"), sha256(p)))
        f.write("files read by rev46_pack.py:\n")
        for p in read:
            rel = os.path.relpath(p, pkg).replace(os.sep, "/")
            f.write("  %s  sha256 %s\n" % (rel if not rel.startswith("..") else os.path.basename(p), sha256(p)))
        if any(no_solid.values()):
            f.write("entries of the body manifest without a solid (no box, not counted as bodies):\n")
            for cfg, names in no_solid.items():
                f.write("  %s: %d\n" % (cfg, len(names)) + "".join("    %d x %s\n" % (names.count(n), n) for n in sorted(set(names))))
    print("entries without a solid, left out: A1 %d, B1 %d" % (len(no_solid["A1"]), len(no_solid["B1"])))
    print("rev46 pack: A1 %d bodies, B1 %d bodies; harness segments A1 %d, B1 %d; cables A1 %d, B1 %d; made parts %d; revision rows %d" % (
        counts["A1"]["total"], counts["B1"]["total"], counts["A1"].get("harness", 0), counts["B1"].get("harness", 0),
        len(lists["A1"]), len(lists["B1"]), sum(len(v) for v in own.values()), len(table)))
    print("classes A1:", {k: v for k, v in sorted(counts["A1"].items())})
    return 0


if __name__ == "__main__":
    sys.exit(main())
