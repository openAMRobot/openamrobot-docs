#!/usr/bin/env python3
"""Build the roadmap data pack of hardware rev 4.6 (folder rev46/) from the public hardware package.

  python3 rev46_pack.py PACKAGE_DIR [--out rev46] [--cables CABLE_ROUTE_LIST.csv] [--kit KIT_BOXES.csv --kit-step KIT.step]

PACKAGE_DIR is the unpacked public package as published in openamr-platform-hw
(mechanical/cad/OpenAMRobot_2.0_rev4.6). Nothing is read from anywhere else and nothing is changed there.

What the pack holds (the same layout as the rev23 pack that rev23.py read):
  cad/bodies_A1.csv, cad/bodies_B1.csv   every body of the full assembly with its box, ROS frame, metres
  cad/frames_A1.json, cad/frames_B1.json boxes of the LiDAR, the IMU board and the compute unit
  cad/body_counts.json                   bodies per class and configuration
  harness/segment_boxes_ros_A1.json, _B1.json and cable_list_PRELIMINARY_A1.csv, _B1.csv   PRELIMINARY
  bom/sheet_parts.json, printed_parts.json, plates.json   made parts with revision, mass and state
  release/revision_table.csv             every made part with its revision and state (released, preliminary, hold)
  SOURCE.txt                             the package files that were read, with their SHA-256

The boxes are the bounding boxes of the bodies of the full assembly STEP as the package lists them in its
body manifest. CAD frame of the package: X forward, Y up, Z right, millimetres, floor at Y = 0.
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


def part_number(name):
    m = re.match(r"^((?:OAMR2-)?[A-Z]{2,5}[.-][A-Z0-9.]+(?:-[A-Z0-9]+)*|MMP[-.][A-Z0-9.-]+)", name)
    return m.group(1).rstrip(".-") if m else ""


def classify(name, path, step_cls, own):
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
    if FASTENER.match(name):
        return "fastener"
    pn = part_number(name).replace("OAMR2-", "")
    for kind in ("sheet", "printed", "plate_or_profile"):
        if any(pn == p or pn.startswith(p + "-") or name.startswith(p + " ") for p in own[kind]):
            return kind
    return "purchased"


def own_parts(bom_dir):
    """Made parts of the public BOM export: part number, revision, quantity, mass, state."""
    out = {"sheet": [], "printed": [], "plate_or_profile": []}
    for kind, pat, pn_col in (("sheet", "*__Sheet_metal.csv", "Part number"), ("printed", "*__Printed_parts.csv", "Part"),
                               ("plate_or_profile", "*__Aluminium_and_profile.csv", "Part")):
        path = one(os.path.join(bom_dir, pat), required=False)
        if not path:
            continue
        for r in read_csv(path):
            raw = (r.get(pn_col) or "").strip()
            if not raw:
                continue
            m = re.match(r"^(\S+)(?:\s+rev\s+(\S+))?\s*(.*)$", raw)
            state = next((v for k, v in r.items() if k and k.startswith("State")), "") or ""
            mass = next((v for k, v in r.items() if k and k.lower().startswith("mass each")), "")
            out[kind].append({"pn": m.group(1).replace("OAMR2-", "") if kind != "sheet" else m.group(1), "rev": (r.get("Rev") or m.group(2) or "").strip(),
                              "title": (r.get("Title") or m.group(3) or "").strip(), "qty": (r.get("Qty") or "").strip(),
                              "mass_each": mass.strip(), "mass_unit": "kg" if kind == "sheet" else "g" if kind == "printed" else "",
                              "state": "hold" if "HOLD" in state else "preliminary" if "PRELIM" in state else "released",
                              "configuration": (r.get("Configuration") or "all").strip()})
    return out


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
            rows.append({"kind": kind, "part": row.get("part", ""), "revision": rev,
                         "state": "hold" if "HOLD" in state else "preliminary" if "PRELIM" in state else "released",
                         "change": row.get("kind of change", "")})
    return rows


README = """# Hardware {title}: input of the roadmap model

This folder holds the data that the roadmap model reads from the public extract of the OpenAMRobot 2.0 hardware package
{title}. The package files are in openamr-platform-hw, folder `mechanical/cad/OpenAMRobot_2.0_rev4.6`. `SOURCE.txt` names
every file that was read, with its SHA-256. `rev46_pack.py` writes this folder; never edit it by hand.

Status of everything here: CAD and documents. Nothing is cut, printed, assembled, powered or measured.

## Configurations

- **A1 (standard, the default in every view).**
- **B1: Jetson AGX Thor compute.** The Thor option kit (rear I/O panel and antennas) is a separate option on B1.
- Never both in one robot, view, table row or mass total. The model keys are `A` (A1) and `B` (B1).

## Contents

| Folder | What | Read by |
|---|---|---|
| `cad/` | every body of the full assembly with its box, class and CAD colour (`bodies_A1.csv`, `bodies_B1.csv`); the bodies of the Thor option kit from its own STEP (`bodies_kit_B1.csv`, a proposal on HOLD); frames of the LiDAR, the IMU and the compute; body counts per class | `rev46.py` |
| `harness/` | cable lists and harness segment boxes per configuration, PRELIMINARY (not confirmed by the electrical lead) | `harness.py`, `rev46.py` |
| `assembly/` | fastener schedule per configuration (BOM sheet Fasteners) | `rev46.py` |
| `bom/` | sheet metal parts, printed parts, plates and profile of the mechanical BOM: part number, name, revision, quantity, state. No prices | `rev46.py`, `rev46_pages.py` |
| `release/` | revision table of the package: part, revision, state (released, preliminary, hold) | `rev46_pages.py` |
| `logo/` | the Product Owner logo files (orange #FF9500) and their placement note | `rev46.py` |

Coordinates are in the ROS convention: x forward, y left, z up, metres, origin on the floor under the robot centre
(base_footprint). Boxes are axis-aligned body envelopes; sensor optical centres are not in the pack.

## How the model uses it

`run_all.sh` runs `build.py` (the earlier layout), then `rev46.py`, which replaces the base of the layout with the bodies of
this pack, writes the configuration split into `placement.json`, hides the base GLB nodes of removed or replaced parts and
rewrites `exploded.json`, `cable_list_rev46.csv`, `fastener_schedule.csv` and `rev46_summary.json`. `rev46.py --mass` writes
`rev46_mass.json` from `facts.yaml` (the package values, nothing is computed). `rev46_pages.py` writes the hardware sections
of the roadmap pages. The platform chassis stays one mesh (the base GLB).

## Update for a new package issue

1. Unpack the public extract of the package. Read the boxes of the Thor option kit with
   `python3 step_boxes.py <kit STEP> kit_boxes.csv` (needs the OCP module of the CAD environment), then run
   `python3 rev46_pack.py <package folder> --cables <cable route list CSV> --kit kit_boxes.csv --kit-step <kit STEP> --title "<issue and date>"`.
2. Update the block `rev46` of `facts.yaml` (issue, date, status, open items, files).
3. Run `run_all.sh`, then render the stills (`evidence/2026-12-27-roadmap-hw-rev46/render/`) and run `rev46_pages.py` again.
"""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("package")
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
    own = own_parts(bom_dir)
    for p in sorted(glob.glob(os.path.join(bom_dir, "*__Sheet_metal.csv")) + glob.glob(os.path.join(bom_dir, "*__Printed_parts.csv"))
                    + glob.glob(os.path.join(bom_dir, "*__Aluminium_and_profile.csv"))):
        src(p)
    own_pn = {k: [e["pn"].replace("OAMR2-", "") for e in v] for k, v in own.items()}

    for d in ("cad", "harness", "bom", "release"):
        os.makedirs(os.path.join(out, d), exist_ok=True)

    rows = read_csv(manifest)
    counts, frames = {}, {}
    cols = ["index", "class", "name", "assembly_path", "x_min", "y_min", "z_min", "x_max", "y_max", "z_max", "colour"]
    for cfg, keep in (("A1", ("common", "A1 only")), ("B1", ("common", "B1 only"))):
        bodies, seg = [], {}
        cnt = {}
        for r in rows:
            if r["class"] not in keep:
                continue
            name = stem(r["body"])
            path = " / ".join(stem(s) for s in r["assembly path"].split(" / "))
            cls = classify(name, path, step_cls, own_pn)
            box = ros_box(r)
            cnt[cls] = cnt.get(cls, 0) + 1
            bodies.append([len(bodies), cls, name, path] + box + [step_col.get(name) or step_col.get(name[:60]) or ""])
            if cls == "harness":
                ext = sorted(h - l for l, h in zip(box[:3], box[3:]))
                d = max(3, min(25, round(ext[0] * 1000)))
                key = "%s (d %d)" % (name, d)
                while key in seg:
                    key += " "
                seg[key] = box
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
    head = ["cable", "description", "cable_type", "od_mm", "class", "from", "to", "route_mm", "cut_mm"]
    lists = {"A1": [], "B1": []}
    if cables:
        src(cables)
        with open(cables, encoding="utf-8-sig", newline="") as f:
            lines = f.read().split("\n")
        start = next(i for i, l in enumerate(lines) if l.startswith("Cable;"))
        for r in csv.DictReader(lines[start:], delimiter=";"):
            cid = (r.get("Cable") or "").strip()
            if not re.match(r"^C\d", cid):
                continue
            conf = (r.get("Configuration") or "both").strip()
            for cfg in ("A1", "B1"):
                if conf not in ("both", cfg):
                    continue
                lists[cfg].append([cid, (r.get("Name (function)") or "").strip(), (r.get("Conductor size") or "").strip(), "",
                                   "P" if (r.get("Class") or "").lower().startswith("power") else "S",
                                   (r.get("From: device") or "").strip(), (r.get("To: device") or "").strip(),
                                   (r.get("Length in the model, %s (mm)" % cfg) or "").strip(), (r.get("Total length, %s (mm)" % cfg) or "").strip()])
    for cfg in ("A1", "B1"):
        with open(os.path.join(out, "harness", "cable_list_PRELIMINARY_%s.csv" % cfg), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(head)
            w.writerows(lists[cfg])

    for kind, name in (("sheet", "sheet_parts.json"), ("printed", "printed_parts.json"), ("plate_or_profile", "plates.json")):
        with open(os.path.join(out, "bom", name), "w", encoding="utf-8") as f:
            json.dump(own[kind], f, indent=0, ensure_ascii=False)
            f.write("\n")
    rt = one(os.path.join(pkg, "Revision_table_*.md"), required=False)
    table = revision_table(src(rt)) if rt else []
    with open(os.path.join(out, "release", "revision_table.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["kind", "part", "revision", "state", "change"], lineterminator="\n")
        w.writeheader()
        w.writerows(table)

    # fastener schedule per configuration (BOM sheet Fasteners)
    fas = one(os.path.join(bom_dir, "*__Fasteners.csv"), required=False)
    sched = []
    if fas:
        for r in read_csv(src(fas)):
            name = (r.get("Fastener (standard, size)") or "").strip()
            if name:
                sched.append([name, (r.get("Qty A1") or "").strip(), (r.get("Qty B1") or "").strip()])
    os.makedirs(os.path.join(out, "assembly"), exist_ok=True)
    with open(os.path.join(out, "assembly", "fastener_schedule.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["fastener", "qty_A1", "qty_B1"])
        w.writerows(sched)

    with open(os.path.join(out, "README.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(README.format(title=a.title))

    # provenance: every file read, and the STEP archives the body manifest was made from
    steps = sorted(glob.glob(os.path.join(pkg, "01_Full_assembly", "*.step.zip")) + glob.glob(os.path.join(pkg, "01_Full_assembly", "*.step")))
    with open(os.path.join(out, "SOURCE.txt"), "w", encoding="utf-8") as f:
        f.write("OpenAMRobot 2.0 hardware package %s, public extract (openamr-platform-hw, mechanical/cad/OpenAMRobot_2.0_rev4.6)\n" % a.title)
        f.write("full assembly STEP of the package (the body manifest lists its bodies; not read by this script):\n")
        for p in steps:
            f.write("  %s  sha256 %s\n" % (os.path.relpath(p, pkg).replace(os.sep, "/"), sha256(p)))
        f.write("files read by rev46_pack.py:\n")
        for p in read:
            rel = os.path.relpath(p, pkg).replace(os.sep, "/")
            f.write("  %s  sha256 %s\n" % (rel if not rel.startswith("..") else os.path.basename(p), sha256(p)))
    print("rev46 pack: A1 %d bodies, B1 %d bodies; harness segments A1 %d, B1 %d; cables A1 %d, B1 %d; made parts %d; revision rows %d" % (
        counts["A1"]["total"], counts["B1"]["total"], counts["A1"].get("harness", 0), counts["B1"].get("harness", 0),
        len(lists["A1"]), len(lists["B1"]), sum(len(v) for v in own.values()), len(table)))
    print("classes A1:", {k: v for k, v in sorted(counts["A1"].items())})
    return 0


if __name__ == "__main__":
    sys.exit(main())
