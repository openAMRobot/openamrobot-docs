"""Tests of the page fixes of rev46_pages.py: a row replaces the original text, or the new text of an earlier issue ("was")."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "roadmap_model"))

import rev46_pages as P  # noqa: E402


class PageFixes(unittest.TestCase):
    def run_fixes(self, text, row):
        keep = P.FIXES
        P.FIXES = [dict(row, page="x.html")]
        try:
            return P.text_fixes(text, "x.html")
        finally:
            P.FIXES = keep

    ROW = {"old": "hardware of 8 Dec", "new": "hardware rev 4.6 issue 8", "was": ["hardware rev 4.6 issue 7"]}

    def test_original_text_is_replaced(self):
        self.assertEqual(self.run_fixes("<p>hardware of 8 Dec</p>", self.ROW), "<p>hardware rev 4.6 issue 8</p>")

    def test_text_of_an_earlier_issue_is_replaced(self):
        self.assertEqual(self.run_fixes("<p>hardware rev 4.6 issue 7</p>", self.ROW), "<p>hardware rev 4.6 issue 8</p>")

    def test_second_run_changes_nothing(self):
        once = self.run_fixes("<p>hardware rev 4.6 issue 7</p>", self.ROW)
        self.assertEqual(self.run_fixes(once, self.ROW), once)

    def test_a_changed_sentence_stops_the_run(self):
        with self.assertRaises(SystemExit):
            self.run_fixes("<p>somebody wrote another sentence</p>", self.ROW)


if __name__ == "__main__":
    unittest.main()
