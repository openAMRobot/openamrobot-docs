#!/usr/bin/env python3
"""Move the fonts of the roadmap pages out of the HTML into shared files.

Each roadmap page used to carry its fonts as base64 inside the page (about 240 KB per page, the same nine fonts on
every page). This script writes every embedded font once to docs/assets/roadmap/fonts/<family>-<weight>-<hash>.woff2
and changes the @font-face rule to url(fonts/<file>). The browser then loads each font once and caches it for all
pages. Running it again changes nothing.

    python3 scripts/roadmap_fonts.py          # rewrite the pages
    python3 scripts/roadmap_fonts.py --check  # exit 1 if a page still embeds a font
"""
import base64
import hashlib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent / "docs" / "assets" / "roadmap"
PAGES = ("index", "robot", "exploded", "hardware", "architecture", "progress")
RULE = re.compile(r'(@font-face\{font-family:"([^"]+)";font-style:normal;font-weight:(\d+);[^}]*?src:url\()data:font/woff2;base64,([A-Za-z0-9+/=]+)(\))')


def main(argv):
    check = "--check" in argv
    fonts = ROOT / "fonts"
    left = 0
    for name in PAGES:
        path = ROOT / (name + ".html")
        text = path.read_text(encoding="utf-8")

        def swap(m):
            nonlocal left
            if check:
                left += 1
                return m.group(0)
            data = base64.b64decode(m.group(4))
            digest = hashlib.sha256(data).hexdigest()[:8]
            fname = "%s-%s-%s.woff2" % (m.group(2).lower().replace(" ", "-"), m.group(3), digest)
            fonts.mkdir(exist_ok=True)
            (fonts / fname).write_bytes(data)
            return m.group(1) + "fonts/" + fname + m.group(5)

        new = RULE.sub(swap, text)
        if not check and new != text:
            path.write_text(new, encoding="utf-8")
    if check:
        print("%d embedded fonts left" % left)
        return 1 if left else 0
    print("fonts in %s: %d files" % (fonts, len(list(fonts.glob("*.woff2")))))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
