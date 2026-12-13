#!/usr/bin/env python3
"""Find template stub pages and keep them out of search and the sitemap.

A stub is a page that carries the "Under development" badge and has almost no text of its own once the lines that
every stub shares are removed. The files and URLs stay; only the page metadata changes:

    search:
      exclude: true

`search.exclude` is read by the Material search and by overrides/sitemap.xml, and overrides/main.html writes a
`noindex` robots tag. Remove the key when a stub gets real content.

Usage:
    python3 scripts/mark_stubs.py            # list stubs that are not yet marked, and marked pages that have real text
    python3 scripts/mark_stubs.py --write    # add the marker to unmarked stubs
    python3 scripts/mark_stubs.py --check    # exit 1 if either list is non-empty (for CI)
"""
import collections
import pathlib
import re
import sys

DOCS = pathlib.Path(__file__).resolve().parent.parent / "docs"
BADGE = 'oamr-status--planned">Under development'
MARK = "search:\n  exclude: true\n"
OWN_WORDS_MAX = 150      # stubs have 83 own words at most; the one real page with the badge has about 780
SHARED_MIN_PAGES = 8     # a line found in at least this many badge pages is template text


def split(text):
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            return text[4:end + 1], text[end + 4:].lstrip("\n")
    return "", text


def marked(front):
    return re.search(r"^search:\s*\n\s+exclude:\s*true\s*$", front, re.M) is not None


def load():
    pages = {}
    for p in sorted(DOCS.rglob("*.md")):
        t = p.read_text(encoding="utf-8")
        front, body = split(t)
        pages[p] = (front, body, BADGE in body[:3000] or BADGE in t[:3500])
    return pages


def classify(pages):
    badge_pages = [p for p, (_, _, b) in pages.items() if b]
    counts = collections.Counter()
    for p in badge_pages:
        counts.update({l.strip() for l in pages[p][1].splitlines() if l.strip()})
    shared = {l for l, n in counts.items() if n >= SHARED_MIN_PAGES}
    own = {}
    for p in badge_pages:
        lines = [l for l in pages[p][1].splitlines() if l.strip() and l.strip() not in shared]
        own[p] = len(re.findall(r"\w+", " ".join(lines)))
    stubs = {p for p in badge_pages if own[p] <= OWN_WORDS_MAX}
    return stubs, own


def main(argv):
    pages = load()
    stubs, own = classify(pages)
    unmarked = sorted(p for p in stubs if not marked(pages[p][0]))
    wrongly = sorted(p for p, (f, _, _) in pages.items() if marked(f) and p not in stubs)
    rel = lambda p: p.relative_to(DOCS).as_posix()
    if "--write" in argv:
        for p in unmarked:
            front, body, _ = pages[p]
            text = p.read_text(encoding="utf-8")
            if text.startswith("---\n"):
                end = text.find("\n---", 4)
                new = text[:end + 1] + MARK + text[end + 1:]
            else:
                new = "---\n" + MARK + "---\n\n" + text
            p.write_text(new, encoding="utf-8")
        print("marked %d stub pages" % len(unmarked))
        return 0
    print("stubs: %d, unmarked: %d, marked but with real text: %d" % (len(stubs), len(unmarked), len(wrongly)))
    for p in unmarked:
        print("  unmarked stub:", rel(p))
    for p in wrongly:
        print("  marked but not a stub (own words %s):" % own.get(p, "n/a"), rel(p))
    if "--check" in argv and (unmarked or wrongly):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
