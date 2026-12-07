# SPDX-License-Identifier: CC0-1.0
"""Tests. The numbers in FIX are CONSTRUCTED to exercise the arithmetic; they are not findings."""
import copy, json, pathlib, unittest
import hold_ledger as hl

EX = json.loads((pathlib.Path(__file__).parent / "holds_example.json").read_text())
FIX = {"id": "T", "goods": "g", "where": "w", "since": "s",
       "cause": {"kind": "ADMIN_PROCESSING", "office": "o", "step": "s", "legal_clock": "UNKNOWN", "release_by": "r"},
       "delay_gain": [{"who": "UNKNOWN", "holds": "UNKNOWN", "gains": "UNKNOWN", "counted_as": "UNKNOWN", "source": "", "status": "UNKNOWN", "own_cost": "UNKNOWN"}],
       "spend": [
           {"what": "a", "billed": "x", "pays_physically": {"value": 10, "unit": "kWh", "per": "per day of one unit"}, "clock_to_harm": "h", "clock_to_relief": "r", "source": "CONSTRUCTED"},
           {"what": "b", "billed": "EMPTY", "pays_physically": {"value": 2, "unit": "MJ", "per": "per day of one unit"}, "clock_to_harm": "h", "clock_to_relief": "r", "source": "CONSTRUCTED"},
           {"what": "c", "billed": "EMPTY", "pays_physically": {"value": 3, "unit": "person-hours", "per": "per day of one line"}, "clock_to_harm": "h", "clock_to_relief": "r", "source": "CONSTRUCTED"},
           {"what": "d", "billed": "EMPTY", "pays_physically": "EMPTY", "clock_to_harm": "h", "clock_to_relief": "r", "source": ""}]}


class Hold(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(hl.check(EX[0]), [])
        self.assertEqual(hl.check(EX[1]), [])
        self.assertEqual(hl.check(EX[2]), [])            # GPT's Ever Given hold
        self.assertEqual(hl.check(EX[3]), [])            # Indus's UFLPA hold
        self.assertTrue(any("not a word" in e for e in hl.check(EX[-1])))

    def test_bare_word_in_field(self):
        h = copy.deepcopy(FIX); h["cause"]["step"] = "administrative"
        self.assertTrue(any("bare label" in e for e in hl.check(h)))

    def test_contract_needs_form_and_purpose(self):
        h = copy.deepcopy(EX[1]); h["cause"]["form"] = "SIGNED"
        self.assertTrue(any("contract form" in e for e in hl.check(h)))
        h = copy.deepcopy(EX[1]); del h["cause"]["stated_purpose"]
        self.assertTrue(any("stated_purpose" in e for e in hl.check(h)))

    def test_delay_gain_required(self):
        h = copy.deepcopy(FIX); h["delay_gain"] = []
        self.assertTrue(any("delay_gain" in e for e in hl.check(h)))
        h = copy.deepcopy(FIX); del h["delay_gain"]
        self.assertTrue(any("delay_gain" in e for e in hl.check(h)))
        h = copy.deepcopy(FIX); h["delay_gain"][0]["gains"] = ""
        self.assertTrue(any("must name gains" in e for e in hl.check(h)))

    def test_wo_x14_probes(self):
        h = copy.deepcopy(EX[1]); h["cause"].update(form="WRITTEN", parties="parties", clause="administrative delay",
                                                    stated_purpose="COMMERCIAL", release_by="office")
        self.assertTrue(sum("bare label" in e for e in hl.check(h)) >= 3)                    # C01
        self.assertIn("UNKNOWN (no measured energy row)", hl.render(EX[1]))                 # C02
        h = copy.deepcopy(FIX); h["spend"][1]["pays_physically"]["per"] = "per week of one warehouse"
        self.assertEqual(len(hl.ledger(h)[1]), 2)                                           # C03 bases kept apart
        h = copy.deepcopy(EX[1]); h["delay_gain"][0]["gains"] = "intentionally sabotages delivery for profit"
        self.assertTrue(any("states an intent" in e for e in hl.check(h)))                  # C04
        h = copy.deepcopy(EX[1]); h["delay_gain"] = None
        self.assertTrue(any("null is not" in e for e in hl.check(h)))                       # C05
        h = copy.deepcopy(FIX); h["spend"][0]["pays_physically"]["value"] = True
        self.assertTrue(any("not a measured number" in e for e in hl.check(h)))             # C06
        h = copy.deepcopy(FIX); h["cause"] = {"kind": "UNKNOWN"}; h["delay_gain"][0]["status"] = "INFERRED"
        self.assertTrue(any("gain stays UNKNOWN" in e for e in hl.check(h)))                # Aisha Q2

    def test_wo_x14_indus(self):
        h = copy.deepcopy(FIX); h["spend"] = []
        self.assertTrue(any("no rows" in e for e in hl.check(h)))
        h = copy.deepcopy(FIX); h["since"] = ""
        self.assertTrue(any("since is blank" in e for e in hl.check(h)))
        h = copy.deepcopy(FIX); h["cause"]["step"] = 7
        self.assertTrue(any("must be text" in e for e in hl.check(h)))
        h = copy.deepcopy(FIX); h["spend"][0]["pays_physically"]["value"] = 0; h["spend"][0]["source"] = ""
        self.assertTrue(any("measured zero" in e for e in hl.check(h)))
        h = copy.deepcopy(FIX); h["delay_gain"][0]["who"] = "Port X"
        self.assertTrue(any("reads as blame" in e for e in hl.check(h)))

    def test_basis_required(self):
        h = copy.deepcopy(FIX); h["spend"][0]["pays_physically"]["per"] = "per day"
        self.assertTrue(any("per what, of what" in e for e in hl.check(h)))

    def test_money_proxy_needs_physical(self):
        h = copy.deepcopy(EX[1]); del h["spend"][2]["physical_under"]
        self.assertTrue(any("physical_under" in e for e in hl.check(h)))

    def test_ledger_units_and_void(self):
        self.assertEqual(hl.check(FIX), [])
        rows, mj, by_unit, void = hl.ledger(FIX)
        self.assertEqual(mj, {"per day of one unit": 10 * 3.6 + 2})   # same basis only; person-hours never added
        self.assertEqual(by_unit, {"person-hours (per day of one line)": 3})
        self.assertEqual(void, 1)
        self.assertEqual([r[1] for r in rows], ["billed yes · physical yes", "billed none · physical yes",
                                                "billed none · physical yes", "VOID (billed none, physical none)"])


if __name__ == "__main__":
    unittest.main()
