"""Tests of hooks/docs_index.py (no MkDocs needed)."""
import importlib.util
import json
import pathlib
import unittest

HOOK = pathlib.Path(__file__).resolve().parents[2] / "hooks" / "docs_index.py"
spec = importlib.util.spec_from_file_location("docs_index", HOOK)
di = importlib.util.module_from_spec(spec)
spec.loader.exec_module(di)

COMMIT = "a" * 40


def rec(**kw):
    base = dict(src_uri="reference/x.md", url="https://example.org/reference/x/", title="X", markdown="one two three",
                meta={"description": "About X", "status": "active", "tags": ["developer"]}, section="Reference", commit=COMMIT)
    base.update(kw)
    return di.page_record(base["src_uri"], base["url"], base["title"], base["markdown"], base["meta"], base["section"], base["commit"])


class IndexTests(unittest.TestCase):
    def test_stub_flag(self):
        self.assertTrue(di.is_stub({"search": {"exclude": True}}))
        self.assertFalse(di.is_stub({"search": {"exclude": False}}))
        self.assertFalse(di.is_stub({}))

    def test_skipped_files(self):
        self.assertTrue(di.skipped("404.md"))
        self.assertTrue(di.skipped("assets/digital-twin/mujoco/NOTES.md"))
        self.assertFalse(di.skipped("reference/x.md"))

    def test_page_record_carries_source_and_commit(self):
        r = rec()
        self.assertEqual(r["source_file"], "docs/reference/x.md")
        self.assertEqual(r["source_commit"], COMMIT)
        self.assertEqual(r["words"], 3)

    def test_every_fact_names_a_source_and_the_build_commit(self):
        facts = {"facts": [{"id": "f", "value": "v", "source": "docs/a.md"}]}
        idx = di.build_index([rec()], facts, "https://example.org/", "b" * 40)
        self.assertEqual(idx["facts"][0]["built_from_commit"], "b" * 40)
        self.assertEqual(idx["facts"][0]["source"], "docs/a.md")

    def test_committed_facts_file_is_complete(self):
        import yaml
        data = yaml.safe_load((HOOK.parents[1] / "data" / "docs_facts.yaml").read_text(encoding="utf-8"))
        ids = set()
        for f in data["facts"]:
            self.assertTrue(f["source"].startswith("docs/") and (HOOK.parents[1] / f["source"]).exists(), f["id"])
            self.assertTrue(f["value"] and f["text"] and f["verify_in"].startswith("https://"), f["id"])
            self.assertNotIn(f["id"], ids)
            ids.add(f["id"])

    def test_llms_txt_lists_pages_by_section_and_points_to_the_index(self):
        idx = di.build_index([rec(), rec(title="Y", url="https://example.org/learn/y/", section="Learn", meta={})], {}, "https://example.org/", COMMIT)
        text = di.render_llms(idx)
        self.assertTrue(text.startswith("# OpenAMRobot documentation"))
        self.assertIn("## Reference", text)
        self.assertIn("- [X](https://example.org/reference/x/): About X", text)
        self.assertIn("- [Y](https://example.org/learn/y/)\n", text)
        self.assertIn("docs-index.json", text)

    def test_full_text_has_header_with_source_and_commit(self):
        idx = di.build_index([rec()], {}, "https://example.org/", COMMIT)
        text = di.render_full(idx, {"https://example.org/reference/x/": "Body text."})
        self.assertIn("Source: docs/reference/x.md (commit %s)" % COMMIT[:12], text)
        self.assertIn("Body text.", text)

    def test_front_matter_is_removed(self):
        self.assertEqual(di.strip_front_matter("---\ntitle: A\n---\n\nHello"), "Hello")
        self.assertEqual(di.strip_front_matter("Hello"), "Hello")

    def test_index_is_json_serialisable(self):
        json.dumps(di.build_index([rec()], {}, "https://example.org/", COMMIT))

    def test_private_word_is_found_by_hash_only(self):
        self.assertIsNone(di.private_word("Plain text about a robot."))


if __name__ == "__main__":
    unittest.main()
