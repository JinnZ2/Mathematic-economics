# SPDX-License-Identifier: CC0-1.0
import copy, json, pathlib, unittest
import drift

HERE = pathlib.Path(__file__).parent
CASE = json.loads((HERE / "case_us_china_trade.json").read_text())


class Drift(unittest.TestCase):
    def test_case_accepted(self):
        errs, rep = drift.check(CASE)
        self.assertEqual(errs, [])
        kinds = {r["term"]: r["kind"] for r in rep}
        self.assertEqual(kinds["T1_dispute_appeals"], "OPEN (other side UNKNOWN)")
        self.assertEqual(kinds["T3_export_buildup"], "OPEN")

    def test_missing_party_row_refused(self):
        c = copy.deepcopy(CASE); c["terms"][0]["rows"].pop(1)
        self.assertTrue(any("one row per party" in e for e in drift.check(c)[0]))

    def test_held_with_cause_refused(self):
        c = copy.deepcopy(CASE); r = c["terms"][0]["rows"][1]; r.update(drift="HELD", cause="GOAL_CHANGED", source="x")
        self.assertTrue(any("HELD with a cause" in e for e in drift.check(c)[0]))

    def test_drift_without_source_refused(self):
        c = copy.deepcopy(CASE); r = c["terms"][0]["rows"][1]; r.update(drift="DRIFTED", source="")
        self.assertTrue(any("needs a source" in e for e in drift.check(c)[0]))

    def test_crossing(self):
        c = copy.deepcopy(CASE); r = c["terms"][0]["rows"][1]; r.update(drift="DRIFTED", cause="REACTION_TO_OTHER", source="x")
        self.assertEqual(drift.check(c)[1][0]["kind"], "CROSSING")

    def test_bad_cause_refused(self):
        c = copy.deepcopy(CASE); c["terms"][0]["rows"][0]["cause"] = "BLAME"
        self.assertTrue(drift.check(c)[0])


if __name__ == "__main__":
    unittest.main()
