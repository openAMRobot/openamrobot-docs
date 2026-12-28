import asyncio
import hashlib
import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import core  # noqa: E402

COMMIT = "c" * 40
COVERAGE_COMMIT = "d" * 40
PAGES = [
    {"url": "https://x.org/a/", "title": "Quick start", "description": "Install and drive the twin", "section": "Try", "status": "active",
     "tags": [], "source_file": "docs/a.md", "source_commit": COMMIT, "words": 9},
    {"url": "https://x.org/b/", "title": "Hardware", "description": "Parts and the lift", "section": "Build", "status": "", "tags": [],
     "source_file": "docs/b.md", "source_commit": COMMIT, "words": 9},
]
FULL = ("# Quick start\n\nURL: https://x.org/a/\nSource: docs/a.md (commit %s)\n\nRun the drive demonstration with scn01_drive.\n\n---\n\n"
        "# Hardware\n\nURL: https://x.org/b/\nSource: docs/b.md (commit %s)\n\nThe lift has three stops.\n") % (COMMIT[:12], COMMIT[:12])
CSV = "id,part,part_number,qty,subsystem,onboard,class,geometry_source,position_source,model_qty,model_component,mass_kg,mass_source,drawn,reason_not_drawn\nLFT-001,Lift column,PN,1,Lift,y,CAD,g,p,1,lift,3.2,m,y,\n"


def make_base(*, coverage_provenance=True, line_ending="\n"):
    d = pathlib.Path(tempfile.mkdtemp())
    index = {"schema_version": 1, "site_url": "https://x.org/", "built_from_commit": COMMIT,
             "facts": [{"id": "f", "value": "v", "source": "docs/a.md"}], "pages": PAGES}
    (d / core.FULL_FILE).write_bytes(FULL.replace("\n", line_ending).encode("utf-8"))
    coverage_path = d / core.COVERAGE_FILE
    coverage_path.parent.mkdir(parents=True)
    coverage_data = CSV.encode("utf-8")
    coverage_path.write_bytes(coverage_data)
    if coverage_provenance:
        index["model_coverage"] = {
            "url": "https://x.org/" + core.COVERAGE_FILE,
            "source_file": "docs/" + core.COVERAGE_FILE,
            "source_commit": COVERAGE_COMMIT,
            "sha256": hashlib.sha256(coverage_data).hexdigest(),
        }
    (d / core.INDEX_FILE).write_text(json.dumps(index), encoding="utf-8")
    return str(d)


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.docs = core.Docs(make_base())

    def test_search_finds_by_title_and_body_with_provenance(self):
        r = self.docs.search("drive demonstration")
        self.assertEqual(r[0]["url"], "https://x.org/a/")
        self.assertEqual(r[0]["source_commit"], COMMIT)
        self.assertEqual(r[0]["built_from_commit"], COMMIT)
        self.assertIn("scn01_drive", r[0]["snippet"])

    def test_search_section_filter_and_empty_query(self):
        self.assertEqual(self.docs.search("lift", section="Try"), [])
        self.assertEqual(self.docs.search("   "), [])

    def test_get_page_only_for_known_refs(self):
        self.assertIn("three stops", self.docs.get_page("docs/b.md")["text"])
        for bad in ("../../etc/passwd", "/etc/passwd", "https://evil.example/", "docs/missing.md", ""):
            with self.assertRaises(KeyError):
                self.docs.get_page(bad)

    def test_get_page_truncates(self):
        r = self.docs.get_page("https://x.org/a/", max_chars=5)
        self.assertEqual(len(r["text"]), 5)
        self.assertTrue(r["truncated"])

    def test_windows_line_endings_preserve_page_text_and_search_snippets(self):
        docs = core.Docs(make_base(line_ending="\r\n"))
        self.assertIn("three stops", docs.get_page("docs/b.md")["text"])
        self.assertIn("scn01_drive", docs.search("drive demonstration")[0]["snippet"])

    def test_list_pages_returns_source_references(self):
        page, = self.docs.list_pages(section="build")
        self.assertEqual(page["source_file"], "docs/b.md")
        self.assertEqual(page["source_commit"], COMMIT)
        self.assertEqual(page["built_from_commit"], COMMIT)
        self.assertIn("three stops", self.docs.get_page(page["source_file"])["text"])

    def test_facts_carry_a_source(self):
        self.assertEqual(self.docs.release_facts()[0]["source"], "docs/a.md")

    def test_part_coverage_returns_public_columns_and_verified_source(self):
        row, = self.docs.part_model_coverage("lift")
        self.assertEqual(row["id"], "LFT-001")
        self.assertNotIn("part_number", row)
        self.assertEqual(row["url"], "https://x.org/" + core.COVERAGE_FILE)
        self.assertEqual(row["source_file"], "docs/" + core.COVERAGE_FILE)
        self.assertEqual(row["source_commit"], COVERAGE_COMMIT)
        self.assertEqual(row["built_from_commit"], COMMIT)

    def test_older_index_reports_unknown_coverage_revisions(self):
        docs = core.Docs(make_base(coverage_provenance=False))
        row, = docs.part_model_coverage("lift")
        self.assertEqual(row["url"], "https://x.org/" + core.COVERAGE_FILE)
        self.assertIsNone(row["source_commit"])
        self.assertIsNone(row["built_from_commit"])

    def test_coverage_from_a_different_build_is_rejected(self):
        base = make_base()
        (pathlib.Path(base) / core.COVERAGE_FILE).write_bytes((CSV + "\n").encode("utf-8"))
        with self.assertRaisesRegex(ValueError, "table does not match the docs index"):
            core.Docs(base).part_model_coverage("lift")

    def test_base_must_be_a_directory_or_https(self):
        for bad in ("http://x.org/", "file:///etc/"):
            with self.assertRaises(ValueError):
                core.read_bytes(bad, "docs-index.json")

    def test_schema_version_is_checked(self):
        d = pathlib.Path(make_base())
        (d / "docs-index.json").write_text(json.dumps({"schema_version": 2}))
        with self.assertRaises(ValueError):
            core.Docs(str(d))


@unittest.skipUnless(importlib.util.find_spec("mcp"), "mcp package not installed")  # optional package, added in #135
class ProtocolTests(unittest.TestCase):
    def test_tools_are_read_only_and_bad_ref_is_an_error(self):
        from mcp.client import Client
        import server

        async def run():
            async with Client(server.make_server(core.Docs(make_base()))) as c:
                tools = (await c.list_tools()).tools
                self.assertTrue(tools and all(t.annotations.read_only_hint for t in tools))
                ok = await c.call_tool("search_docs", {"query": "lift"})
                self.assertFalse(ok.is_error)
                coverage = await c.call_tool("get_part_model_coverage", {"query": "lift"})
                self.assertFalse(coverage.is_error)
                bad = await c.call_tool("get_page", {"ref": "../../etc/passwd"})
                self.assertTrue(bad.is_error)

        asyncio.run(run())


if __name__ == "__main__":
    unittest.main()
