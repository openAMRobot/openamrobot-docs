# SPDX-License-Identifier: MIT
"""Texts of the exploded view (model/exploded.json) against the model that is drawn.

The tour ran over the model of a new hardware issue with the captions of the model before it: they named parts in places that
are given up and called parts and cables missing that the view draws. A caption or a stage text that names a superseded
component, or calls a drawn part missing, must fail.
"""
import json
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(os.path.dirname(os.path.dirname(HERE)), "docs", "assets", "roadmap", "model")

# superseded begin: words of the earlier layouts, by the id of their component in placement.json rev23.superseded
OLD_WORDS = {
    "bay_usbpd": r"USB-PD", "bay_usbcan": r"USB-(?:to-)?CAN", "bay_lidar_uart": r"UART adapter", "bay_pwr032": r"3\.3 V regulator",
    "bay_rsd60": r"RSD-60G", "bay_can1": r"SN65HVD230", "rz_fbb": r"FB-B", "rz_f0": r"F0 at the plate front", "rz_fchg": r"F-CHG",
    "rz_batcon": r"keyed connector PWR-018", "ch_central": r"central channels?", "wheel_guards": r"over-wheel", "rear_plate": r"power plate",
    "tz_receiver": r"[Ww]ireless|receiver", "side_plates": r"side (?:zones?|mounting plates?)",
}
# sentences that say that a part or a cable is missing in the view, although the view draws it
NOT_DRAWN = {"not placed yet": r"not placed yet", "position not confirmed": r"position (?:is )?not confirmed", "FB-A": r"FB-A",
             "cables not drawn": r"cables are not (?:drawn|routed)|not routed in this model|listed(?: there)?,? (?:and )?not drawn",
             "USB hub in the front bay": r"(?i)front bay[^.]*USB hub"}
# superseded end


def old_words(text):
    """Names of the entries of OLD_WORDS and NOT_DRAWN that the text uses."""
    return [k for d in (OLD_WORDS, NOT_DRAWN) for k, rx in d.items() if re.search(rx, text)]


class TourTexts(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(MODEL, "exploded.json"), encoding="utf-8") as f:
            self.view = json.load(f)
        with open(os.path.join(MODEL, "rev46_summary.json"), encoding="utf-8") as f:
            self.superseded = set(json.load(f)["superseded_components"])
        with open(os.path.join(MODEL, "placement.json"), encoding="utf-8") as f:
            place = json.load(f)
        self.drawn = {c["id"] for c in place["components"]}
        self.names = {c["id"]: c["name"] for c in place["rev23"]["superseded"]["components"]}

    def texts(self):
        out = [("tour, %s s" % k["t"], k["caption"]) for k in self.view["tour"]["keys"] if k.get("caption")]
        return out + [("stage %d" % s["n"], s["text"]) for s in self.view["stages"]]

    def test_the_word_list_covers_components_that_are_gone(self):
        self.assertEqual(sorted(set(OLD_WORDS) - self.superseded), [])
        self.assertEqual(sorted(set(OLD_WORDS) & self.drawn), [])

    def test_no_text_names_a_superseded_component(self):
        for where, text in self.texts():
            self.assertEqual(old_words(text), [], "%s: %s" % (where, text))
            for cid in self.superseded - self.drawn:
                self.assertNotIn(self.names[cid], text, where)

    def test_the_old_captions_fail(self):
        # superseded begin: captions of the model of 8 Dec 2026
        for text in ("Front bay side zones: on the robot's left the USB-PD supply and the 3.3 V regulator, on its right the USB hub",
                     "Front bay: computer, breaker block, USB hub",
                     "Rear power bay, cover off: F0 at the plate front and FB-B on its shelf",
                     "The stop relays K1 and K2 and the precharge parts are not placed yet",
                     "Lift controller CTL-017 on the static column (position not confirmed)",
                     "Cables to parts that are not placed yet are listed, not drawn",
                     "One cable chain behind the lift. The cables are not routed in this model",
                     "The lift and upper-body cables are not drawn: cable route at the rear as in the CAD",
                     "4 + 4 cells in two side trays, joined by the keyed connector PWR-018"):
            self.assertTrue(old_words(text), text)
        # superseded end

    def test_the_present_captions_pass(self):
        for text in ("Front bay: control cartridge with base controller, IMU and three CAN boards, breaker block, computer. The USB hub sits in the lift-top enclosure",
                     "Rear tower, cover off: contactors K1 and K2, safety relay PNOZ s3, main fuse",
                     "Battery: cells upright in two printed side trays, joined by the series link C00 (its connector PWR-018 is on HOLD)"):
            self.assertEqual(old_words(text), [], text)

    def test_each_harness_text_is_marked_preliminary(self):
        found = [(w, t) for w, t in self.texts() if re.search(r"(?i)\bharness\b", t)]
        self.assertGreaterEqual(len(found), 3)
        self.assertEqual([w for w, t in found if "PRELIMINARY" not in t], [])


if __name__ == "__main__":
    unittest.main()
