import asyncio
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
PAGES = [
    {"url": "https://x.org/a/", "title": "Quick start", "description": "Install and drive the twin", "section": "Try", "status": "active",
     "tags": [], "source_file": "docs/a.md", "source_commit": COMMIT, "words": 9},
    {"url": "https://x.org/b/", "title": "Hardware", "description": "Parts and the lift", "section": "Build", "status": "", "tags": [],
     "source_file": "docs/b.md", "source_commit": COMMIT, "words": 9},
]
FULL = ("# Quick start\n\nURL: https://x.org/a/\nSource: docs/a.md (commit %s)\n\nRun the drive demonstration with scn01_drive.\n\n---\n\n"
        "# Hardware\n\nURL: https://x.org/b/\nSource: docs/b.md (commit %s)\n\nThe lift has three stops.\n") % (COMMIT[:12], COMMIT[:12])
CSV = "id,part,part_number,qty,subsystem,onboard,class,geometry_source,position_source,model_qty,model_component,mass_kg,mass_source,drawn,reason_not_drawn\nLFT-001,Lift column,PN,1,Lift,y,CAD,g,p,1,lift,3.2,m,y,\n"


def make_base():
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "docs-index.json").write_text(json.dumps({"schema_version": 1, "site_url": "https://x.org/", "built_from_commit": COMMIT, "facts": [{"id": "f", "value": "v", "source": "docs/a.md"}], "pages": PAGES}))
    (d / "llms-full.txt").write_text(FULL)
    (d / "assets/roadmap/model").mkdir(parents=True)
    (d / core.COVERAGE_FILE).write_text(CSV)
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

    def test_facts_carry_a_source(self):
        self.assertEqual(self.docs.release_facts()[0]["source"], "docs/a.md")

    def test_part_coverage_is_public_columns_only(self):
        rows = self.docs.part_model_coverage("lift")
        self.assertEqual(rows[0]["id"], "LFT-001")
        self.assertNotIn("part_number", rows[0])

    def test_base_must_be_a_directory_or_https(self):
        for bad in ("http://x.org/", "file:///etc/"):
            with self.assertRaises(ValueError):
                core.read_bytes(bad, "docs-index.json")

    def test_schema_version_is_checked(self):
        d = pathlib.Path(make_base())
        (d / "docs-index.json").write_text(json.dumps({"schema_version": 2}))
        with self.assertRaises(ValueError):
            core.Docs(str(d))


@unittest.skipUnless(importlib.util.find_spec("mcp"), "mcp package not installed")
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
                bad = await c.call_tool("get_page", {"ref": "../../etc/passwd"})
                self.assertTrue(bad.is_error)

        asyncio.run(run())


if __name__ == "__main__":
    unittest.main()
