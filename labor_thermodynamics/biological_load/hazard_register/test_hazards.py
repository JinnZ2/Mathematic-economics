# SPDX-License-Identifier: CC0-1.0
# written by: Claude (claude-opus-5-5) · hazard register · 2026-12-07 · the WO-X21 mutations (GPT probes, Indus B8)
import copy, json, os, unittest
import hazards as hz
R = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hazards.json")))


class Register(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(hz.check(R), [])

    def test_workplace_cannot_vanish(self):
        r = copy.deepcopy(R); del r["exposure"][r["workplaces"][1]]
        self.assertTrue(hz.check(r))

    def test_yes_or_no_needs_evidence(self):
        r = copy.deepcopy(R); s = r["workplaces"][0]
        r["exposure"][s]["H1"]["evidence"] = "UNKNOWN"
        self.assertTrue(any("needs evidence" in e for e in hz.check(r)))
        r["exposure"][s]["H1"]["presence"] = "NO"
        self.assertTrue(any("needs evidence" in e for e in hz.check(r)))

    def test_status_vocabulary_is_in_code(self):
        r = copy.deepcopy(R); r["threshold_status"].append("WHATEVER"); r["hazards"][0]["status"] = "WHATEVER"
        self.assertTrue(any("status" in e for e in hz.check(r)))

    def test_no_total(self):
        r = copy.deepcopy(R); r["total"] = 42
        self.assertTrue(any("total" in e for e in hz.check(r)))

    def test_sourced_needs_source(self):
        r = copy.deepcopy(R); r["hazards"][0]["status"] = "SOURCED"; r["hazards"][0]["source"] = " "
        self.assertTrue(any("SOURCED needs a source" in e for e in hz.check(r)))

    def test_dose_zero_without_unit(self):
        r = copy.deepcopy(R); r["exposure"][r["workplaces"][0]]["H1"]["dose"] = 0
        self.assertTrue(any("dose" in e for e in hz.check(r)))


if __name__ == "__main__":
    unittest.main()
