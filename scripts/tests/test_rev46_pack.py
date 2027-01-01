# SPDX-License-Identifier: MIT
"""Body manifest checks of the hardware data pack (rev46_pack.py).

An entry of the body manifest without a solid has no box. It must be left out, not drawn at the origin and not counted
as a body. A box with only some of its values is a damaged row and must stop the script. A kit whose bodies rev46.py would
not draw must stop it too. The README of the pack carries a note while a body name still asks to drill the carrier CBC-01.
SOURCE.txt names the commit that holds the package files, so only a full commit ID is accepted.

The BOM tables of the package end with totals and remarks: they are no parts. The state of a part comes from the revision
table; two states of one part, or a row of that table without its part, must stop the script.

The body manifest names some made parts in other words than the STEP lists. Each made part must have its bodies, with its
class and its CAD colour; a made part without a body, or a body of a made class without a part, must stop the script.

The cable route list gives route lengths, not cut lengths. A column named after a cut length, filled from that list, must fail:
a reader would cut the cables too short.
"""
import argparse
import collections
import csv
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "roadmap_model"))
import rev46_pack as P  # noqa: E402

BOX = {"xmin": "-10.0", "ymin": "0", "zmin": "-20.0", "xmax": "10.0", "ymax": "30.0", "zmax": "40.0"}


class ManifestRows(unittest.TestCase):
    def test_row_with_a_box_is_a_body(self):
        r = dict(BOX, body="Plate:1")
        self.assertTrue(P.has_solid(r))
        self.assertEqual(P.ros_box(r), [-0.01, -0.04, 0.0, 0.01, 0.02, 0.03])

    def test_row_without_a_box_is_no_body(self):
        self.assertFalse(P.has_solid(dict.fromkeys(BOX, "") | {"body": "Solder joint:1"}))
        self.assertFalse(P.has_solid(dict.fromkeys(BOX, " ") | {"body": "Solder joint:1"}))
        self.assertFalse(P.has_solid({"body": "Solder joint:1", **dict.fromkeys(BOX)}))

    def test_box_with_a_missing_value_stops_the_script(self):
        with self.assertRaises(SystemExit) as stop:
            P.has_solid(dict(BOX, body="Plate:1", zmax=""))
        self.assertIn("Plate:1", str(stop.exception))
        self.assertIn("zmax", str(stop.exception))


class KitRows(unittest.TestCase):
    def test_kit_with_the_expected_names_passes(self):
        P.check_kit([[90000, "option_kit", "Thor option kit: RIO-01 rev A rear I/O panel"], [90001, "fastener", "Thor option kit: Screw M3 x 6"]])
        P.check_kit([])   # an issue without the kit

    def test_kit_that_would_not_be_drawn_stops_the_script(self):
        with self.assertRaises(SystemExit) as stop:
            P.check_kit([[90000, "option_kit", "RIO-01 rev A rear I/O panel"], [90001, "fastener", "Thor option kit: Screw M3 x 6"]])
        self.assertIn("Thor option kit:", str(stop.exception))


class CarrierNote(unittest.TestCase):
    def test_note_while_a_body_name_asks_to_drill_the_carrier(self):
        note = P.carrier_note(["Plate:1", "CBC-01 rev A CAN board carrier (two NOMINAL board holes dia 2.6, drill at the positions measured on the delivered unit):1"])
        self.assertIn("CBC-01 is not printed before the delivered board is measured", " ".join(note.split()))
        self.assertIn(note, P.README.format(title="x", note=note))

    def test_no_note_when_no_name_does(self):
        self.assertEqual(P.carrier_note(["CBC-01 rev A CAN board carrier:1", "Bracket, holes drilled:1"]), "")


class BomRows(unittest.TestCase):
    """The BOM tables of the package end with totals and remarks. Read as parts they stood on the page as released parts."""
    PART = {"Part": "BT-L", "Rev": "C", "Qty": "1", "Files": "BT-L_rev_C_left .stl .3mf", "State (HOLD or PRELIMINARY)": "-"}

    def test_part_line(self):
        self.assertTrue(P.is_part_row(self.PART, "Part"))
        for pn in ("OAMR2-COV-01", "MMP.01.00.00.002", "MMP-FRONT-PANEL", "ELP-R", "PT-01 rev E insulating plate"):
            self.assertTrue(P.is_part_row(dict(self.PART, Part=pn), "Part"), pn)

    def test_totals_and_remarks_are_no_parts(self):
        rest = dict.fromkeys(("Rev", "Qty", "Files", "State (HOLD or PRELIMINARY)"), "")
        for text in ("Mass, kg (solid volume x 1.27 g/cm3), both configurations together", "Rivet nuts: M4 GESIPA 1433711", "Total of the sheet parts, kg",
                     "HSP-01 rev B (hub plate): HOLD: do not make this part before the written release", ""):
            self.assertFalse(P.is_part_row(dict(rest, Part=text), "Part"), text)
        self.assertFalse(P.is_part_row({"Part": "A1 (standard)", "Rev": "4.9", "Qty": "1.3"}, "Part"))
        self.assertFalse(P.is_part_row({"Part": "Configuration", "Rev": "PETG black matt", "Qty": "PETG orange"}, "Part"))

    def test_part_line_without_a_number_of_pieces_stops_the_script(self):
        for qty in ("", "0", "1.5", "two"):
            with self.assertRaises(SystemExit) as stop:
                P.is_part_row(dict(self.PART, Qty=qty), "Part")
            self.assertIn("BT-L", str(stop.exception))

    def test_name_of_a_printed_part(self):
        steps = ["BT-L rev C Battery tray left (pockets for the rivet nuts)", "LS-01 lane yoke x-120 rev D (bosses)", "LS-01 lane yoke x-5 rev D (bosses)",
                 "MEC-024-A lift box body rev T (cable channel)", "MEC-024-A lift box lid rev L (4 countersinks)", "SNS-F01-A front panel insert, left part rev K",
                 "CBC-01 rev A CAN board carrier [PRELIMINARY: deck 50 x 19 x 3]"]
        for pn, rev, name in (("BT-L", "C", "Battery tray left"), ("LS-01", "D", "lane yoke"), ("MEC-024-A", "L", "lift box lid"), ("SNS-F01-A", "K", "front panel insert, left part"),
                              ("CBC-01", "A", "CAN board carrier")):
            self.assertEqual(P.part_name(pn, rev, steps, "x"), name)
        self.assertEqual(P.part_name("CS-01", "C", steps, "CS-01_rev_C_cable_saddle .stl .3mf"), "cable saddle")


class PartStates(unittest.TestCase):
    TABLE = [{"part": "PT-01 Insulating plate (other made part)", "revision": "E", "state": "hold"}]

    def own(self, state):
        return {"plate_or_profile": [{"pn": "PT-01", "rev": "E", "state": state}, {"pn": "MEC-022", "rev": "E", "state": None}]}

    def test_state_comes_from_the_revision_table(self):
        own = self.own(None)   # the table of the plates has no state column
        P.join_states(own, self.TABLE)
        self.assertEqual([p["state"] for p in own["plate_or_profile"]], ["hold", "released"])

    def test_two_states_of_one_part_stop_the_script(self):
        with self.assertRaises(SystemExit) as stop:
            P.join_states(self.own("released"), self.TABLE)
        self.assertIn("PT-01 rev E is released in the BOM and hold in the revision table", str(stop.exception))

    def test_row_of_the_table_without_its_part_stops_the_script(self):
        with self.assertRaises(SystemExit) as stop:
            P.join_states(self.own(None), self.TABLE + [{"part": "CBC-01 carrier", "revision": "A", "state": "preliminary"}])
        self.assertIn("CBC-01 rev A", str(stop.exception))

    def test_removed_part_needs_no_bom_line(self):
        # issue 8: HSP-01 left the model; its row of the revision table reads "removed" and has no BOM line
        own = self.own(None)
        P.join_states(own, self.TABLE + [{"part": "HSP-01 hub plate (sheet metal)", "revision": "removed", "state": "removed"}])
        self.assertEqual([p["state"] for p in own["plate_or_profile"]], ["hold", "released"])

    def test_revision_table_reads_removed_rows(self):
        import tempfile
        text = ("## Sheet metal\n\n| Part | Rev 4.5 | Rev 4.6 | Kind of change | Change (one line) | Item of the fabricator | State |\n"
                "|---|---|---|---|---|---|---|\n"
                "| HSP-01 hub plate (sheet metal) | B | removed | removed | Removed from the model. | - | removed |\n"
                "| QB-01 breaker rail bracket (sheet metal) | A | C | flat pattern changed | new rail | - | PRELIMINARY |\n")
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
            f.write(text)
        rows = P.revision_table(f.name)
        os.unlink(f.name)
        self.assertEqual([(r["part"].split()[0], r["revision"], r["state"]) for r in rows],
                         [("HSP-01", "removed", "removed"), ("QB-01", "C", "preliminary")])


class MadeParts(unittest.TestCase):
    """The body manifest names some made parts in other words than the STEP lists. They were counted and coloured as purchased parts."""
    PARTS = [dict(pn=pn, rev=rev, title=title, qty=qty, configuration=conf, kind=kind) for pn, rev, title, qty, conf, kind in (
        ("CAR-01", "D", "Carrier, compute", "1", "all", "printed"), ("BT-L", "C", "Battery tray left", "1", "all", "printed"),
        ("STR-02", "C", "Thor clamp bar", "2", "B1", "printed"), ("OAMR2-COV-01", "R9", "Cover", "1", "all", "sheet"),
        ("MEC-024-A", "T", "Lift box body", "1", "all", "printed"), ("MEC-024-A", "L", "Lift box lid", "1", "all", "printed"))]
    TRAY = PARTS[1]

    def test_part_number_in_front_inside_or_missing(self):
        for name, want in (("OAMR2-COV-01 R9 cover (steel 1.0)", ("OAMR2-COV-01", "R9")), ("Carrier CAR-01 rev D, compute (printed PETG orange)", ("CAR-01", "D")),
                           ("Battery tray left rev C (pockets for the rivet nuts)", ("BT-L", "C")), ("Thor clamp bar STR-02 rev C (printed)", ("STR-02", "C")),
                           ("MEC-024-A lift box lid rev L (4 countersinks)", ("MEC-024-A", "L"))):
            p = P.made_part(name, self.PARTS)
            self.assertEqual(p and (p["pn"], p["rev"]), want, name)

    def test_other_bodies_are_no_made_parts(self):
        for name in ("Screw ISO 7380-1 M4 x 10 (carrier CAR-01 to BASE-01, from below)", "Battery tray left rev B", "Battery tray 4S LiFePO4 12.8 V",
                     "Carrier CAR-012 rev D, compute", "B1 package, round feature", "Holder of the carrier CAR-01 rev D"):
            self.assertIsNone(P.made_part(name, self.PARTS), name)

    def test_class(self):
        self.assertEqual(P.body_class("Battery tray left rev C", "", {}, self.TRAY), "printed")
        self.assertEqual(P.body_class("Screw ISO 7380-1 M4 x 10", "", {}, None), "fastener")
        self.assertEqual(P.body_class("cell1", "", {}, None), "purchased")

    def test_two_classes_or_a_made_part_without_bom_line_stop_the_script(self):
        for name, cls, part in (("Battery tray left rev C", "inside sheet metal", self.TRAY), ("New cap rev A", "printed part inside", None)):
            with self.assertRaises(SystemExit) as stop:
                P.body_class(name, "", {name: cls}, part)
            self.assertIn(name, str(stop.exception))

    def test_colour_stands_under_the_name_of_the_step_list(self):
        colours = {"BT-L rev B Battery tray left": "#000000", "BT-L rev C Battery tray left": "#f54512"}
        self.assertEqual(P.body_colour("Battery tray left rev C", self.TRAY, colours), "#f54512")
        self.assertEqual(P.body_colour("cell1", None, colours), "")

    def test_bodies_against_pieces(self):
        found = {(p["pn"], p["rev"]): 1 for p in self.PARTS}
        self.assertEqual(P.check_made("B1", self.PARTS, found), ["STR-02 rev C (2 pieces, 1 body(ies))"])
        with self.assertRaises(SystemExit) as stop:   # the clamp bar is a part of B1 only
            P.check_made("A1", self.PARTS, found)
        self.assertIn("STR-02", str(stop.exception))
        with self.assertRaises(SystemExit) as stop:
            P.check_made("B1", self.PARTS, {k: n for k, n in found.items() if k[0] != "BT-L"})
        self.assertIn("BT-L rev C has 1 piece(s) in the BOM of B1 and 0 body(ies)", str(stop.exception))


class FastenerSheet(unittest.TestCase):
    """The fastener sheet of the BOM: types, then totals, remarks and a second table with a head of its own."""
    HEAD = ("Fastener (standard, size)", "Qty A1", "Qty B1")
    TYPES = [("Screw ISO 7380-1 M4 x 10", "6", "6"), ("Washer ISO 7089 - 4", "17", "21")]
    TOTALS = [("Types in the model", "2", ""), ("Pieces per configuration (sum of the rows)", "23", "27"), ("Difference, must be 0", "0", "0")]
    REST = [("Not counted: bodies inside purchased assemblies", "", ""), ("Fastener", "Count of the design note (reference)", "In the model A1"),
            ("Screw ISO 7380-1 M4 x 10", "4", "6")]

    def read(self, rows):
        return P.fastener_types([dict(zip(self.HEAD, r)) for r in rows])

    def test_totals_remarks_and_the_second_table_are_no_types(self):
        self.assertEqual(self.read(self.TYPES + self.TOTALS + self.REST), [["Screw ISO 7380-1 M4 x 10", 6, 6], ["Washer ISO 7089 - 4", 17, 21]])

    def test_other_totals_than_the_rows_give_stop_the_script(self):
        for rows in (self.TYPES[:1] + self.TOTALS, self.TYPES + self.TOTALS[:1], self.TYPES,
                     self.TYPES + [("Types in the model", "2", ""), ("Pieces per configuration (sum of the rows)", "23", "26")]):
            with self.assertRaises(SystemExit):
                self.read(rows)

    def test_a_type_without_a_number_of_pieces_stops_the_script(self):
        with self.assertRaises(SystemExit) as stop:
            self.read([("Star knob M5 x 20", "", "1")] + self.TOTALS)
        self.assertIn("Star knob", str(stop.exception))


class CableRoutes(unittest.TestCase):
    """The route list holds the route with its service loops, without the end allowances for stripping and terminals. The columns
    said cut_mm, although no value was a cut length."""
    LIST = ["head: \"OpenAMRobot 2.0, cable route list\"", "",
            "Cable;Name (function);Class;Conductor size;Configuration;From: device;To: device;Length in the model, A1 (mm);Total length, A1 (mm);Length in the model, B1 (mm);Total length, B1 (mm)",
            "C00;Series link;Power;25 mm2;both;BT-L;BT-R;355.1;355.1;355.1;355.1",
            "C04b;Main path;Power;25 mm2;both;U29;K1;349.1;449.1;349.1;449.1",
            "C90;Compute supply;Power;2.5 mm2;B1;U1;U2;;;500;600",
            "Sum;;;;;;;;;;", ""]
    MODEL = os.path.join(os.path.dirname(os.path.dirname(HERE)), "docs", "assets", "roadmap", "model")
    PACK = os.path.join(os.path.dirname(HERE), "roadmap_model", "rev46")

    def test_rows_of_both_configurations(self):
        rows = P.cable_rows(self.LIST)
        self.assertEqual([r[0] for r in rows["A1"]], ["C00", "C04b"])
        self.assertEqual([r[0] for r in rows["B1"]], ["C00", "C04b", "C90"])
        r = dict(zip(P.CABLE_HEAD, rows["A1"][1]))
        self.assertEqual((r["route_mm"], r["route_and_loops_mm_without_end_allowance"]), ("349.1", "449.1"))

    def test_no_column_of_the_route_list_is_named_as_a_cut_length(self):
        self.assertEqual([c for c in P.CABLE_HEAD if "cut" in c.lower()], [])
        for path in (os.path.join(self.PACK, "harness", "cable_list_PRELIMINARY_A1.csv"), os.path.join(self.PACK, "harness", "cable_list_PRELIMINARY_B1.csv"),
                     os.path.join(self.MODEL, "cable_list_rev46.csv")):
            with open(path, encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual([c for c in rows[0] if "cut" in c.lower()], [], path)
            self.assertIn(P.ROUTE_COLUMN, rows[0], path)
            self.assertTrue(any(r[P.ROUTE_COLUMN] for r in rows), path)

    def test_the_readme_says_that_it_is_no_cut_length(self):
        with open(os.path.join(self.PACK, "README.md"), encoding="utf-8") as f:
            text = " ".join(f.read().split())
        self.assertIn(P.ROUTE_COLUMN, text)
        self.assertIn("It is not a cut length.", text)


class PackOnDisk(unittest.TestCase):
    """The pack in the repository, from which the pages and the 3D model are made."""
    PACK = os.path.join(os.path.dirname(HERE), "roadmap_model", "rev46")
    KIND = {"sheet_parts": "sheet", "printed_parts": "printed", "plates": "plate_or_profile"}

    def setUp(self):
        self.own = {}
        for n in self.KIND:
            with open(os.path.join(self.PACK, "bom", n + ".json"), encoding="utf-8") as f:
                self.own[n] = json.load(f)

    def test_each_part_has_a_name_and_the_state_of_the_revision_table(self):
        with open(os.path.join(self.PACK, "release", "revision_table.csv"), encoding="utf-8", newline="") as f:
            table = list(csv.DictReader(f))
        P.join_states(self.own, table)   # stops on a contradiction
        parts = [p for x in self.own.values() for p in x]
        self.assertEqual([p["pn"] for p in parts if not p["title"] or not p["rev"] or not p["qty"].isdigit()], [])
        self.assertEqual(len({(p["pn"], p["rev"]) for p in parts}), len(parts), "a part stands twice in the lists")

    def test_bodies_of_the_made_parts(self):
        parts, known = [dict(p, kind=self.KIND[n]) for n, x in self.own.items() for p in x], {}
        with open(os.path.join(self.PACK, "cad", "body_counts.json"), encoding="utf-8") as f:
            counts = json.load(f)
        for cfg in ("A1", "B1"):
            with open(os.path.join(self.PACK, "cad", "bodies_%s.csv" % cfg), encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f))
            found, classes = collections.Counter(), collections.Counter(r["class"] for r in rows)
            for r in rows:
                if r["name"] not in known:
                    known[r["name"]] = P.made_part(r["name"], parts)
                p = known[r["name"]]
                self.assertEqual(r["class"] in self.KIND.values(), bool(p), r["name"])
                if p:
                    self.assertEqual(r["class"], p["kind"], r["name"])
                    self.assertRegex(r["colour"], r"^#[0-9a-f]{6}$", r["name"])
                    found[p["pn"], p["rev"]] += 1
            P.check_made(cfg, parts, found)   # stops when a made part has no body
            self.assertEqual(dict(classes, total=len(rows)), counts[cfg])

    def test_the_fastener_list_holds_types_with_pieces_only(self):
        with open(os.path.join(self.PACK, "cad", "body_counts.json"), encoding="utf-8") as f:
            counts = json.load(f)
        with open(os.path.join(self.PACK, "assembly", "fastener_schedule.csv"), encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([r["fastener"] for r in rows if not (r["qty_A1"].isdigit() and r["qty_B1"].isdigit())], [])
        for cfg in ("A1", "B1"):   # the model also has hex keys, cable tie mounts and screws inside purchased parts
            self.assertLessEqual(sum(int(r["qty_" + cfg]) for r in rows), counts[cfg]["fastener"])


class SourceCommit(unittest.TestCase):
    def test_only_a_full_commit_id_is_taken(self):
        full = "0123456789abcdef0123456789abcdef01234567"
        self.assertEqual(P.commit_id(full), full)
        for wrong in ("0123456", full[:-1], full + "8", full.upper(), "main"):
            with self.assertRaises(argparse.ArgumentTypeError):
                P.commit_id(wrong)


if __name__ == "__main__":
    unittest.main()
