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
        self.assertEqual(kinds["T3_export_buildup"], "NO_BASELINE")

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
        # a crossing needs the referent shown SAME, with each side's measure (GPT, WO-X14 B01, B03)
        c["terms"][0]["referent"] = "SAME"
        for row in c["terms"][0]["rows"]:
            row["measure"] = "appeals heard within 90 days"
        self.assertEqual(drift.check(c)[0], [])
        self.assertEqual(drift.check(c)[1][0]["kind"], "CROSSING")

    def test_referent_gate(self):
        c = copy.deepcopy(CASE); c["terms"][0]["referent"] = "DIFFERENT"
        for r in c["terms"][0]["rows"]:
            r.update(drift="DRIFTED", cause="UNKNOWN", source="x")
        self.assertEqual(drift.check(c)[1][0]["kind"], "NOT_COMPARABLE")
        c["terms"][0]["referent"] = "MAYBE"
        self.assertTrue(drift.check(c)[0])

    def test_wo_x14_probes(self):
        c = copy.deepcopy(CASE); t = c["terms"][0]; t["referent"] = "UNKNOWN"
        for r in t["rows"]:
            r.update(drift="DRIFTED", cause="UNKNOWN", source="x")
        self.assertEqual(drift.check(c)[1][0]["kind"], "OPEN (referent UNKNOWN)")           # B01
        c = copy.deepcopy(CASE); c["terms"][0]["rows"].insert(0, dict(c["terms"][0]["rows"][0]))
        self.assertTrue(any("duplicate rows" in e for e in drift.check(c)[0]))               # B02
        c = copy.deepcopy(CASE); t = c["terms"][-1]; t["referent"] = "SAME"
        self.assertTrue(any("cannot be self-certified" in e for e in drift.check(c)[0]))    # B03
        t["rows"][0]["measure"] = "mill utilization %"; t["rows"][1]["measure"] = "global solar need TW"
        self.assertTrue(any("measure different things" in e for e in drift.check(c)[0]))
        c = copy.deepcopy(CASE); c["terms"] = []
        self.assertTrue(drift.check(c)[0])                                                  # B04
        c = copy.deepcopy(CASE); c["terms"][0]["rows"][1].update(drift="DRIFTED", source="UNKNOWN", status="CARRIED")
        self.assertTrue(any("needs a source" in e for e in drift.check(c)[0]))

    def test_wo_x14_indus(self):
        rep = {r["term"]: r["kind"] for r in drift.check(CASE)[1]}
        self.assertEqual(rep["T3_export_buildup"], "NO_BASELINE")                           # D3
        self.assertEqual(rep["T6_overcapacity_term"], "NO_BASELINE + NOT_COMPARABLE")
        c = copy.deepcopy(CASE); c["terms"][1]["rows"][0]["cause"] = "NOT_APPLICABLE"
        self.assertTrue(any("drift UNKNOWN with a cause" in e for e in drift.check(c)[0]))  # D4
        c = copy.deepcopy(CASE); c["terms"][1]["rows"][0]["status"] = "UNKNOWN"
        self.assertEqual(drift.check(c)[0], [])                                             # D5
        c = copy.deepcopy(CASE); c["parties"] = ["US"]
        for t in c["terms"]:
            t["rows"] = [r for r in t["rows"] if r["party"] == "US"]
        self.assertEqual(drift.check(c)[0], [])                                             # D6
        c = copy.deepcopy(CASE); t = c["terms"][0]; t["referent"] = "SAME"
        for r in t["rows"]:
            r.update(drift="DRIFTED", cause="REACTION_TO_OTHER", source="x", measure="m")
        self.assertEqual(drift.check(c)[1][0]["kind"], "MUTUAL_REACTION")                   # spiral vs collision

    def test_read_depth(self):
        c = copy.deepcopy(CASE); c["terms"][0]["rows"][0]["read_depth"] = "PRIMARY_TEXT"
        self.assertEqual(drift.check(c)[0], [])
        c["terms"][0]["rows"][0]["status"] = "PRIMARY_TEXT"
        self.assertTrue(any("put it in read_depth" in e for e in drift.check(c)[0]))       # Kimi B3

    def test_wo_x16(self):
        c = copy.deepcopy(CASE); t = c["terms"][0]; t["referent"] = "SAME"
        for r in t["rows"]:
            r.update(drift="DRIFTED", cause="UNKNOWN", source=" ", measure=" ", read_depth="PRIMARY_TEXT")
        self.assertTrue(drift.check(c)[0])                                   # whitespace bypass refused
        c = copy.deepcopy(CASE); t = c["terms"][1]
        for r in t["rows"]:
            r.update(drift="NOT_A_PARTY", cause="NOT_APPLICABLE", source="x", status="DERIVED")
        self.assertEqual(drift.check(c)[1][1]["kind"], "NO_MEMBERS")

    def test_bad_cause_refused(self):
        c = copy.deepcopy(CASE); c["terms"][0]["rows"][0]["cause"] = "BLAME"
        self.assertTrue(drift.check(c)[0])


class WoX17(unittest.TestCase):
    def _case(self):
        import copy
        return copy.deepcopy(CASE)

    def test_numeric_source_refused(self):
        c = self._case(); t = c["terms"][0]
        for r in t["rows"]:
            r.update({"drift": "DRIFTED", "cause": "UNKNOWN", "source": 0, "measure": 0, "status": "OBSERVED"})
        errs, _ = drift.check(c)
        self.assertTrue(any("needs a source" in e for e in errs))

    def test_duplicate_parties_refused(self):
        c = self._case(); c["parties"] = [c["parties"][0], c["parties"][0]]
        errs, _ = drift.check(c)
        self.assertTrue(any("duplicate parties" in e for e in errs))

    def test_unsourced_baseline_is_no_baseline(self):
        c = self._case(); c["terms"][0]["source"] = "UNKNOWN"
        _, rep = drift.check(c)
        self.assertTrue(rep[0]["kind"].startswith("BASELINE_UNSOURCED"))

    def test_proposed_crossing_marked(self):
        c = self._case(); t = c["terms"][0]; t["referent"] = "SAME"; t["source"] = "a source"
        t["agreed"] = t.get("agreed") or "x"
        for r in t["rows"]:
            r.update({"drift": "DRIFTED", "cause": "UNKNOWN", "source": "", "measure": "kg", "status": "PROPOSED"})
        errs, rep = drift.check(c)
        self.assertEqual(errs, [])
        self.assertIn("PROPOSED", rep[0]["kind"])

if __name__ == "__main__":
    unittest.main()
