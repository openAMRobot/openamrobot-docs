# SPDX-License-Identifier: MIT
"""Proof for the new check of scripts/check_roadmap.py: it passes on the model as it is and fails when the withdrawn part is put back.

withdrawn_proof.py ROOT [--old REV] [--full]     exit 0 when every case behaves as stated

The part is the space for the wireless charging receiver (tz_receiver, component wireless_charging_receiver), taken out by the
owner ruling of 27 Dec 2026. Its entries are read from the git history (REV, default origin/main), nothing is made up.
Every case works on a copy of the four model files in a temporary folder. --full runs the whole check_roadmap.py of ROOT
twice, without and with the part, and puts placement.json back afterwards: use it on a scratch copy only, never on a clone.
"""
import argparse
import copy
import csv
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

GEO, COMP = "tz_receiver", "wireless_charging_receiver"
REL = "docs/assets/roadmap/model/"
ap = argparse.ArgumentParser()
ap.add_argument("root")
ap.add_argument("--git", default="", help="clone that holds the history, default ROOT")
ap.add_argument("--old", default="origin/main")
ap.add_argument("--full", action="store_true")
a = ap.parse_args()
clone = a.git or a.root
sys.path.insert(0, os.path.join(a.root, "scripts"))
import check_roadmap as C  # noqa: E402


def old(name):
    return subprocess.run(["git", "-C", clone, "show", "%s:%s%s" % (a.old, REL, name)], capture_output=True, check=True).stdout.decode("utf-8")


OLD = json.loads(old("placement.json"))
geo_old = OLD["geometry"].get(GEO) or OLD["rev23"]["superseded"]["geometry"][GEO]      # on main the part stands in the record of superseded parts
comp_old = next((c for c in OLD.get("components", []) if c.get("id") == COMP), None)
reg_old = next((c for c in json.loads(re.search(r"/\*COMPONENTS-JSON\*/(.*?)/\*COMPONENTS-JSON-END\*/", old("model.js"), re.S).group(1)) if c.get("id") == COMP), None)
exp_old = (json.loads(old("exploded.json")).get("components") or {}).get(COMP)
row_old = next((r for r in csv.DictReader(io.StringIO(old("geometry_issues.csv"))) if re.search(r"(?i)wireless|TZBOT|\breceiver\b", r["parts"])), None)
src = os.path.join(a.root, *REL.split("/"))


def messages(change=None):
    with tempfile.TemporaryDirectory(dir=os.environ.get("TEMP")) as d:
        m = os.path.join(d, "model")
        os.makedirs(m)
        for f in ("placement.json", "exploded.json", "geometry_issues.csv", "model.js"):
            shutil.copyfile(os.path.join(src, f), os.path.join(m, f))
        if change:
            change(m)
        out = []
        C.check_withdrawn_parts(d, lambda page, msg: out.append(msg))
        return out


def edit(m, name, fn):
    p = os.path.join(m, name)
    j = json.load(open(p, encoding="utf-8"))
    fn(j)
    json.dump(j, open(p, "w", encoding="utf-8"))


def drawn(m):
    edit(m, "placement.json", lambda j: j["geometry"].__setitem__(GEO, copy.deepcopy(geo_old)))


def listed(m):
    p = os.path.join(m, "model.js")
    t = open(p, encoding="utf-8", newline="").read()
    k = re.search(r"/\*COMPONENTS-JSON\*/(.*?)/\*COMPONENTS-JSON-END\*/", t, re.S)
    j = json.loads(k.group(1)) + [reg_old]
    open(p, "w", encoding="utf-8", newline="").write(t[:k.start(1)] + json.dumps(j) + t[k.end(1):])


def exploded(m):
    edit(m, "exploded.json", lambda j: j.setdefault("components", {}).__setitem__(COMP, exp_old))


def issue(m):
    p = os.path.join(m, "geometry_issues.csv")
    rows = list(csv.DictReader(open(p, encoding="utf-8", newline="")))
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), extrasaction="ignore")
        w.writeheader()
        w.writerows(rows + [row_old])


cases = [("the model as it is", None, True), ("drawn again: %s in placement.json" % GEO, drawn if geo_old else None, False)]
for name, value, fn in (("listed again: %s in the component registry of model.js" % COMP, reg_old, listed), ("back in exploded.json", exp_old, exploded),
                        ("open issue row again in geometry_issues.csv", row_old, issue)):
    if value is None:
        print("not tried, %s holds no such entry: %s" % (a.old, name))
    else:
        cases.append((name, fn, False))
good = True
for name, fn, clean in cases:
    out = messages(fn)
    ok = (not out) if clean else bool(out)
    good &= ok
    print("%s | %s | %d message(s)%s" % ("as expected" if ok else "NOT AS EXPECTED", name, len(out), ": " + out[0][:170] if out else ""))

if a.full:
    if os.path.isdir(os.path.join(a.root, ".git")):
        sys.exit("--full changes a model file for a moment: not in a clone")
    p = os.path.join(src, "placement.json")
    keep = open(p, "rb").read()

    def run():
        r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(a.root, "scripts", "check_roadmap.py")], cwd=a.root, capture_output=True)
        t = (r.stdout + r.stderr).decode("utf-8", "replace")
        return r.returncode, [x.strip() for x in t.splitlines() if "ERROR" in x]
    try:
        before = run()
        st = os.stat(p)
        j = json.loads(keep.decode("utf-8"))
        j["geometry"][GEO] = copy.deepcopy(geo_old)
        open(p, "wb").write(json.dumps(j).encode("utf-8"))
        os.utime(p, (st.st_atime, st.st_mtime))
        after = run()
    finally:
        open(p, "wb").write(keep)
        os.utime(p, (st.st_atime, st.st_mtime))
    new = [x for x in after[1] if x not in before[1]]
    ok = after[0] != 0 and any("withdrawn parts" in x for x in new)
    good &= ok
    print("%s | whole check_roadmap.py: exit %d with %d error(s) without the part, exit %d with the part; new: %s" % (
        "as expected" if ok else "NOT AS EXPECTED", before[0], len(before[1]), after[0], " | ".join(x[:170] for x in new[:3])))
sys.exit(0 if good else 1)
