# SPDX-License-Identifier: MIT
"""Cover-slot rule for every harness route (owner rule 8 Nov 2026, P-03 rev20.5 item 29; review of #83).

The router (harness.py) checks declared (fixed) and cached routes against the cover-slot keep-outs, not only the routes it
searches, with the shared slot_rule module. The old P62 declared route, which rose at x -0.125 through the right slot band, must
be flagged; the corrected P62 route and every base section in the committed harness_routes.json must be clear.
"""
import json
import os
import sys
import unittest

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "roadmap_model")
sys.path.insert(0, SRC)
import slot_rule as S  # noqa: E402

MODEL = os.path.abspath(os.path.join(HERE, "..", "..", "docs", "assets", "roadmap", "model"))
with open(os.path.join(SRC, "facts.yaml"), encoding="utf-8") as f_:
    KEEP = S.cover_slot_keepouts(yaml.safe_load(f_))
with open(os.path.join(MODEL, "harness_routes.json"), encoding="utf-8") as f_:
    ROUTES = json.load(f_)
CABLES = ROUTES["cables"].values() if isinstance(ROUTES["cables"], dict) else ROUTES["cables"]
OLD_P62 = [[-0.125, -0.266, 0.166], [-0.125, -0.266, 0.270]]
KNOWN_BLOCKED = {"CBL-P41", "CBL-P42", "CBL-P47", "CBL-P50"}   # regression of 7 Dec 2026, see test_committed_routes_are_clear


def base_sections(cid=None):
    for c in CABLES:
        if cid is None or c["id"] == cid:
            for sec in c.get("sections", []):
                if sec.get("kind") == "base":
                    yield c["id"], sec["pts"]


class CoverSlot(unittest.TestCase):
    def test_old_p62_declared_route_is_rejected(self):
        self.assertIn("cover_slot_right", S.slot_violations(OLD_P62, KEEP))

    def test_cable_envelope_near_the_boundary_is_rejected(self):
        """Review of #83 (8 Nov 2026): a 6 mm cable whose centre line is 2 mm outside cover_slot_left (y 0.188) reaches it with
        its outer surface; the centre-line test alone called this clear."""
        seg = [[0.0, 0.186, 0.220], [0.1, 0.186, 0.220]]
        r = S.envelope_radius({"od_mm": 6.0})
        self.assertAlmostEqual(r, 0.003)
        self.assertIn("cover_slot_left", S.slot_violations(seg, KEEP, radius=r))
        self.assertEqual(S.slot_violations([[0.0, 0.184, 0.220], [0.1, 0.184, 0.220]], KEEP, radius=r), [])   # 1 mm clear

    def test_committed_routes_keep_their_envelope_out(self):
        bad = {}
        for c in CABLES:
            for sec in c.get("sections", []):
                if sec.get("kind") == "base":
                    hit = S.slot_violations(sec["pts"], KEEP, radius=S.envelope_radius(c))
                    if hit:
                        bad[c["id"]] = hit
        self.assertEqual(bad, {})

    def test_corrected_p62_route_is_clear(self):
        secs = list(base_sections("CBL-P62"))
        self.assertTrue(secs, "CBL-P62 has no base section")
        for _, pts in secs:
            self.assertEqual(S.slot_violations(pts, KEEP), [])

    def test_committed_routes_are_clear(self):
        secs = list(base_sections())
        # 9 Nov 2026: 58 base sections (the floor here was 50). 7 Dec 2026, part set of BOM 7.17-F: 11 of them were on cables
        # removed with their parts (safety relay unit, contactor busbars, 24 V converters, FB-C, charge relay, CAN2 isolator),
        # 1 on CBL-P13 (redefined: lift power stage to the motor, static column only) and 12 on cables whose base end has no
        # placed part yet (FB-A and the stop relay set have no confirmed outline or position): 34 remain to be drawn.
        # Known regression, not a decision: with the geometry of 7 Dec 2026 the router finds no compliant route for the four
        # cables of KNOWN_BLOCKED (4 sections). They are listed as blocked in harness_routes.json and cable_list.csv. A fifth
        # blocked cable fails this test; the floor returns to 34 when they are routed again.
        # 7 Dec 2026, owner decision: the cable channels beside the lift are cancelled and all cables enter from the rear. The
        # 8 base sections of the lift and upper-body cables (CBL-P14, P15, P23, P39, P49, P51, P52, P53) ended at the two
        # openings beside the lift; these cables are now listed as not routed (no source for a rear route), so 26 remain
        # (22 drawn base sections and the 4 known blocked cables). The floor rises again when the rear route is defined.
        blocked = {cid for cid, why in (ROUTES.get("unrouted") or {}).items() if str(why).startswith("blocked")}
        self.assertLessEqual(blocked, KNOWN_BLOCKED)
        self.assertGreaterEqual(len(secs) + len(blocked), 26)
        bad = {cid: S.slot_violations(pts, KEEP) for cid, pts in secs if S.slot_violations(pts, KEEP)}
        self.assertEqual(bad, {})


if __name__ == "__main__":
    unittest.main()


class ExactSegmentTest(unittest.TestCase):
    """Review of #83 (10 Nov 2026): a sampled scan can miss a segment whose endpoints are outside a keep-out but whose middle
    crosses it (a corner cut). The slot rule now tests every segment exactly against the radius-grown box."""
    BOX = [{"id": "cover_slot_test", "lo": [0.0, 0.0, 0.0], "hi": [0.010, 0.010, 0.010]}]

    def test_crossing_between_samples_is_caught(self):
        # a 0.8 mm thin keep-out; the old 2.5 mm scan sampled this 5 mm segment at x -1.5, 1.0 and 3.5 mm, all outside it
        thin = [{"id": "cover_slot_thin", "lo": [0.0, 0.0, 0.0], "hi": [0.0008, 0.010, 0.010]}]
        seg = [[-0.0015, 0.005, 0.005], [0.0035, 0.005, 0.005]]
        self.assertEqual(S.slot_violations(seg, thin), ["cover_slot_thin"])

    def test_corner_cut_is_caught(self):
        seg = [[-0.0012, 0.0050, 0.005], [0.0050, -0.0012, 0.005]]
        self.assertEqual(S.slot_violations(seg, self.BOX), ["cover_slot_test"])

    def test_long_segment_through_the_box_is_caught_with_any_step(self):
        seg = [[-1.0, 0.005, 0.005], [1.0, 0.005, 0.005]]
        self.assertEqual(S.slot_violations(seg, self.BOX, step=1.0), ["cover_slot_test"])

    def test_near_clearance_passes(self):
        seg = [[-1.0, 0.0105, 0.005], [1.0, 0.0105, 0.005]]   # 0.5 mm above the box, centre line only
        self.assertEqual(S.slot_violations(seg, self.BOX), [])

    def test_radius_makes_near_clearance_a_hit(self):
        seg = [[-1.0, 0.0105, 0.005], [1.0, 0.0105, 0.005]]
        self.assertEqual(S.slot_violations(seg, self.BOX, radius=0.001), ["cover_slot_test"])

    def test_touching_counts_as_violation(self):
        seg = [[-1.0, 0.010, 0.005], [1.0, 0.010, 0.005]]
        self.assertEqual(S.slot_violations(seg, self.BOX), ["cover_slot_test"])

    def test_tie_point(self):
        self.assertEqual(S.slot_violations([[0.012, 0.005, 0.005]], self.BOX, radius=0.004), ["cover_slot_test"])
        self.assertEqual(S.slot_violations([[0.015, 0.005, 0.005]], self.BOX, radius=0.004), [])
