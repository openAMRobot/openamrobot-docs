# SPDX-License-Identifier: MIT
"""BOM 7.17-F import checks (bom717f.py, refresh of 7 Dec 2026).

The import must stop on a bad header, an invalid or duplicate ID, an unknown Variant and prose in a quantity cell; it
must keep purchasing, stock, price, seller and first-name text out of the page; it must report added, changed and
removed records; and the committed page must keep Option B rows out of every Option A list and diagram.
"""
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "roadmap_model"))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import bom717f as B  # noqa: E402
from bom714 import obj_span  # noqa: E402
import sample_names  # noqa: E402

PAGE = os.path.abspath(os.path.join(HERE, "..", "..", "docs", "assets", "roadmap", "hardware.html"))
HEAD = ["BOM ID", "Variant", "Group", "Component / allocation", "Part number / functional configuration", "Qty A¹", "Qty B¹", "Unit",
        "Use / installation scope", "Engineering disposition", "Owner", "Connection / release boundary", "Trace / source record",
        "Product / evidence"]


def setUpModule():
    unittest.addModuleCleanup(sample_names.install())


def row(k, variant="Shared", qa="1", qb="1", scope="Onboard", disp="Review baseline", part="M8 screw", boundary="Check the fit."):
    return [k, variant, "Lift mechanics", "Part", part, qa, qb, "ea", scope, disp, "%s / %s" % (sample_names.LEAD, sample_names.MECHANICAL), boundary, "Hardware BOM r6",
            "https://example.com/product"]


class Rows(unittest.TestCase):
    def test_missing_header_stops_the_import(self):
        with self.assertRaisesRegex(B.BomError, "header lacks Qty A"):
            B.check_rows([h for h in HEAD if h != "Qty A¹"], [])

    def test_duplicate_and_invalid_ids_stop_the_import(self):
        with self.assertRaisesRegex(B.BomError, "duplicate ID"):
            B.check_rows(HEAD, [row("LFT-008"), row("LFT-008")])
        with self.assertRaisesRegex(B.BomError, "not a BOM ID"):
            B.check_rows(HEAD, [row("Note: see sheet 2")])

    def test_the_id_forms_of_7_17_f_are_accepted(self):
        ids = ["DRV-001", "F-ARM-L", "CTL-017-BRIDGE", "PWR-015A", "F0-SPARE", "C1-FB", "SB50-MATE", "E-FUSEH-A/B", "B-DRV"]
        self.assertEqual(sorted(B.check_rows(HEAD, [row(k) for k in ids])), sorted(ids))

    def test_unknown_variant_stops_the_import(self):
        with self.assertRaisesRegex(B.BomError, "unknown Variant"):
            B.check_rows(HEAD, [row("LFT-008", variant="C only")])

    def test_prose_in_a_quantity_stops_the_import_and_tbd_is_accepted(self):
        with self.assertRaisesRegex(B.BomError, "LFT-099: Qty A is not a number or TBD"):
            B.check_rows(HEAD, [row("LFT-099", qa="Upper deck: 4 x M8; confirm the interface")])
        rec = B.record("MEC-019", B.check_rows(HEAD, [row("MEC-019", qa="TBD", qb="TBD")])["MEC-019"])
        self.assertEqual((rec["Qty"], rec["Qty A"], rec["Qty B"]), ("", "TBD", "TBD"))


class Publication(unittest.TestCase):
    def test_purchasing_stock_price_seller_and_names_stay_out(self):
        bom = B.check_rows(HEAD, [row("LFT-099", part="M8 screw, out of stock (RS 123-0407, about 27 " "EUR); price on request",
                                      boundary="Project order of eight; no repeat PO. Confirm exact SKU before order. %s to measure. "
                                               "RFQ needs a quote. Ask %s — then DigiKey."
                                               % (sample_names.MECHANICAL, sample_names.ELECTRICAL))])
        parts, _rep = B.merge({}, bom)
        text = " ".join(parts["LFT-099"].values())
        for bad in ("EUR", "stock", "PO", "RFQ", "quote", *(r[4] for r in sample_names.ROWS), "DigiKey", "—", "example.com", "Hardware BOM r6", "price"):
            self.assertNotIn(bad, text, bad)
        self.assertIn("Confirm exact SKU.", text)
        self.assertIn("The mechanical owner to measure.", text)

    def test_owner_source_record_and_supplier_link_columns_are_not_imported(self):
        parts, _rep = B.merge({}, B.check_rows(HEAD, [row("LFT-008")]))
        self.assertEqual(sorted(parts["LFT-008"]), sorted(["ID", "Subsystem", "Component / assembly", "Model / order code", "Variant", "Qty",
                                                          "Qty A", "Qty B", "Unit", "Scope", "Selection status", "Release boundary"]))

    def test_text_that_stays_unfit_after_cleaning_stops_the_import(self):
        with self.assertRaisesRegex(B.BomError, "not fit for publication"):
            B.merge({}, B.check_rows(HEAD, [row("LFT-099", part="write to someone@example.com")]))

    def test_script_terminator_is_escaped(self):
        parts, _rep = B.merge({}, B.check_rows(HEAD, [row("LFT-099", part="M8 </script><script>alert(1)</script>")]))
        page = "<script>var PARTS=%s;</script>" % B.script_json(parts)
        self.assertEqual(page.count("</script>"), 1)

    def test_purchasing_dispositions_are_reworded(self):
        parts, _rep = B.merge({}, B.check_rows(HEAD, [row("SNS-002", disp="Selected for procurement"), row("SAF-001", disp="Wait for order code"),
                                                     row("SAF-003", disp="Candidate / hold")]))
        self.assertEqual([parts[k]["Selection status"] for k in ("SNS-002", "SAF-001", "SAF-003")], ["Selected", "Order code open", "Candidate / hold"])

    def test_report_lists_added_changed_and_removed(self):
        old = {"LFT-001": {"ID": "LFT-001"}, "LFT-008": {"ID": "LFT-008"}}
        _parts, rep = B.merge(old, B.check_rows(HEAD, [row("LFT-008"), row("B-DRV", variant="B only", qa="0", qb="2")]))
        self.assertEqual((rep["added"], rep["changed"], rep["removed"]), (["B-DRV"], ["LFT-008"], ["LFT-001"]))


class Options(unittest.TestCase):
    def test_option_a_rule(self):
        bom = B.check_rows(HEAD, [row("DRV-001", variant="A only", qb="0"), row("B-DRV", variant="B only", qa="0", qb="2"),
                                  row("PWR-010", qa="0", qb="0"), row("CAP-001", scope="Capture station"), row("SAF-003", variant="Recheck on B")])
        parts, _rep = B.merge({}, bom)
        self.assertEqual([k for k, p in parts.items() if B.on_robot_a(p)], ["DRV-001", "SAF-003"])

    def test_every_edge_end_is_a_block_row_and_no_block_row_is_option_b(self):
        rows = {k for r in B.BLOCK_ROWS.values() for k in r}
        for a, b, layer, _label in B.EDGES:
            self.assertIn(a, rows)
            self.assertIn(b, rows)
            self.assertIn(layer, B.EDGE_COLOUR)
        self.assertFalse([k for k in rows if k.startswith("B-")])


class CommittedPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = open(PAGE, encoding="utf-8").read()
        a, b = obj_span(cls.s, "var PARTS")
        cls.parts = json.loads(cls.s[a:b])

    def section(self, sid):
        a = self.s.index('<section class="card" id="%s">' % sid)
        return self.s[a:self.s.index("</section>", a)]

    def test_parts_are_bom_7_17_f_records_fit_for_publication(self):
        import check_roadmap as C
        # 8 Dec 2026: the newest BOM document is the procurement BOM of 7 Dec 2026; the h1 names it first and BOM 7.17-F as the row record
        self.assertRegex(self.s, r"<h1>Hardware: [^<]*BOM %s and its drawings[^<]*row and drawing record</h1>" % re.escape(B.ISSUE))
        for k, p in self.parts.items():
            self.assertIn(p["Variant"], B.VARIANTS, k)
            for f, v in p.items():
                for name, rx in C.FORBIDDEN:
                    self.assertNotRegex(v, rx, "%s %s: %s" % (k, f, name))
            for f in ("Procurement status", "Purchase package", "Release status", "Procurement state", "Manufacturer"):
                self.assertNotIn(f, p, k)

    def test_option_b_rows_stay_out_of_the_option_a_lists_and_the_diagram(self):
        b_only = [k for k, p in self.parts.items() if p["Variant"] == "B only"]
        self.assertTrue(b_only)
        a, b = obj_span(self.s, "BLOCK")
        blk = json.loads(self.s[a:b])
        nodes = set(re.findall(r'id="n-([^"]+)"', self.s))
        for k in b_only:
            self.assertNotIn(k, blk)
            self.assertNotIn(k, nodes)
            for sid in ("blocks", "parts-a", "parts-off", "diagram", "power-now", "stop-now"):
                self.assertNotIn("<code>%s</code>" % k, self.section(sid), "%s in %s" % (k, sid))
            self.assertIn("<code>%s</code>" % k, self.section("option-b"))
        self.assertEqual(nodes, set(blk))
        a, b = obj_span(self.s, "EDGES")
        for e in json.loads(self.s[a:b]):
            self.assertIn(e["a"], nodes)
            self.assertIn(e["b"], nodes)

    def test_removed_parts_are_named_only_in_history_and_change_sections(self):
        current = "".join(self.section(sid) for sid in ("config", "power-now", "stop-now", "diagram", "blocks", "parts-a", "parts-off",
                                                        "option-b", "procurement", "tbd"))
        current += self.s[self.s.index('<header class="intro">'):self.s.index("</header>")]
        for gone in ("PNOZ", "GX11CAC", "DDR-240B", "RSD-100B", "IME12-04", "TPL7407", "ISO1212", "MIKROE-5785", "WCM-500", "KCHG"):   # superseded parts
            self.assertNotIn(gone, current, gone)

    def test_the_page_holds_every_override(self):
        self.assertEqual(B.override_texts(self.s), self.s)

    def test_an_override_without_its_row_stops(self):
        for k in ("PWR-005", "B-PWR"):   # a shared row, and a row of Option B only (quantity of Option B in its table)
            with self.assertRaisesRegex(B.BomError, k):
                B.override_texts(self.s.replace("<code>%s</code>" % k, "<code>X</code>"))

    def test_the_page_says_the_bom_is_not_final(self):
        text = re.sub(r"<[^>]+>", " ", self.s)
        self.assertNotRegex(text, r"(?i)\bfinal BOM\b")
        self.assertIn("It is a design issue and it is not final", text)


if __name__ == "__main__":
    unittest.main()
