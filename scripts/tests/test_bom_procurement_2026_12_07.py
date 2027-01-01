# SPDX-License-Identifier: MIT
"""Procurement BOM import checks (bom_procurement_2026_12_07.py, update of 8 Dec 2026).

The import must stop on a header that is not exactly the expected one, on a bad, duplicate or non-consecutive index,
on an unknown importance, on an option flag of the other tab and on shared rows that are not on both tabs; it must
never read the commercial evidence column and must keep purchasing, stock, price, seller and first-name text out of
the page; and the committed page must keep the Option B only rows out of the Option A list.
"""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "roadmap_model"))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import bom_procurement_2026_12_07 as Q  # noqa: E402
import sample_names  # noqa: E402

PAGE = os.path.abspath(os.path.join(HERE, "..", "..", "docs", "assets", "roadmap", "hardware.html"))
HEAD = list(Q.HEAD)
EVIDENCE = "Shop X: 12 in stock at $9.99; quote AN123; ask " + sample_names.ELECTRICAL


def setUpModule():
    unittest.addModuleCleanup(sample_names.install())


def row(k, fn, option=Q.SHARED, spec="M8 screw", qty="1", importance="High"):
    return [k, importance, fn, option, spec, qty, EVIDENCE]


def tab_a(*extra):
    return [row("01", "Battery"), row("02", "Drive A", option="A only")] + list(extra)


def tab_b(*extra):
    return [row("01", "Battery"), row("02", "Drive B", option="B only")] + list(extra)


class Rows(unittest.TestCase):
    def test_header_must_be_exactly_the_expected_one(self):
        with self.assertRaisesRegex(Q.BomError, "missing: Qty per Robot"):
            Q.check_rows("A", [h for h in HEAD if h != "Qty per Robot"], [])
        with self.assertRaisesRegex(Q.BomError, "unexpected: Unit price"):
            Q.check_rows("A", HEAD + ["Unit price"], [])
        with self.assertRaisesRegex(Q.BomError, "header is not the expected one"):
            Q.check_rows("A", [HEAD[1], HEAD[0]] + HEAD[2:], [])
        self.assertEqual(Q.check_rows("A", HEAD + [None, ""], []), [])

    def test_index_must_be_two_digits_unique_and_consecutive(self):
        with self.assertRaisesRegex(Q.BomError, "not a two-digit index"):
            Q.check_rows("A", HEAD, [row("Note: see tab B", "Battery")])
        with self.assertRaisesRegex(Q.BomError, "index is not consecutive"):
            Q.check_rows("A", HEAD, [row("01", "Battery"), row("01", "Fuse")])
        with self.assertRaisesRegex(Q.BomError, "index is not consecutive"):
            Q.check_rows("A", HEAD, [row("01", "Battery"), row("03", "Fuse")])

    def test_importance_option_function_and_empty_cells(self):
        with self.assertRaisesRegex(Q.BomError, "unknown Importance"):
            Q.check_rows("A", HEAD, [row("01", "Battery", importance="Nice to have")])
        with self.assertRaisesRegex(Q.BomError, "is not Shared A/B or A only"):
            Q.check_rows("A", HEAD, [row("01", "Drive B", option="B only")])
        with self.assertRaisesRegex(Q.BomError, "is not Shared A/B or B only"):
            Q.check_rows("B", HEAD, [row("01", "Drive A", option="A only")])
        with self.assertRaisesRegex(Q.BomError, "duplicate function"):
            Q.check_rows("A", HEAD, [row("01", "Battery"), row("02", "Battery")])
        with self.assertRaisesRegex(Q.BomError, "Qty per Robot is empty"):
            Q.check_rows("A", HEAD, [row("01", "Battery", qty=None)])

    def test_blank_rows_are_skipped(self):
        rows = Q.check_rows("A", HEAD, [row("01", "Battery"), [None] * 7, row("02", "Fuse")])
        self.assertEqual([r["Component Index"] for r in rows], ["01", "02"])


class Publication(unittest.TestCase):
    def merged(self, a=None, b=None):
        return Q.merge(Q.check_rows("A", HEAD, a or tab_a()), Q.check_rows("B", HEAD, b or tab_b()))

    def test_commercial_evidence_is_never_imported(self):
        a, b, _rep = self.merged()
        self.assertEqual(sorted(a[0]), sorted(["No", "Importance", "Function", "Option", "Specification", "Qty", "Note"]))
        text = " ".join(v for r in a + b for v in r.values())
        for bad in ("stock", "$", "quote", sample_names.ELECTRICAL, "Shop X"):
            self.assertNotIn(bad, text, bad)

    def test_purchasing_and_allocation_clauses_are_dropped_from_the_specification(self):
        a, _b, _rep = self.merged(a=tab_a(row("03", "Contactor", option="A only", spec="SW80 contactor; 28 V coil; exact assembly required on purchase order"),
                                          row("04", "Tablet", option="A only", spec="ZX80 tablet; exact SKU matched to allocated unit")))
        self.assertEqual([r["Specification"] for r in a[2:]], ["SW80 contactor; 28 V coil", "ZX80 tablet"])

    def test_text_that_stays_unfit_after_cleaning_stops_the_import(self):
        with self.assertRaisesRegex(Q.BomError, "not fit for publication"):
            self.merged(a=tab_a(row("03", "Relay", option="A only", spec="write to someone@example.com")))
        with self.assertRaisesRegex(Q.BomError, "not fit for publication"):
            self.merged(a=tab_a(row("03", "Relay", option="A only", spec="RFQ required")))

    def test_shared_rows_must_be_on_both_tabs_and_differences_are_reported(self):
        with self.assertRaisesRegex(Q.BomError, "shared rows differ between the tabs: Fan"):
            self.merged(a=tab_a(row("03", "Fan")))
        _a, _b, rep = self.merged(a=tab_a(row("03", "CAN boards", qty="3")), b=tab_b(row("03", "CAN boards", qty="2")))
        self.assertEqual((rep["option_a"], rep["option_b"], rep["shared"], rep["a_only"], rep["b_only"], rep["differ"]), (3, 3, 2, 1, 1, ["CAN boards"]))

    def test_row_references_resolve_or_stop(self):
        a, b, _rep = self.merged()
        self.assertEqual(Q.row_refs("[A:Drive A] and [B:Drive B]", a, b), "Row 02 and Option B row 02")
        with self.assertRaisesRegex(Q.BomError, "CHANGES names a row that is not in the workbook"):
            Q.row_refs("[A:Drive B]", a, b)

    def test_page_note_for_a_missing_row_stops_the_import(self):
        old = dict(Q.PAGE_NOTE)
        try:
            Q.PAGE_NOTE.clear()
            Q.PAGE_NOTE["Lift stop-sensor set"] = "Not fitted."
            a, b, _rep = self.merged()
            with self.assertRaisesRegex(Q.BomError, "page note for a row that is not in the workbook: Lift stop-sensor set"):
                Q.check_notes(a, b)
            a, b, _rep = self.merged(a=tab_a(row("03", "Lift stop-sensor set")), b=tab_b(row("03", "Lift stop-sensor set")))
            Q.check_notes(a, b)
            self.assertEqual(a[2]["Note"], "Not fitted.")
        finally:
            Q.PAGE_NOTE.clear()
            Q.PAGE_NOTE.update(old)


class CommittedPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = open(PAGE, encoding="utf-8").read()

    def section(self, sid):
        a = self.s.index('<section class="card" id="%s">' % sid)
        return self.s[a:self.s.index("</section>", a)]

    def test_the_generated_part_is_fit_for_publication(self):
        import check_roadmap as C
        a, b = self.s.index("<!--PBOM:sections-->"), self.s.index("<!--/PBOM:sections-->")
        text = re.sub(r"<[^>]+>", " ", self.s[a:b])
        for name, rx in C.FORBIDDEN:
            self.assertNotRegex(text, rx, name)
        for bad in ("Commercial Evidence", "RFQ", "in stock", "quotation"):
            self.assertNotIn(bad, text, bad)

    def test_option_b_only_rows_stay_out_of_the_option_a_list(self):
        a, b = self.section("pbom-a"), self.section("pbom-b")
        self.assertIn(">A only<", a)
        self.assertNotIn(">B only<", a)
        self.assertIn(">B only<", b)
        self.assertNotIn(">A only<", b)
        for part in ("DDR-480B-24", "ZBLD", "AS5040", "PWR-CLMP1"):
            self.assertNotIn(part, a, part)
            self.assertIn(part, b, part)

    def test_counts_on_the_page_match_the_lists(self):
        m = re.search(r"<!--PBOM:counts-->The procurement BOM of 7 Dec 2026 has (\d+) rows for Option A \((\d+) shared with Option B, "
                      r"(\d+) Option A only\) and (\d+) rows for Option B \((\d+) shared, (\d+) Option B only\)", self.s)
        self.assertTrue(m)
        na, shared, a_only, nb, shared_b, b_only = map(int, m.groups())
        a, b = self.section("pbom-a"), self.section("pbom-b")
        self.assertEqual((a.count("<tr><td class=\"num\">"), a.count(">A only<")), (na, a_only))
        self.assertEqual((shared, na - a_only, nb - b_only), (shared_b, shared, shared))
        self.assertEqual(b.count(">B only<"), b_only)

    def test_rows_that_an_owner_decision_contradicts_carry_their_note(self):
        a = self.section("pbom-a")
        i = a.index("Lift stop-sensor set")
        # 8 Dec 2026: the owner decision of that day (no fixed lift stop points) is cited with those of 26 Nov and 7 Dec 2026
        self.assertIn("Not fitted. The row contradicts the owner decisions of 26 Nov, 7 Dec and 8 Dec 2026", a[i:a.index("</tr>", i)])
        self.assertIn("Still differs from the owner decision of 7 Dec 2026", self.section("pbom-changes"))

    def test_the_page_names_both_bom_documents_and_does_not_call_either_final(self):
        text = re.sub(r"<[^>]+>", " ", self.s)
        self.assertIn("<h1>Hardware: procurement BOM of %s" % Q.ISSUE_DATE, self.s)
        self.assertIn('under the title "%s"' % Q.TITLE, text)
        self.assertNotRegex(text, r"(?i)\bfinal BOM\b")
        self.assertNotRegex(text, r"(?i)\bBOM is final\b")


if __name__ == "__main__":
    unittest.main()
