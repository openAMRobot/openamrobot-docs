#!/usr/bin/env python3
"""Offline link check of the built site, for a PC without lychee.

  python3 offline_links.py SITE_DIR

Scope of the CI step "Check generated links" (lychee --offline --root-dir site 'site/**/*.html'): every local link
(href, src) of every HTML file must point to an existing file or folder. Links with a scheme (http, https, mailto,
tel, data, javascript) and pure fragments are not checked. Exit 1 when a local target is missing.
"""
import os
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit


class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k in ("href", "src", "poster") and v:
                self.links.append(v)


def main():
    site = os.path.abspath(sys.argv[1])
    files = bad = checked = 0
    missing = {}
    for dp, _, fn in os.walk(site):
        for f in fn:
            if not f.endswith(".html"):
                continue
            files += 1
            path = os.path.join(dp, f)
            p = Links()
            try:
                p.feed(open(path, encoding="utf-8", errors="replace").read())
            except Exception as exc:   # a page the parser cannot read is reported, not skipped
                missing.setdefault(os.path.relpath(path, site), []).append("parse error: %s" % exc)
                bad += 1
                continue
            for link in p.links:
                u = urlsplit(link.strip())
                if u.scheme or link.startswith(("//", "#")) or not u.path:
                    continue
                target = unquote(u.path)
                full = os.path.normpath(os.path.join(site, target.lstrip("/")) if target.startswith("/") else os.path.join(dp, target))
                checked += 1
                if not os.path.exists(full):
                    bad += 1
                    missing.setdefault(os.path.relpath(path, site).replace(os.sep, "/"), []).append(link)
    print("offline link check: %d HTML files, %d local links, %d missing" % (files, checked, bad))
    for page in sorted(missing):
        print("  %s: %s" % (page, "; ".join(sorted(set(missing[page]))[:6])))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
