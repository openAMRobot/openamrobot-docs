"""Read-only data layer of the OpenAMRobot docs MCP server (no MCP imports, easy to test).

Reads the files that the docs build publishes (hooks/docs_index.py): docs-index.json and llms-full.txt, and the
public model-coverage table of the roadmap. It never writes, never follows a path or URL that the caller supplies,
and only reads from one base: a local directory (the built site) or an https base URL.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
from pathlib import Path
import re
import urllib.request

MAX_BYTES = 8_000_000
INDEX_FILE = "docs-index.json"
FULL_FILE = "llms-full.txt"
COVERAGE_FILE = "assets/roadmap/model/bom_coverage.csv"
HEADER = re.compile(r"^# (.+)\n\nURL: (\S+)\nSource: (\S+) \(commit (\w+)\)\n\n", re.M)
COVERAGE_FIELDS = ("id", "part", "qty", "subsystem", "onboard", "class", "model_qty", "model_component", "mass_kg", "drawn", "reason_not_drawn")


def read_bytes(base: str, name: str) -> bytes:
    """Read one fixed file from the base. The base is a directory or an https URL; `name` is never user input."""
    if base.startswith("https://"):
        url = base.rstrip("/") + "/" + name
        with urllib.request.urlopen(url, timeout=30) as r:  # noqa: S310 (https only, fixed names)
            data = r.read(MAX_BYTES + 1)
    elif base.startswith(("http://", "file:")):
        raise ValueError("only a directory or an https URL is accepted as the data base")
    else:
        data = (Path(base) / name).read_bytes()
    if len(data) > MAX_BYTES:
        raise ValueError("%s is larger than %d bytes" % (name, MAX_BYTES))
    return data


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9][a-z0-9_.+-]*", text.lower())


def parse_full(text: str) -> dict[str, str]:
    """Map page URL to its text from llms-full.txt."""
    text = text.replace("\r\n", "\n")
    marks = list(HEADER.finditer(text))
    out = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        body = text[m.end():end]
        body = re.sub(r"\n---\n\n$", "", body.rstrip("\n") + "\n\n") if body.rstrip().endswith("---") else body
        out[m.group(2)] = body.strip()
    return out


class Docs:
    def __init__(self, base: str):
        self.base = base
        self.index = json.loads(read_bytes(base, INDEX_FILE))
        if self.index.get("schema_version") != 1:
            raise ValueError("unsupported docs-index.json schema_version %r" % self.index.get("schema_version"))
        self.pages = self.index["pages"]
        self.texts = parse_full(read_bytes(base, FULL_FILE).decode("utf-8"))
        self._df: dict[str, int] = {}
        self._tok = []
        for p in self.pages:
            t = {"title": set(tokens(p["title"])), "desc": set(tokens(p["description"])), "body": set(tokens(self.texts.get(p["url"], "")))}
            self._tok.append(t)
            for w in t["title"] | t["desc"] | t["body"]:
                self._df[w] = self._df.get(w, 0) + 1
        self._coverage = None

    def provenance(self, p: dict) -> dict:
        return {"url": p["url"], "source_file": p["source_file"], "source_commit": p["source_commit"],
                "built_from_commit": self.index["built_from_commit"]}

    def sections(self) -> list[dict]:
        counts: dict[str, int] = {}
        for p in self.pages:
            counts[p["section"]] = counts.get(p["section"], 0) + 1
        return [{"section": s, "pages": n} for s, n in sorted(counts.items())]

    def search(self, query: str, section: str | None = None, limit: int = 5) -> list[dict]:
        limit = max(1, min(int(limit), 20))
        q = [w for w in tokens(query)]
        if not q:
            return []
        n = len(self.pages)
        scored = []
        for p, t in zip(self.pages, self._tok):
            if section and p["section"].lower() != section.lower():
                continue
            s = 0.0
            for w in q:
                idf = math.log(1 + n / (1 + self._df.get(w, 0)))
                s += idf * (5 * (w in t["title"]) + 3 * (w in t["desc"]) + 1 * (w in t["body"]))
            if s > 0:
                scored.append((s, p))
        scored.sort(key=lambda x: -x[0])
        out = []
        for s, p in scored[:limit]:
            out.append({"title": p["title"], "section": p["section"], "description": p["description"], "score": round(s, 2),
                        "snippet": self._snippet(self.texts.get(p["url"], ""), q), **self.provenance(p)})
        return out

    @staticmethod
    def _snippet(text: str, q: list[str], width: int = 240) -> str:
        low = text.lower()
        pos = min([i for i in (low.find(w) for w in q) if i >= 0] or [0])
        start = max(0, pos - width // 4)
        return re.sub(r"\s+", " ", text[start:start + width]).strip()

    def get_page(self, ref: str, max_chars: int = 20000) -> dict:
        """ref is a page URL or a source file as listed by search_docs. Anything else is refused."""
        ref = ref.strip()
        for p in self.pages:
            if ref in (p["url"], p["source_file"]):
                text = self.texts.get(p["url"], "")
                cut = len(text) > max_chars
                return {"title": p["title"], "section": p["section"], "status": p["status"], "tags": p["tags"],
                        "text": text[:max_chars], "truncated": cut, **self.provenance(p)}
        raise KeyError("no such page in the index: use a url or source_file returned by search_docs or list_pages")

    def list_pages(self, section: str | None = None) -> list[dict]:
        return [{"title": p["title"], "section": p["section"], "description": p["description"], **self.provenance(p)}
                for p in self.pages if not section or p["section"].lower() == section.lower()]

    def release_facts(self) -> list[dict]:
        return self.index["facts"]

    def part_model_coverage(self, query: str, limit: int = 10) -> list[dict]:
        """Rows of the public roadmap table bom_coverage.csv: which BOM lines are drawn in the 3D model. This is model
        coverage, not delivery or verification status."""
        if self._coverage is None:
            data = read_bytes(self.base, COVERAGE_FILE)
            coverage = self.index.get("model_coverage")
            if coverage is not None:
                if hashlib.sha256(data).hexdigest() != coverage["sha256"]:
                    raise ValueError("model coverage table does not match the docs index. Reload both files from the same site build.")
                provenance = self.provenance(coverage)
            else:
                provenance = {
                    "url": self.index["site_url"].rstrip("/") + "/" + COVERAGE_FILE,
                    "source_file": "docs/" + COVERAGE_FILE,
                    "source_commit": None,
                    "built_from_commit": None,
                }
            rows = csv.DictReader(io.StringIO(data.decode("utf-8")))
            self._coverage = [{**{k: row.get(k, "") for k in COVERAGE_FIELDS}, **provenance} for row in rows]
        q = tokens(query)
        out = []
        for r in self._coverage:
            hay = set(tokens(" ".join((r["id"], r["part"], r["subsystem"]))))
            if q and all(w in hay or any(w in h for h in hay) for w in q):
                out.append(r)
        return out[: max(1, min(int(limit), 50))]
