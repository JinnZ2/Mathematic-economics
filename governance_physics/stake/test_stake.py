# SPDX-License-Identifier: CC0-1.0
# written by: Claude (claude-opus-5-5) · stake de-weld · 2026-12-07
import copy, json, os, unittest
import stake as sk

CASE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "example_cab_vs_desk.json")))


class Stake(unittest.TestCase):
    def test_example_valid(self):
        self.assertEqual(sk.check(CASE), [])

    def test_bad_kind(self):
        c = copy.deepcopy(CASE); c["holders"][0]["stakes"][0]["kind"] = "INTEREST"
        self.assertTrue(any("kind" in e for e in sk.check(c)))

    def test_loop_field_not_dropped(self):
        c = copy.deepcopy(CASE); del c["holders"][0]["stakes"][1]["loop"]["delay"]
        self.assertTrue(any("loop.delay missing" in e for e in sk.check(c)))

    def test_filled_loop_needs_source(self):
        c = copy.deepcopy(CASE); c["holders"][0]["stakes"][1]["loop"]["rewards"] = "BELIEF"
        self.assertTrue(any("loop.source" in e for e in sk.check(c)))

    def test_others_need_who(self):
        c = copy.deepcopy(CASE); c["holders"][1]["stakes"][0]["loop"]["error_borne_who"] = "UNKNOWN"
        self.assertTrue(any("say who" in e for e in sk.check(c)))

    def test_motive_refused(self):
        c = copy.deepcopy(CASE); c["holders"][1]["stakes"][0]["what"] = "writes this in order to cut costs"
        self.assertTrue(any("motive" in e for e in sk.check(c)))

    def test_fact_needs_source(self):
        c = copy.deepcopy(CASE); c["holders"][1]["stakes"][0]["source"] = " "
        self.assertTrue(any("has no source" in e for e in sk.check(c)))

    def test_strength_range(self):
        c = copy.deepcopy(CASE); c["holders"][0]["stakes"][0]["loop"]["strength"] = 3
        self.assertTrue(any("strength" in e for e in sk.check(c)))
        c["holders"][0]["stakes"][0]["loop"]["strength"] = True
        self.assertTrue(any("strength" in e for e in sk.check(c)))

    def test_readings(self):
        self.assertEqual(sk.reading({"rewards": "PHYSICAL_OUTCOME", "error_borne_by": "HOLDER"}), "COUPLED")
        self.assertEqual(sk.reading({"rewards": "BELIEF", "error_borne_by": "OTHERS"}), "DECOUPLED")
        self.assertEqual(sk.reading({"rewards": "UNKNOWN", "error_borne_by": "OTHERS"}), "OPEN")
        self.assertEqual(sk.reading({"rewards": "BOTH", "error_borne_by": "SHARED"}), "MIXED")
        self.assertEqual(sk.reading({"rewards": "PHYSICAL_OUTCOME", "error_borne_by": "OTHERS"}), "PHYSICAL_ELSEWHERE")
        self.assertEqual(sk.reading({"rewards": "BELIEF", "error_borne_by": "HOLDER"}), "BELIEF_SELF")
        self.assertEqual(sk.reading({"rewards": "PHYSICAL_OUTCOME", "error_borne_by": "HOLDER", "delay": "NEVER"}),
                         "COUPLED_IN_FORM")

    def test_one_scale_every_kind_printed(self):
        out = sk.render(CASE)
        for h in CASE["holders"]:
            seg = out.split(h["name"], 1)[1]
            for k in sk.KINDS:
                self.assertIn(k, seg)
        self.assertIn("MEASURE NEXT", out)

    def test_wo_x18_sources_and_delay(self):
        c = copy.deepcopy(CASE); c["holders"][0]["stakes"][1]["loop"]["rewards"] = "BELIEF"
        for bad in (0, [], " "):
            c["holders"][0]["stakes"][1]["loop"]["source"] = bad
            self.assertTrue(any("loop.source" in e for e in sk.check(c)), bad)
        c = copy.deepcopy(CASE); c["holders"][0]["stakes"][0]["loop"]["delay"] = {"value": 1, "unit": "bananas"}
        self.assertTrue(any("loop.delay" in e for e in sk.check(c)))
        c = copy.deepcopy(CASE); c["holders"][1]["stakes"][0]["what"] = "his conclusion follows his funder's interest"
        self.assertTrue(any("motive" in e for e in sk.check(c)))
        c = copy.deepcopy(CASE); c["holders"][0]["stakes"][0]["status"] = "LIKELY"
        self.assertTrue(any("status" in e for e in sk.check(c)))

    def test_wo_x18_kimi_breaks(self):
        c = copy.deepcopy(CASE); c["holders"][1]["stakes"][0]["loop"]["error_borne_who"] = "voters he wants to fool"
        self.assertTrue(any("motive" in e for e in sk.check(c)))          # B1a
        c = copy.deepcopy(CASE); c["holders"][0]["stakes"][0]["loop"]["confidence"] = "certain"
        self.assertTrue(any("does not read" in e for e in sk.check(c)))   # B1b

    def test_empty_refused(self):
        self.assertTrue(sk.check({"holders": []}))


if __name__ == "__main__":
    unittest.main()
