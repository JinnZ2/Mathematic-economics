# SPDX-License-Identifier: CC0-1.0
import copy, json, pathlib, unittest
import conflict_map as cm

CASE = json.loads((pathlib.Path(__file__).parent / "map_us_china.json").read_text())


class Map(unittest.TestCase):
    def test_case_accepted(self):
        self.assertEqual(cm.check(CASE), [])
        self.assertTrue(len(cm.measure_next(CASE)) > 10)

    def test_one_claim_per_party(self):
        c = copy.deepcopy(CASE); c["contentions"][0]["claims"].pop()
        self.assertTrue(any("one per party" in e for e in cm.check(c)))

    def test_scarcity_needs_measure(self):
        c = copy.deepcopy(CASE); k = c["contentions"][2]
        k["sort"] = [{"kind": "REAL_SCARCITY", "basis": "x", "status": "PROPOSED"}]
        self.assertTrue(any("measured value" in e for e in cm.check(c)))

    def test_label_needs_unmatched_term(self):
        c = copy.deepcopy(CASE); k = c["contentions"][4]
        k["sort"] = [{"kind": "LABEL_FOR_MEASUREMENT", "basis": "x", "status": "PROPOSED"}]
        self.assertTrue(any("referent is DIFFERENT or UNKNOWN" in e for e in cm.check(c)))

    def test_goal_conflict_needs_both_goals(self):
        c = copy.deepcopy(CASE); k = c["contentions"][1]
        k["sort"] = [{"kind": "GOAL_CONFLICT", "basis": "x", "status": "PROPOSED"}]
        self.assertTrue(any("stated goal" in e for e in cm.check(c)))

    def test_no_motive(self):
        c = copy.deepcopy(CASE); c["contentions"][1]["sort"][0]["basis"] = "China deliberately delays"
        self.assertTrue(any("motive" in e for e in cm.check(c)))

    def test_empty_refused(self):
        c = copy.deepcopy(CASE); c["contentions"] = []
        self.assertTrue(cm.check(c))


if __name__ == "__main__":
    unittest.main()
