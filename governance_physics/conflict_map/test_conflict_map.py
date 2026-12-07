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
        self.assertTrue(any("LABEL_FOR_MEASUREMENT needs" in e for e in cm.check(c)))

    def test_goal_conflict_needs_both_goals(self):
        c = copy.deepcopy(CASE); k = c["contentions"][1]
        k["sort"] = [{"kind": "GOAL_CONFLICT", "basis": "x", "status": "PROPOSED"}]
        self.assertTrue(any("stated goal" in e for e in cm.check(c)))

    def test_wo_x18_kimi_goal_scanned(self):
        c = copy.deepcopy(CASE); c["contentions"][1]["claims"][0]["goal"] = "a policy that wants to harm our exporters"
        self.assertTrue(any("motive" in e for e in cm.check(c)))

    def test_no_motive(self):
        c = copy.deepcopy(CASE); c["contentions"][1]["sort"][0]["basis"] = "China deliberately delays"
        self.assertTrue(any("motive" in e for e in cm.check(c)))

    def test_wo_x16_gates(self):
        c = copy.deepcopy(CASE); k = c["contentions"][2]
        k["physical"] = [{"flow": "unrelated", "unit": "x", "value": 0, "per": "x", "source": "UNKNOWN"}]
        k["sort"] = [{"kind": "REAL_SCARCITY", "basis": "x", "status": "PROPOSED"}]
        self.assertTrue(any("need or limit" in e for e in cm.check(c)))          # D5
        c = copy.deepcopy(CASE); k = c["contentions"][4]
        k["scope"] = [{"term": "zzz", "referent": "UNKNOWN", "source": "UNKNOWN"}]
        k["sort"] = [{"kind": "LABEL_FOR_MEASUREMENT", "basis": "x", "status": "PROPOSED"}]
        self.assertTrue(any("appears in the contention" in e for e in cm.check(c)))  # D8
        c = copy.deepcopy(CASE); k = c["contentions"][1]
        for r in k["claims"]:
            r.update(goal="UNKNOWN", goal_source="x")
        k["sort"] = [{"kind": "GOAL_CONFLICT", "basis": "x", "status": "PROPOSED"}]
        self.assertTrue(any("stated goal" in e for e in cm.check(c)))            # D6

    def test_wo_x16_kimi(self):
        c = copy.deepcopy(CASE); c["contentions"][0]["stated_as"] = "China's deliberate plot to dominate"
        self.assertTrue(any("states a motive" in e for e in cm.check(c)))
        c = copy.deepcopy(CASE); del c["contentions"][0]["scope"][0]["term"]
        self.assertTrue(any("has no term" in e for e in cm.check(c)))
        c = copy.deepcopy(CASE); c["contentions"][2]["sort"] = [{"kind": "OTHER", "basis": "a kind not listed", "status": "PROPOSED"}]
        self.assertEqual(cm.check(c), [])

    def test_wo_x17(self):
        c = copy.deepcopy(CASE); c["contentions"][0]["claims"][0]["claim"] = 'Party said "it intends to harm us"'
        self.assertTrue(any("states a motive" in e for e in cm.check(c)))
        c["contentions"][0]["claims"][0]["attributed"] = True
        self.assertFalse(any("states a motive" in e for e in cm.check(c)))
        c = copy.deepcopy(CASE); c["contentions"][2]["scope"] = []
        self.assertTrue(any("scope is empty" in e for e in cm.check(c)))
        c = copy.deepcopy(CASE); k = c["contentions"][2]
        k["physical"] = [{"flow": "x", "unit": "t", "value": float("nan"), "per": "y", "source": "s", "need_or_limit": "n"}]
        k["sort"] = [{"kind": "REAL_SCARCITY", "basis": "b", "status": "PROPOSED"}]
        self.assertTrue(any("REAL_SCARCITY" in e for e in cm.check(c)))
        c = copy.deepcopy(CASE); k = c["contentions"][4]
        k["scope"] = [{"term": "a", "referent": "UNKNOWN", "source": "x"}]
        k["sort"] = [{"kind": "LABEL_FOR_MEASUREMENT", "basis": "b", "status": "PROPOSED"}]
        self.assertTrue(any("LABEL_FOR_MEASUREMENT needs" in e for e in cm.check(c)))
        c = copy.deepcopy(CASE); k = c["contentions"][2]
        for r in k["claims"]:
            r["goal"], r["goal_source"] = "same goal", "s"
        k["sort"] = [{"kind": "GOAL_CONFLICT", "basis": "b", "status": "PROPOSED"}]
        errs = cm.check(c)
        self.assertTrue(any("identical goals" in e for e in errs) and any("incompatibility" in e for e in errs))
        c = copy.deepcopy(CASE); c["contentions"][2]["sort"] = [{"kind": "OTHER", "basis": "a kind not listed", "status": "PROPOSED"}]
        self.assertIn("(a kind not listed)", cm.render(c))

    def test_empty_refused(self):
        c = copy.deepcopy(CASE); c["contentions"] = []
        self.assertTrue(cm.check(c))


if __name__ == "__main__":
    unittest.main()
