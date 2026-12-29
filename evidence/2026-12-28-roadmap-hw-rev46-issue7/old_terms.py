#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Old-terms gate of the docs pull request #155, hardware rev 4.6 issue 7.

  python old_terms.py DOCS_CLONE [--overlay FOLDER] [--out FOLDER] [--tag before|after] [--gate]

Counts every old term of issue 7 per term and file and gives each hit one of four states:
  live      presented as current: the gate fails on it
  history   the text itself carries a label: "superseded", "historical record" or "dated record" in the same sentence, at
            the head of its block, or in the same table row, YAML line or JSON object; or the section is labelled as history
            (heading "History", "(historical)", "record of ...", first paragraph "Dated record", the dated half of
            progress.html); or a file header says "Superseded layout"; or the line stands between the comments
            "# superseded begin" and "# superseded end"; or it is an "old:" text of page_fixes.yaml (the text that the page
            generator takes off the page)
  gone      the sentence says that the thing is not in the design any more ("no wireless charging now or later")
  info      a term that is counted only (KCHG: ruling R3 keeps its rows)
Dated records by their nature: evidence/ (dated folders) and the dated entries of CHANGELOG.md and STATE.md before the day
of the update. A sentence inside a history banner speaks about today and is judged like live text.

Output: <out>/old_terms_<tag>.tsv (one row per hit) and old_terms_<tag>_summary.tsv (term, file, count per state).
--gate: exit code 1 when a live hit is left.
--overlay: a folder with regenerated files at the same relative paths; they are read in place of the files of the clone.
"""
import argparse
import bisect
import csv
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

UPDATE_DAY = "2026-12-28"

# term id: (pattern, optional pattern that must be near the hit for the term to count, optional pattern near the hit that
# clears it because it is another thing with the same word)
TERMS = {
    "TZBOT": (r"TZBOT|\btz_(?:receiver|metal|transmitter)\w*", None, None),
    "WCM-500": (r"WCM-?500", None, None),
    "wireless charging": (r"[Ww]ireless[ -]charg\w*|inductive charg\w*|\bWCH-00\d\b", None, None),
    "charging receiver": (r"\b[Rr]eceivers?\b", None, r"(?i)IR receiver|radio receiver|USB receiver|receiver of the message|receiver reconnect"),
    "receiver cut-out or frame": (r"(?i)base[- ]sheet cut-?out|receiver[- ]frame|metal-free (?:zone|frame)", None, None),
    "space kept for wireless charging": (r"(?i)space (?:is |stays |was )?(?:reserved|kept)|keeps? (?:only )?the space|reserved (?:space|for later|volume)|wireless charging NEXT CYCLE|next cycle",
                                         r"(?i)wireless|receiver|charging|WCH-00", None),
    "KCHG": (r"\bKCHG\b", None, None),
    "Waveshare": (r"Waveshare", None, None),
    "SN65HVD230": (r"SN65HVD230", None, None),
    "RS485 as a used bus": (r"RS-?485", None, r"(?i)RS-?485[^.;|]{0,60}(?:not used|OFF|A/B, the SW1)|no RS-?485|(?:not used|without)[^.;|]{0,30}RS-?485"),
    "UART host link": (r"\b(?:UART\d?|USART\d|serial (?:port|link))\b",
                       r"(?i)jetson|host[ _-]?link|micro-ros|\bhost\b|jetson_link|command link", r"(?i)USB[- ]to[- ](?:TTL[- ])?UART|LiDAR|USB-UART|TF-Luna|ultrasonic|MB1240|MB7060|debug|free the serial port"),
    "Robotics 104": (r"Robotics[ _]?104", None, None),
    "Orin NX 16 GB": (r"Orin NX[ ,(]*16 ?GB|16 ?GB Orin", None, None),
    "WAB-01": (r"WAB-01", None, None),
    "UC2-": (r"\bUC2-\w*|K46-I5-KIT", None, None),
    # leads removed in issue 7: matched as a cable id only (id column of a cable table), never in running text or mesh data
    "leads C25, C27, C49": (r"(?m)^(?:C25|C27|C49)(?=[,;])|\bCable C(?:25|27|49)\b|\b[Cc]ables? C(?:25|27|49)\b", None, None),
    # sentences of issue 6 that issue 7 made false
    "issue 6 friction range": (r"0\.08 to 0\.12", None, None),
    "issue 6 dated note": (r"week of 28 Dec 2026", None, None),
    "issue 6 branch note": (r"hw/rev4\.6-issue6|branch of the draft pull request", None, None),
    # release wording (rc.2 published on 28 December 2026)
    "final release next to a date": (r"(?i)final release(?:</?\w[^>]*>|[ ,(]|\bon\b|\bof\b){1,6}(?:\d{1,2} (?:Dec|Jan)\w*|(?:Dec|Jan)\w* 202\d|202\d-)", None, None),
    "rc.2 as not published": (r"(?i)\bno rc\.2 tag|rc\.2[^.;<]{0,30}(?:target 18|on 18 Dec|, conditional on)|rc\.2 release decision \(conditional\)|publication pending|rc\.2`? \| \*{0,2}Not published|v2\.0\.0 is planned for 18 Dec", None, r"(?i)on that day|had an rc\.2|did not ship|held rc\.2 past"),
    # captions of the model of 8 Dec 2026 that ran over the model of issue 7 (readers of 29 December 2026)
    "USB hub in the front bay": (r"(?i)\bfront[ -]bay\b[^.;|]{0,200}\bUSB[ -]hub\b|\bUSB[ -]hub\b[^.;|]{0,60}\bfront[ -]bay\b", None, None),
    "not placed yet": (r"(?i)\bnot placed yet\b", None, None),
    "issue 6 payload": (r"\b6\.3 kg\b|\b4\.8 kg\b|B1_kg: 6\.3|B1_kit_kg: 4\.8|payload_limit_kg: 6\.3|\"payload_limit_kg\": 6\.3", None, None),
}
LABEL = re.compile(r"(?i)supersed|historical record|dated record")
GONE = {
    "wireless": re.compile(r"(?i)\bno wireless charging\b|wireless charging (?:was |is |has been )?(?:removed|withdrawn)|has no (?:wireless|receiver)|never carried|"
                           r"no (?:charging )?receiver\b|receiver not fitted \(wireless charging removed|wireless charging set[^.]{0,140}were removed by the owner decisions"),
    "board": re.compile(r"(?i)replaced board|KAmod CAN TJA1051[^.]{0,80}(?:replaces|instead of)|replaced by the KAmod"),
    "rs485": re.compile(r"(?i)RS-?485[^.;|]{0,60}not used|no RS-?485"),
    "uart": re.compile(r"(?i)\bnot (?:a|the) (?:host )?(?:link|serial)|serial (?:host )?link[^.]{0,60}(?:removed|withdrawn)|C25[^.]{0,40}(?:removed|withdrawn)"),
    "wab": re.compile(r"(?i)WAB-01[^.]{0,60}withdrawn|replaces (?:the )?(?:bracket )?WAB-01"),
    "lead": re.compile(r"(?i)\bremoved\b|\bwithdrawn\b"),
}
GONE_OF = {"TZBOT": "wireless", "WCM-500": "wireless", "wireless charging": "wireless", "charging receiver": "wireless",
           "receiver cut-out or frame": "wireless", "space kept for wireless charging": "wireless", "Waveshare": "board", "SN65HVD230": "board",
           "RS485 as a used bus": "rs485", "UART host link": "uart", "WAB-01": "wab", "leads C25, C27, C49": "lead"}
INFO = {"KCHG"}
LATER = re.compile(r"(?i)\breserv|next cycle|for later|\bprepared\b")   # "not fitted, the space is reserved for later" is not "gone"


def is_gone(gone, text):
    return bool(gone and gone.search(text) and not LATER.search(text))


HEAD_LABEL = re.compile(r"(?i)^\s*history\b|\(historical|\bhistorical\b|\(?record of|kept as hist|dated history|\(history[;)]")
PARA_LABEL = re.compile(r"(?i)^\s*(?:historical record|dated record|history, state of|record of the|record note|register state of|earlier count, kept as history)")
FILE_LABEL = re.compile(r"(?i)superseded layout|superseded record")
MESH = ("openarm_data.js", "model/openarm.js", "model/base_glb.js", "three-r160", ".svg", "upper_cad.json")
BINARY_LIKE = (".step", ".stl", ".png", ".jpg", ".mp4", ".woff2", ".glb", ".pdf", ".zip")
BLOCK_TAGS = ("li", "p", "tr", "dd", "figcaption", "details", "h2", "h3", "h4", "td", "caption", "text", "option", "button")


def tracked(root):
    out = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"], capture_output=True, check=True).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]


def html_scope(t, i):
    """(start, end) of the block around offset i, section id, block name."""
    s = t.rfind("<section", 0, i)
    e = t.find("</section>", i)
    sid = ""
    if s >= 0 and t.rfind("</section>", s, i) < 0:
        m = re.match(r"<section[^>]*\bid=\"([^\"]+)\"", t[s:s + 300])
        sid = m.group(1) if m else "(section without id)"
    gen = ""
    for kind in ("GEN", "REV23"):
        a = t.rfind("<!--%s:" % kind, 0, i)
        b = t.rfind("<!--/%s:" % kind, 0, i)
        if a > b:
            gen = "%s:%s" % (kind, re.match(r"<!--\w+:(\w+)", t[a:a + 60]).group(1))
    scr = t.rfind("<script", 0, i)
    if scr >= 0 and t.rfind("</script>", scr, i) < 0:
        # embedded data: the object the hit stands in (balanced braces around it, at most 6000 characters)
        a, depth = i, 0
        while a > 0 and i - a < 6000:
            c = t[a]
            if c == "}":
                depth += 1
            elif c == "{":
                if depth == 0:
                    break
                depth -= 1
            a -= 1
        b = t.find("}", i)
        key = re.search(r"\"([^\"]{1,40})\":\s*$", t[max(0, a - 60):a])
        return a, b + 1, "script", "data %s" % (key.group(1) if key else "")
    best = None
    for tag in BLOCK_TAGS:
        a = max(t.rfind("<%s>" % tag, 0, i), t.rfind("<%s " % tag, 0, i))
        if a < 0 or t.find("</%s>" % tag, a, i) >= 0:
            continue
        if best is None or a > best[0]:
            best = (a, tag)
    a, b = max(0, i - 200), i + 200
    if best:
        a, tag = best
        a2 = max(t.rfind("<tr>", 0, i), t.rfind("<tr ", 0, i))
        if a2 >= 0 and t.find("</tr>", a2, i) < 0:   # a table row is read as one statement
            a, tag = a2, "tr"
        b = t.find("</%s>" % tag, i)
        b = b if b > 0 else i + 300
    if gen:
        sid = "%s [%s]" % (sid, gen)
    return a, b, sid, gen or "static"


def plain(x):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x)).strip()


def head_and_para(seg):
    h = re.search(r"<(h1|h2|h3|summary)[^>]*>(.*?)</\1>", seg, re.S)
    p = re.search(r"<p[^>]*>(.*?)</p>", seg, re.S)
    return plain(h.group(2)) if h else "", plain(p.group(1)) if p else ""


def history_ranges(t, rel):
    """[(start, end, why)] of the parts of a page that are labelled as history as a whole."""
    out = []
    if rel.endswith("progress.html"):
        m = re.search(r'<section[^>]*\bid="history"', t)
        i = m.start() if m else -1
        if i >= 0:
            j = t.find("<script", i)
            out.append((i, j if j > 0 else len(t), "below 'Everything below this point is a dated record'"))
    for tag in ("section", "details"):
        stack = []
        for m in re.finditer(r"<(/?)%s\b[^>]*>" % tag, t):
            if m.group(1):
                if stack:
                    a = stack.pop()
                    seg = t[a:m.end()]
                    h, p = head_and_para(seg[:9000])
                    if HEAD_LABEL.search(h):
                        out.append((a, m.end(), "heading '%s'" % h[:50]))
                    elif PARA_LABEL.search(p):
                        out.append((a, m.end(), "first paragraph '%s'" % p[:50]))
            else:
                stack.append(m.start())
    if rel.endswith("progress.html"):   # the embedded rows of section #trace (classification of the audit of 19 Oct 2026, kept as history)
        for m in re.finditer(r'\{"id": "(?:P03|UC1)-\d+[^}]*\}', t):
            out.append((m.start(), m.end(), "data row of section #trace, kept as history"))
    # an h3 or h4 with its own banner, up to the next heading of the same level
    for m in re.finditer(r"<(h[34])[^>]*>(.*?)</\1>", t, re.S):
        if HEAD_LABEL.search(plain(m.group(2))):
            n = re.search(r"<(?:h2|%s)\b|</section>" % m.group(1), t[m.end():])
            out.append((m.start(), m.end() + (n.start() if n else 0), "heading '%s'" % plain(m.group(2))[:50]))
    return out


def sentence(scope, k):
    """The sentence of the scope around offset k (tags are sentence borders only for li, p, td, br; an entry of a list of
    geometry issues, "; GI-036 ...", is a sentence of its own)."""
    a = max(scope.rfind(x, 0, k) for x in (". ", ".</", ": <", "<li", "<p", "<td", "<br", "; GI-"))
    b = min([x for x in (scope.find(y, k) for y in (". ", ".</", "</li", "</p", "</td", "<br", "; GI-")) if x >= 0] or [len(scope)])
    return scope[max(a, 0):b + 1]


def line_scope(lines, starts, i):
    import bisect
    n = bisect.bisect_right(starts, i) - 1
    return n


def md_date_section(t, i):
    """Date (YYYY-MM-DD) of the '## ' section of a Markdown record that holds offset i, or None."""
    months = {m: k + 1 for k, m in enumerate("January February March April May June July August September October November December".split())}
    h = None
    for m in re.finditer(r"(?m)^## (.*)$", t):
        if m.start() > i:
            break
        h = m.group(1)
    if not h:
        return None, ""
    m = re.search(r"(\d{4})-(\d\d)-(\d\d)", h)
    if m:
        return m.group(0), h
    m = re.search(r"\b(\d{1,2}) (%s) (\d{4})" % "|".join(months), h)
    if m:
        return "%s-%02d-%02d" % (m.group(3), months[m.group(2)], int(m.group(1))), h
    return None, h


def superseded_lines(lines):
    """Line numbers between the comments "# superseded begin" and "# superseded end"."""
    out, on = set(), False
    for n, x in enumerate(lines):
        if re.match(r"\s*# superseded begin\b", x):
            on = True
        if on:
            out.add(n)
        if re.match(r"\s*# superseded end\b", x):
            on = False
    return out


def scan_file(root, rel, overlay=None):
    p = root / rel
    if overlay and (overlay / rel).is_file():
        p = overlay / rel
    try:
        t = p.read_bytes().decode("utf-8")
    except (UnicodeDecodeError, OSError):
        return []
    page = rel.endswith(".html")
    if page:
        t = re.sub(r"url\(data:[^)]*\)", lambda m: " " * len(m.group(0)), t)
        # the minified store application and the mesh data are not page content
        t = re.sub(r"<script>window\.OPENARM=.*?</script>", lambda m: " " * len(m.group(0)), t, flags=re.S)
    hist = history_ranges(t, rel) if page else []
    starts = [0] + [m.end() for m in re.finditer("\n", t)]
    lines = t.split("\n")
    head = "\n".join(lines[:45])
    blocks = superseded_lines(lines)
    sup = t.find('"superseded":{"geometry"') if rel.endswith("placement.json") else -1
    out = []
    for term, (pat, near, clear) in TERMS.items():
        gone = GONE.get(GONE_OF.get(term))
        for m in re.finditer(pat, t):
            i = m.start()
            n = bisect.bisect_right(starts, i) - 1
            if near:
                lo, hi = max(0, i - 90), m.end() + 90
                if page:   # the word must stand in the same table row, not in the neighbour row
                    a, b = html_scope(t, i)[:2]
                    if t[a:b].startswith("<tr"):
                        lo, hi = max(lo, a), min(hi, b)
                if not re.search(near, t[lo:hi]):
                    continue
            if clear and re.search(clear, t[max(0, i - 70):m.end() + 70]):
                continue
            where, state, why = "line %d" % (n + 1), "live", ""
            if term in INFO:
                state, why = "info", "counted only (ruling R3 keeps the rows)"
                if page:
                    where = "section %s" % html_scope(t, i)[2]
            elif rel.startswith("evidence/"):
                state, why = "history", "dated evidence folder"
            elif rel in ("CHANGELOG.md", "STATE.md"):
                d, h = md_date_section(t, i)
                where = "line %d, section '%s'" % (n + 1, h[:60])
                if d and d < UPDATE_DAY:
                    state, why = "history", "dated entry of %s" % d
                elif LABEL.search(lines[n]):
                    state, why = "history", "label in the line"
                elif is_gone(gone, lines[n]):
                    state, why = "gone", "the line says it is removed"
            elif page:
                a, b, sid, block = html_scope(t, i)
                where = "section %s, %s" % (sid, block)
                scope, k = t[a:b], i - a
                sent = scope if (scope.startswith("<tr") or block.startswith("data ")) else sentence(scope, k)
                banner = re.match(r"<p class=\"banner[^\"]*\"", scope) is not None
                r = next((w for x, y, w in hist if x <= i < y), None)
                if re.search(r"(?i)supersed", sent) or (LABEL.search(sent) and not banner) or (LABEL.search(plain(scope)[:160]) and not banner):
                    state, why = "history", "label in the sentence, the row or at the head of the block"
                elif is_gone(gone, plain(sent)):
                    state, why = "gone", "the sentence says it is not in the design"
                elif r and not banner:
                    state, why = "history", r
                elif r and banner:
                    why = "sentence of today inside a history banner"
            elif rel.endswith(".json"):
                if 0 <= sup < i:
                    state, why = "history", "placement.json rev23.superseded"
                else:
                    a, b = t.rfind("{", 0, i), t.find("}", i)
                    if LABEL.search(t[a:b]):
                        state, why = "history", "label in the object"
                    elif is_gone(gone, t[a:b]):
                        state, why = "gone", "the object says it is removed"
                    elif re.search(r'"superseded_parts": \[[^\]]*$', t[max(0, i - 4000):i]):
                        state, why = "history", "list superseded_parts"
                where = "offset %d" % i
            else:
                line = lines[n]
                a = n   # comment block or docstring paragraph around the line
                while a > 0 and lines[a - 1].strip() and n - a < 6:
                    a -= 1
                if LABEL.search(line):
                    state, why = "history", "label in the line"
                elif n in blocks:
                    state, why = "history", "between superseded begin and superseded end"
                elif rel.endswith("page_fixes.yaml") and line.lstrip().startswith("old:"):
                    state, why = "history", "old text of a page fix"
                elif is_gone(gone, line):
                    state, why = "gone", "the line says it is removed"
                elif rel.endswith((".py", ".yaml", ".js")) and line.lstrip().startswith(("#", "//", "*")) and LABEL.search("\n".join(lines[a:n + 3])):
                    state, why = "history", "label in the comment block"
                elif rel.endswith((".py", ".yaml", ".js", ".csv", ".md")) and FILE_LABEL.search(head):
                    state, why = "history", "file header label"
            out.append({"term": term, "file": rel, "where": where, "state": state, "why": why, "hit": m.group(0),
                        "context": re.sub(r"\s+", " ", t[max(0, i - 170):m.end() + 170])})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("root")
    ap.add_argument("--out", default=".")
    ap.add_argument("--tag", default="before")
    ap.add_argument("--overlay")
    ap.add_argument("--gate", action="store_true")
    a = ap.parse_args()
    root = Path(a.root)
    rows, skipped = [], 0
    for rel in tracked(root):
        if rel.lower().endswith(BINARY_LIKE) or any(x in rel for x in MESH) or not (root / rel).is_file():
            skipped += 1
            continue
        rows += scan_file(root, rel, Path(a.overlay) if a.overlay else None)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / ("old_terms_%s.tsv" % a.tag), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["term", "file", "where", "state", "why", "hit", "context"], delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    c = Counter((r["term"], "evidence/ (dated folders)" if r["file"].startswith("evidence/") else r["file"], r["state"]) for r in rows)
    states = ("live", "history", "gone", "info")
    with open(out / ("old_terms_%s_summary.tsv" % a.tag), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["term", "file"] + list(states))
        for k in sorted({k[:2] for k in c}):
            w.writerow(list(k) + [c.get(k + (x,), 0) for x in states])
    n = Counter(r["state"] for r in rows)
    print("old terms (%s): %d hits in %d files; live %d, history %d, gone %d, info %d; %d files without text skipped" % (
        a.tag, len(rows), len({r["file"] for r in rows}), n["live"], n["history"], n["gone"], n["info"], skipped))
    for t in TERMS:
        h = [r for r in rows if r["term"] == t]
        if h:
            k = Counter(r["state"] for r in h)
            print("  %-33s live %4d in %2d files, history %4d, gone %3d, info %3d" % (t, k["live"], len({r["file"] for r in h if r["state"] == "live"}),
                                                                                    k["history"], k["gone"], k["info"]))
    return 1 if a.gate and n["live"] else 0


if __name__ == "__main__":
    sys.exit(main())
