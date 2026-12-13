"""Write a machine-readable index of the documentation at build time.

Outputs (in the built site):
  docs-index.json  every page that is not a template stub: url, title, description, status, tags, the source file
                   and the commit it was built from; plus the facts of data/docs_facts.yaml with their sources
  llms.txt         a short guide for AI tools (llmstxt.org format): the pages grouped by menu section
  llms-full.txt    the Markdown text of those pages, each under a header with its URL, source file and commit

Pages marked `search: exclude: true` (stubs, see scripts/mark_stubs.py) are left out of all three files. The files
contain only what is already public on the site. The functions below take plain data so that they can be tested
without MkDocs (scripts/tests/test_docs_index.py).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import subprocess

import yaml

SCHEMA_VERSION = 1
MODEL_COVERAGE_FILE = "assets/roadmap/model/bom_coverage.csv"
SUMMARY = (
    "OpenAMRobot is an open-source mobile manipulator: a ROS 2 mobile base, a lift and two OpenArm 2.0 arms. "
    "These pages document it. Today the documented, runnable path is the rc.1 Digital Twin in simulation on "
    "Ubuntu 24.04; nothing here is hardware, physical or safety acceptance unless a page says so."
)

_PAGES: list[dict] = []

# Files that are not documentation pages even though MkDocs builds them.
SKIP_PREFIXES = ("assets/", "templates/", "includes/")
SKIP_FILES = ("404.md",)
FOLDER_SECTIONS = {
    "reference": "Reference", "learn": "Learn", "foundations": "Learn", "build": "Build and operate",
    "use": "Build and operate", "configure": "Build and operate", "customize": "Build and operate",
    "maintain": "Build and operate", "business": "Business", "solutions": "Solutions", "academy": "Project",
    "about": "Project", "community": "Project", "paths": "Start here", "start-here": "Start here",
    "safety": "Safety",
}
# A confidential name must never reach the index; it is matched by the SHA-256 of the lower-case word, so that
# this file does not spell it (same rule as scripts/check_roadmap.py).
PRIVATE_TERM_HASHES = frozenset({"825f8c148027f1a6e404fc8912d13a17186212f3f648b95b27b27bca385a584b"})


def private_word(text: str):
    for w in re.findall(r"[A-Za-z][A-Za-z0-9_-]*", text):
        if hashlib.sha256(w.lower().encode()).hexdigest() in PRIVATE_TERM_HASHES:
            return w
    return None


def contains_private_term(value: object) -> bool:
    if isinstance(value, str):
        return private_word(value) is not None
    if isinstance(value, dict):
        return any(contains_private_term(key) or contains_private_term(item) for key, item in value.items())
    if isinstance(value, list):
        return any(contains_private_term(item) for item in value)
    return False


def skipped(src_uri: str) -> bool:
    return src_uri in SKIP_FILES or src_uri.startswith(SKIP_PREFIXES)


def fallback_section(src_uri: str) -> str:
    first = src_uri.split("/", 1)[0]
    if "/" not in src_uri:
        return "Start here" if src_uri == "index.md" else "Other"
    return FOLDER_SECTIONS.get(first, "Other")


def _git(root: Path, *args: str) -> str:
    try:
        out = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return ""
    return out.stdout.strip() if out.returncode == 0 else ""


def strip_front_matter(text: str) -> str:
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            return text[end + 4:].lstrip("\n")
    return text


def is_stub(meta: dict) -> bool:
    search = meta.get("search") if isinstance(meta, dict) else None
    return bool(isinstance(search, dict) and search.get("exclude"))


def page_record(src_uri: str, url: str, title: str, markdown: str, meta: dict, section: str, commit: str | None) -> dict:
    description = str(meta.get("description") or "").strip()
    return {
        "url": url,
        "title": title,
        "description": description,
        "section": section,
        "status": str(meta.get("status") or ""),
        "tags": [str(t) for t in (meta.get("tags") or [])],
        "source_file": "docs/" + src_uri,
        "source_commit": commit,
        "words": len(re.findall(r"\w+", markdown)),
    }


def build_index(pages: list[dict], facts: dict, site_url: str, built_from: str) -> dict:
    out_facts = []
    for f in facts.get("facts", []):
        item = dict(f)
        item["built_from_commit"] = built_from
        out_facts.append(item)
    return {
        "schema_version": SCHEMA_VERSION,
        "site_url": site_url,
        "built_from_commit": built_from,
        "note": "Template stub pages are not listed. source_commit is the last commit to change the source file, or null when per-file history is unavailable.",
        "facts": out_facts,
        "pages": pages,
    }


def render_llms(index: dict) -> str:
    lines = ["# OpenAMRobot documentation", "", "> " + SUMMARY, ""]
    by_section: dict[str, list[dict]] = {}
    for p in index["pages"]:
        by_section.setdefault(p["section"] or "Other", []).append(p)
    for section, items in by_section.items():
        lines += ["## " + section, ""]
        for p in items:
            desc = (": " + p["description"]) if p["description"] else ""
            lines.append("- [%s](%s)%s" % (p["title"], p["url"], desc))
        lines.append("")
    lines += [
        "## Machine-readable index",
        "",
        "- [docs-index.json](%sdocs-index.json): every page above with its source file, commit when available, and the release facts" % index["site_url"],
        "- [llms-full.txt](%sllms-full.txt): the text of every page above" % index["site_url"],
        "",
    ]
    return "\n".join(lines)


def render_full(index: dict, texts: dict[str, str]) -> str:
    chunks = []
    for p in index["pages"]:
        body = texts.get(p["url"], "")
        source_commit = p["source_commit"]
        short_commit = source_commit[:12] if source_commit else "unknown"
        chunks.append(
            "# %s\n\nURL: %s\nSource: %s (commit %s)\n\n%s\n" % (p["title"], p["url"], p["source_file"], short_commit, body.strip())
        )
    return "\n---\n\n".join(chunks)


def section_of(page) -> str:
    top = None
    for a in getattr(page, "ancestors", []) or []:
        top = a
    return getattr(top, "title", "") or ""


def on_page_markdown(markdown, page, config, files):
    if is_stub(page.meta) or skipped(page.file.src_uri):
        return markdown
    hit = private_word(markdown)
    if hit:
        raise ValueError("docs_index: %s contains a private term; the index is not written" % page.file.src_uri)
    site_url = config["site_url"]
    rec = page_record(page.file.src_uri, site_url + page.url, page.title or "", markdown, page.meta, section_of(page) or fallback_section(page.file.src_uri), None)
    rec["_text"] = strip_front_matter(markdown)
    _PAGES.append(rec)
    return markdown


def on_post_build(config):
    root = Path(config["config_file_path"]).resolve().parent
    site_dir = Path(config["site_dir"])
    built_from = _git(root, "rev-parse", "HEAD")
    facts_path = root / "data" / "docs_facts.yaml"
    facts = yaml.safe_load(facts_path.read_text(encoding="utf-8")) if facts_path.exists() else {}
    pages = [{k: v for k, v in p.items() if k != "_text"} for p in _PAGES]
    texts = {p["url"]: p["_text"] for p in _PAGES}
    _PAGES.clear()
    index = build_index(pages, facts, config["site_url"], built_from)
    sources = pages
    coverage_path = site_dir / MODEL_COVERAGE_FILE
    if coverage_path.is_file():
        coverage = {
            "url": config["site_url"] + MODEL_COVERAGE_FILE,
            "source_file": "docs/" + MODEL_COVERAGE_FILE,
            "source_commit": None,
            "sha256": hashlib.sha256(coverage_path.read_bytes()).hexdigest(),
        }
        index["model_coverage"] = coverage
        sources = [*pages, coverage]
    if _git(root, "rev-parse", "--is-shallow-repository") == "false":
        for source in sources:
            source["source_commit"] = _git(root, "log", "-1", "--format=%H", "--", source["source_file"]) or None
    outputs = {
        "docs-index.json": index,
        "llms.txt": render_llms(index),
        "llms-full.txt": render_full(index, texts),
    }
    for name, value in outputs.items():
        if contains_private_term(value):
            raise ValueError(f"docs_index: {name} contains a private term; the index is not written")
    outputs["docs-index.json"] = json.dumps(index, indent=2, ensure_ascii=False) + "\n"
    for name, value in outputs.items():
        (site_dir / name).write_text(value, encoding="utf-8")
