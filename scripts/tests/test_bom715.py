# SPDX-License-Identifier: MIT
"""BOM import checks (bom715.py; review of #84, 9 Nov 2026).

A workbook cell must not end the inline PARTS script, prose in Qty must stop the import, IDs must be valid and unique, a
page record that left the workbook must be reported, and private notes (prices, sellers, first names, partner names) must
not reach the page. The committed page must hold numeric quantities only and no "</" inside its PARTS script.
"""
import json
import os
import re
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "roadmap_model"))
sys.path.insert(0, HERE)
import bom715 as B  # noqa: E402
from bom714 import obj_span  # noqa: E402
import sample_names  # noqa: E402

PAGE = os.path.abspath(os.path.join(HERE, "..", "..", "docs", "assets", "roadmap", "hardware.html"))
HEAD = ["ID"] + list(B.FIELDS)


def setUpModule():
    unittest.addModuleCleanup(sample_names.install())


def row(k, qty="1", text="M8 screw"):
    return row_(k, qty, text)


def row_(k, qty="1", text="M8 screw"):
    return [k, "Lift mechanics", "Part", "Maker", text, qty, "selected", ""]


class Rows(unittest.TestCase):
    def test_prose_in_qty_stops_the_import(self):
        with self.assertRaisesRegex(B.BomError, "LFT-099: Qty is not a number"):
            B.check_rows(HEAD, [row("LFT-099", qty="Upper deck: 4 x M8; confirm the interface")])

    def test_override_corrects_a_known_qty_defect(self):
        self.assertIn("MEC-019", B.check_rows(HEAD, [row("MEC-019", qty="Upper deck: legacy STEP 190 x 300 mm")]))

    def test_duplicate_and_invalid_ids_stop_the_import(self):
        with self.assertRaisesRegex(B.BomError, "duplicate ID"):
            B.check_rows(HEAD, [row("LFT-001"), row("LFT-001")])
        with self.assertRaisesRegex(B.BomError, "not a BOM ID"):
            B.check_rows(HEAD, [row("Note: see sheet 2")])

    def test_missing_header_stops_the_import(self):
        with self.assertRaisesRegex(B.BomError, "header lacks Qty"):
            B.check_rows([h for h in HEAD if h != "Qty"], [])

    def test_removed_and_stray_records_are_reported(self):
        parts = {"LFT-001": {"ID": "LFT-001"}, "LFT-002": {"ID": "LFT-002"}}
        with self.assertRaisesRegex(B.BomError, "LFT-002"):
            B.merge(parts, {}, {"LFT-001": dict(zip(HEAD, row("LFT-001")))})
        rep = B.merge({"LFT-001": {"ID": "LFT-001"}}, {"LFT-001": {}, "LFT-005": {}}, {"LFT-001": dict(zip(HEAD, row("LFT-001")))})
        self.assertEqual(rep["removed"], ["LFT-005"])


class Publication(unittest.TestCase):
    def test_script_terminator_and_private_note_stay_out(self):
        bom = {"LFT-099": dict(zip(HEAD, row("LFT-099", text="M8 </script><script>alert(1)</script>, about 27 " "EUR, ask %s, DigiKey RFQ" % sample_names.LEAD)))}
        parts = {}
        B.merge(parts, {}, bom)
        page = "<script>var PARTS=%s;</script>" % B.script_json(parts)
        self.assertEqual(page.count("</script>"), 1)
        a, b = obj_span(page, "var PARTS")
        text = json.loads(page[a:b])["LFT-099"]["Model / order code"]
        for bad in ("EUR", sample_names.LEAD, "DigiKey"):
            self.assertNotIn(bad, text)


class PublicStatus(unittest.TestCase):
    """Owner decision of 10 Nov 2026: dated stock and quote notes stay out of the public BOM extract."""

    def test_stock_and_quote_notes_are_removed(self):
        cases = {
            "STOCK RISK - manufacturer out of stock 27 Sep 2026": B.PENDING,
            "BENCH ONLY - stock check": "BENCH ONLY",
            "BENCH PROCUREMENT - verify exact kit / stock": "BENCH PROCUREMENT - verify exact kit",
            "Not purchased / receipt unverified. Manufacturer page out of stock, checked 27 Sep 2026.": "Not purchased / receipt unverified.",
            "blocked on quotes (BUY-32)": "procurement confirmation pending (BUY-32)",
            "HOLD - release checks first": "HOLD - release checks first",
            "HOLD - out of stock at the distributor, 27 Sep 2026": "HOLD",
            "CONDITIONAL - do not order; lead time 16 weeks.": "CONDITIONAL - do not order",
        }
        for t, want in cases.items():
            self.assertEqual(B.public_status(t), want, t)

    def test_merge_cleans_status_fields_of_unchanged_records(self):
        parts = {"CTL-014": {"ID": "CTL-014", "Release status": "STOCK RISK - manufacturer out of stock 27 Sep 2026"}}
        row = dict(zip(HEAD, row_("CTL-014")))
        rep = B.merge(parts, {"CTL-014": row}, {"CTL-014": row})
        self.assertEqual(parts["CTL-014"]["Release status"], B.PENDING)
        self.assertEqual(rep["status_cleaned"], ["CTL-014"])

    def test_procurement_section_drops_quote_counters(self):
        sec = ('<section class="card" id="procurement"><p class="small">ordered: <b class="num">0</b> · quote received: '
               '<b class="num">0</b> · quote requested: <b class="num">0</b> · blocked: <b class="num">1</b></p>'
               '<td class="small">BENCH ONLY - stock check</td></section>')
        out = B.public_procurement_section(sec)
        self.assertNotRegex(out, B.STOCK_RX)
        self.assertIn("procurement confirmation pending: <b", out)


class CommittedPage(unittest.TestCase):
    def test_parts_quantities_are_numbers_and_script_is_closed_once(self):
        s = open(PAGE, encoding="utf-8").read()
        a, b = obj_span(s, "var PARTS")
        self.assertNotIn("</", s[a:b])
        bad = {k: v["Qty"] for k, v in json.loads(s[a:b]).items() if v.get("Qty") and not re.fullmatch(r"\d+(?:\.\d+)?", v["Qty"])}
        self.assertEqual(bad, {})

    def test_public_status_fields_and_purchase_view_hold_no_stock_or_quote_notes(self):
        s = open(PAGE, encoding="utf-8").read()
        a, b = obj_span(s, "var PARTS")
        bad = {(k, f): v[f] for k, v in json.loads(s[a:b]).items() for f in B.STATUS_FIELDS if B.STOCK_RX.search(v.get(f, ""))}
        self.assertEqual(bad, {})
        for sid in ("blocks", "procurement"):   # block-detail tables and the purchase view (review of #86, 10 Nov)
            sec = s[s.index('<section class="card" id="%s">' % sid):]
            sec = sec[:sec.index("</section>")]
            sec = re.sub(r'<p class="src small mute">.*?</p>', "", sec, flags=re.S)  # the publication note names what is withheld
            text = re.sub(r"<[^>]+>", " ", sec).replace("in stock at two or more suppliers", "")
            self.assertNotRegex(text, B.STOCK_RX, sid)


    def test_mass_export_and_public_bom_revisions_are_stated(self):
        """The page names the BOM in force in its title. The mass export names the BOM issue it was generated from. Until
        9 Nov 2026 both had to be the same issue. Since the 7 Dec 2026 refresh the page is on BOM 7.17-F and the export is
        regenerated separately (mass_export.py), so when the export is of another issue the page must say so where it gives
        the mass ("... model (BOM <issue of the export>)"). Since 8 Dec 2026 the title names the procurement BOM of 7 Dec 2026
        first; BOM 7.17-F stays the issue of PARTS and is named in the title as the row record."""
        import bom717f
        page = Path(PAGE).read_text(encoding="utf-8")
        export = (Path(PAGE).parent / "model" / "mass_export.yaml").read_text(encoding="utf-8")
        m = re.search(r"\(BOM ((?:Issue )?[0-9.]+(?:-[A-Z])?) masses\)", export)
        self.assertIsNotNone(m, "mass_export.yaml does not name its BOM issue")
        # 8 Dec 2026: the title names the procurement BOM of 7 Dec 2026 first and BOM 7.17-F, the issue of PARTS, as the row record
        self.assertRegex(page, r"<h1>Hardware: [^<]*BOM " + re.escape(bom717f.ISSUE))
        if bom717f.ISSUE not in m.group(1):
            self.assertIn("model (BOM %s)" % m.group(1), page)


if __name__ == "__main__":
    unittest.main()


class PrivateTermTest(unittest.TestCase):
    """Names come from the list outside the repository; the tests use made-up ones."""

    def test_sentence_with_a_partner_name_is_removed(self):
        out = B.public("Lift column selected. Quote via %s team; M8 screws." % sample_names.PARTNER)
        self.assertNotIn(sample_names.PARTNER, out)
        self.assertIn("Lift column selected", out)

    def test_two_names_with_a_slash_both_become_roles(self):
        self.assertEqual(B.public("%s/%s to confirm" % (sample_names.MECHANICAL, sample_names.LEAD)),
                         "the mechanical owner/the project lead to confirm")

    def test_an_import_without_the_list_stops(self):
        with patch.dict(os.environ):
            del os.environ["OAMR_PRIVATE_STRINGS"]
            with self.assertRaisesRegex(SystemExit, "is not set"):
                B.public("M8 screws")

    def test_a_page_may_carry_a_handle_but_not_a_name(self):
        hits = B.private_names.hits
        self.assertEqual(hits("ask @%s, https://github.com/%s" % ((sample_names.LEAD,) * 2), "person", page=True), [])
        self.assertEqual(hits("ask %s." % sample_names.LEAD, "person", page=True), [1])
        self.assertEqual(hits("a/%s" % sample_names.PARTNER.upper(), "customer", page=True), [4])
