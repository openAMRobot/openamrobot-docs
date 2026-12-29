# SPDX-License-Identifier: MIT
"""Names that a public page must not carry: first names of the internal owner columns, partner and customer names.

The list is one file outside every repository, named by the environment variable OAMR_PRIVATE_STRINGS. Its lines are tab separated:
index, scope, kind, match (text or regex), string, note, public role.

Without the variable (GitHub Actions, a contributor's PC) rules() is empty and the checks on names are left out; the pre-push
guard of the design PC reads every push with the full list. An import that cleans a workbook for publication calls
rules(required=True) and stops without the list. A message names the index of a string, never the string.
"""
import os
import re
import sys

VARIABLE = "OAMR_PRIVATE_STRINGS"
said = []


class Rule:
    def __init__(self, index, kind, regex, role):
        self.index, self.kind, self.role = index, kind, role
        flags = re.I if regex.startswith("(?i)") else 0
        body = regex.removeprefix("(?i)")
        self.rx = re.compile(r"(?<!\w)(?:%s)(?!\w)" % body, flags)
        # on a finished page a GitHub handle, a path and a hyphenated word are not a person's name
        self.page_rx = re.compile(r"(?<![@/\w-])(?:%s)(?![-\w])" % body, flags) if kind == "person" else self.rx


def rules(*kinds, required=False):
    path = os.environ.get(VARIABLE)
    if not path:
        if required:
            raise SystemExit("%s is not set: the names that must stay out are not known, nothing is written" % VARIABLE)
        if not said:
            said.append(1)
            print("note: %s is not set, the checks on names are left out" % VARIABLE, file=sys.stderr)
        return []
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            c = line.rstrip("\r\n").split("\t")
            if line.startswith("#") or not line.strip():
                continue
            if len(c) < 6 or c[1] not in ("block", "warn", "t10", "redact", "words") or c[3] not in ("text", "regex"):
                raise SystemExit("a line of the list named by %s is not an entry" % VARIABLE)
            if c[1] != "block" or c[2] not in (kinds or ("person", "customer")):
                continue
            regex = c[4] if c[3] == "regex" else "(?i)" + r"\s+".join(map(re.escape, c[4].split()))
            out.append(Rule(int(c[0]), c[2], regex, c[6] if len(c) > 6 and c[6] else "the owner"))
    if not out:
        raise SystemExit("the list named by %s holds no name" % VARIABLE)
    return out


def hits(text, *kinds, page=False, required=False):
    """Indexes of the names that the text holds. page: a finished page, where GitHub handles and links are allowed."""
    return [r.index for r in rules(*kinds, required=required) if (r.page_rx if page else r.rx).search(text)]
