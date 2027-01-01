# SPDX-License-Identifier: MIT
"""The run that fails when the change is taken back (openAMRobot/.github, agent-rules/SHARED_RULES.md, section Tests).
revert_run.py ROOT WORK [--base origin/main]

Two plain copies below WORK with the same tests and the same pages: one with the scripts of this branch, one with the scripts
of the base. A test counts when it passes in the first copy and does not pass in the second, so a test that only misses a
file of the copy counts in neither. Nothing is written into ROOT. WORK must not exist; it is removed at the end."""
import argparse
import collections
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile

RUN = r'''
import json, os, sys, unittest
os.chdir(sys.argv[1])
class R(unittest.TestResult):
    def __init__(self):
        super().__init__(); self.ok, self.bad = [], {}
    def addSuccess(self, t): self.ok.append(t.id())
    def addFailure(self, t, e): super().addFailure(t, e); self.bad[t.id()] = "fails"
    def addError(self, t, e): super().addError(t, e); self.bad[t.id()] = "error: " + (str(e[1]).splitlines() or [e[0].__name__])[0][:120]
r = R()
unittest.defaultTestLoader.discover("scripts/tests").run(r)
with open(sys.argv[2], "w", encoding="utf-8") as f:
    json.dump({"ok": r.ok, "bad": r.bad, "run": r.testsRun}, f)
'''
TEXT = (".html", ".json", ".js", ".csv", ".yaml", ".yml", ".md", ".css", ".txt")

ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
ap.add_argument("root")
ap.add_argument("work")
ap.add_argument("--base", default="origin/main")
a = ap.parse_args()
if os.path.exists(a.work):
    sys.exit("the folder is there already: " + a.work)
new, old = os.path.join(a.work, "new"), os.path.join(a.work, "old")
no_cache = shutil.ignore_patterns("__pycache__", "node_modules")


def only_text(folder, names):
    return [n for n in names if os.path.isfile(os.path.join(folder, n)) and not n.lower().endswith(TEXT)]


try:
    shutil.copytree(os.path.join(a.root, "scripts"), os.path.join(new, "scripts"), ignore=no_cache)
    tar = subprocess.run(["git", "-C", a.root, "archive", "--format=tar", a.base, "scripts"], capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        t.extractall(old, filter="data")
    shutil.rmtree(os.path.join(old, "scripts", "tests"))
    shutil.copytree(os.path.join(a.root, "scripts", "tests"), os.path.join(old, "scripts", "tests"), ignore=no_cache)
    res = {}
    for d in (new, old):
        shutil.copytree(os.path.join(a.root, "docs", "assets", "roadmap"), os.path.join(d, "docs", "assets", "roadmap"), ignore=only_text)
        out = os.path.join(a.work, os.path.basename(d) + ".json")
        p = subprocess.run([sys.executable, "-X", "utf8", "-c", RUN, d, out], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if not os.path.exists(out):
            sys.exit("the tests did not run in %s: %s" % (d, p.stderr[-600:]))
        with open(out, encoding="utf-8") as f:
            res[os.path.basename(d)] = json.load(f)
finally:
    shutil.rmtree(a.work, ignore_errors=True)
N, O = res["new"], res["old"]
lost = {k.rsplit(".", 1)[1] for k in O["bad"] if k.startswith("unittest.loader._FailedTest.")}   # test files whose script is not on the base
fails = [t for t in N["ok"] if t not in set(O["ok"])]
per = collections.Counter(t.split(".")[0] for t in fails)
print("copy with the scripts of this branch: %d tests run, %d pass" % (N["run"], len(N["ok"])))
print("copy with the scripts of %s: %d tests run, %d pass" % (a.base, O["run"], len(O["ok"])))
for t in fails:
    print("fails without the change | %s | %s" % (t, O["bad"].get(t, "not loaded: its script is not on the base" if t.split(".")[0] in lost else "did not run")))
print("revert run: %d tests fail: %s" % (len(fails), ", ".join("%d in %s.py%s" % (n, m, " (its script is not on the base)" if m in lost else "") for m, n in sorted(per.items()))))
sys.exit(0 if fails else 1)
