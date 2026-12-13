"""Tests of hooks/docs_index.py (no MkDocs needed)."""
import hashlib
import importlib.util
import json
import pathlib
import tempfile
import unittest
from unittest.mock import patch

import yaml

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
        data = yaml.safe_load((HOOK.parents[1] / "data" / "docs_facts.yaml").read_text(encoding="utf-8"))
        ids = set()
        for f in data["facts"]:
            self.assertTrue(f["source"].startswith("docs/") and (HOOK.parents[1] / f["source"]).exists(), f["id"])
            self.assertTrue(f["value"] and f["text"] and f["verify_in"].startswith("https://"), f["id"])
            self.assertNotIn(f["id"], ids)
            ids.add(f["id"])

    def test_release_pins_link_to_the_tagged_manifest_file(self):
        data = yaml.safe_load((HOOK.parents[1] / "data" / "docs_facts.yaml").read_text(encoding="utf-8"))
        manifest = "https://github.com/openAMRobot/openamrobot-manifest/blob/v2.0.0-rc.1/releases/v2.0.0-rc.1-digital-twin.repos"
        links = [f["verify_in"] for f in data["facts"] if f["id"].startswith("release.rc1.pin.")]
        self.assertEqual(links, [manifest] * 3)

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

    def test_build_rejects_private_terms_in_all_output_sources(self):
        term = "synthetic-private-term"
        term_hash = hashlib.sha256(term.encode()).hexdigest()
        for field in ("fact", "metadata", "page body"):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                root = pathlib.Path(tmp)
                (root / "data").mkdir()
                (root / "site").mkdir()
                fact_value = f"Public prefix\n{term}" if field == "fact" else "public"
                facts = {"facts": [{"value": fact_value}]}
                (root / "data" / "docs_facts.yaml").write_text(yaml.safe_dump(facts), encoding="utf-8")
                page = {**rec(), "_text": term if field == "page body" else "Page content."}
                if field == "metadata":
                    page["tags"] = [term]
                config = {"config_file_path": root / "mkdocs.yml", "site_dir": root / "site", "site_url": "https://example.org/"}
                with patch.object(di, "_PAGES", [page]), patch.object(di, "_git", return_value=""), patch.object(di, "PRIVATE_TERM_HASHES", {term_hash}):
                    with self.assertRaisesRegex(ValueError, "contains a private term"):
                        di.on_post_build(config)
                self.assertEqual(list((root / "site").iterdir()), [])

    def test_build_records_only_verifiable_page_commits(self):
        head = "b" * 40
        for shallow, expected, header in (("true", None, "unknown"), ("false", COMMIT, COMMIT[:12])):
            with self.subTest(shallow=shallow), tempfile.TemporaryDirectory() as tmp:
                root = pathlib.Path(tmp)
                config = {"config_file_path": root / "mkdocs.yml", "site_dir": root, "site_url": "https://example.org/"}
                responses = {("rev-parse", "HEAD"): head, ("rev-parse", "--is-shallow-repository"): shallow,
                             ("log", "-1", "--format=%H", "--", "docs/reference/x.md"): COMMIT}
                page = {**rec(commit=None), "_text": "Page content."}
                with patch.object(di, "_PAGES", [page]), patch.object(di, "_git", side_effect=lambda _, *args: responses[args]):
                    di.on_post_build(config)
                index = json.loads((root / "docs-index.json").read_text(encoding="utf-8"))
                self.assertEqual(index["built_from_commit"], head)
                self.assertEqual(index["pages"][0]["source_commit"], expected)
                self.assertIn(f"(commit {header})", (root / "llms-full.txt").read_text(encoding="utf-8"))

    def test_build_records_published_coverage_digest_and_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = pathlib.Path(tmp)
            coverage_path = site / di.MODEL_COVERAGE_FILE
            coverage_path.parent.mkdir(parents=True)
            data = b"id,drawn\nP1,yes\n"
            coverage_path.write_bytes(data)
            source_file = "docs/" + di.MODEL_COVERAGE_FILE
            config = {"config_file_path": site / "mkdocs.yml", "site_dir": site, "site_url": "https://example.org/"}
            responses = {
                ("rev-parse", "HEAD"): "b" * 40,
                ("rev-parse", "--is-shallow-repository"): "false",
                ("log", "-1", "--format=%H", "--", source_file): COMMIT,
            }
            with patch.object(di, "_PAGES", []), patch.object(di, "_git", side_effect=lambda _, *args: responses[args]):
                di.on_post_build(config)
            index = json.loads((site / "docs-index.json").read_text(encoding="utf-8"))
            coverage = index["model_coverage"]
            self.assertEqual(coverage["url"], config["site_url"] + di.MODEL_COVERAGE_FILE)
            self.assertEqual(coverage["source_file"], source_file)
            self.assertEqual(coverage["source_commit"], COMMIT)
            self.assertEqual(coverage["sha256"], hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    unittest.main()
