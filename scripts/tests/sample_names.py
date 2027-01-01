# SPDX-License-Identifier: MIT
"""A list of made-up names for the tests: private_names.py reads it in place of the real list, which stands in no repository."""
import os
import tempfile
from unittest.mock import patch

LEAD, ELECTRICAL, MECHANICAL, PARTNER = "Zqalpha", "Zqbeta", "Zqgamma", "Zqxprobe"
ROWS = (("1", "block", "person", "text", LEAD, "sample", "the project lead"),
        ("2", "block", "person", "text", ELECTRICAL, "sample", "the electrical and firmware lead"),
        ("3", "block", "person", "text", MECHANICAL, "sample", "the mechanical owner"),
        ("4", "block", "customer", "regex", "(?i)" + PARTNER, "sample", ""))


def install():
    """Puts the sample list in force and gives the function that takes it back (for unittest.addModuleCleanup)."""
    fd, path = tempfile.mkstemp(suffix=".tsv")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write("# index\tscope\tkind\tmatch\tstring\tnote\tpublic role\n" + "".join("\t".join(r) + "\n" for r in ROWS))
    p = patch.dict(os.environ, {"OAMR_PRIVATE_STRINGS": path})
    p.start()
    return lambda: (p.stop(), os.remove(path))
