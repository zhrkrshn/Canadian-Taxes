import unittest

import forms.on428 as on428
import forms.on428a as on428a
import forms.on428_ws as on428_ws
import forms.t1 as t1
import forms.t1_federal_tax as fed
import forms.schedule_5 as s5
import forms.t1_federal_ws as ws
import forms.t1_refund as step6
from cells import CellSet
from tax_data import load, load_province

Y = load(2026)
O = load_province(2026, "ON")


def run(situation=None, **inputs):
    situation = {"birth_year": 1990, "province": "ON", **(situation or {})}
    cs = CellSet()
    cs.situation = situation
    for f in (t1, s5, ws, fed, step6, on428_ws, on428a, on428):
        cs.add_form(f.FORM_ID, f.cells(Y, situation))
    unknown = set(inputs) - set(cs.cells)
    assert not unknown, unknown
    not_inputs = [n for n in inputs if not cs.cells[n].is_input]
    assert not not_inputs, "calculated, not entered: %s" % not_inputs
    cs.inputs = inputs
    cs.compute("ontario_tax", *step6.RESULTS)
    return cs.values


class OntarioDataTest(unittest.TestCase):
    def test_brackets_match_cra_2026_table(self):
        self.assertEqual(O.BRACKETS, [(0, 0.0505), (53_891, 0.0915), (107_785, 0.1116),
                                      (150_000, 0.1216), (220_000, 0.1316)])

    def test_indexed_amounts_match_fall_statement(self):
        self.assertEqual(O.BASIC_PERSONAL_AMOUNT, 12_989)
        self.assertEqual((O.AGE_AMOUNT, O.AGE_AMOUNT_THRESHOLD), (6_342, 47_210))
        # [OFS]: the age amount is fully phased out above $89,490.
        self.assertAlmostEqual(O.AGE_AMOUNT_THRESHOLD + O.AGE_AMOUNT / O.AGE_AMOUNT_REDUCTION_RATE,
                               89_490, delta=1)
        # [OFS]: spouse amount $11,029, reduced above $1,103, gone at $12,132.
        self.assertEqual(O.SPOUSE_AMOUNT_BASE - O.SPOUSE_AMOUNT_MAX, 1_103)


class FunctionsTest(unittest.TestCase):
    def test_surtax(self):
        self.assertEqual(on428.surtax(5_818, O.SURTAX), 0)
        self.assertEqual(on428.surtax(7_000, O.SURTAX), round(0.20 * 1_182, 2))
        self.assertEqual(on428.surtax(8_000, O.SURTAX), round(0.20 * 2_182 + 0.36 * 554, 2))

    def test_health_premium_chart(self):
        hp = lambda x: on428.health_premium(x, O.HEALTH_PREMIUM)
        self.assertEqual(hp(20_000), 0)
        self.assertEqual(hp(22_000), 120)
        self.assertEqual(hp(30_000), 300)
        self.assertEqual(hp(37_000), 360)
        self.assertEqual(hp(40_000), 450)
        self.assertEqual(hp(48_400), 550)
        self.assertEqual(hp(60_000), 600)
        self.assertEqual(hp(72_200), 650)
        self.assertEqual(hp(100_000), 750)
        self.assertEqual(hp(200_300), 825)
        self.assertEqual(hp(500_000), 900)


class OntarioReturnTest(unittest.TestCase):
    def test_employee(self):
        v = run(employment_income=70_000, rrsp_deduction=5_000,
                cpp_employment=3_500, ei_premiums=1_100)
        self.assertEqual(v["taxable_income"], 65_000)
        # Worked by hand: 53,891 x 5.05% + 11,109 x 9.15%
        self.assertEqual(v["on_tax_on_taxable_income"], 3_737.97)
        # (12,989 + 3,500 + 1,100) x 5.05%
        self.assertEqual(v["on_non_refundable_credits"], 888.24)
        self.assertEqual(v["on_surtax"], 0)
        self.assertEqual(v["on_tax_reduction"], 0)
        self.assertEqual(v["on_health_premium"], 600)
        self.assertEqual(v["ontario_tax"], 3_449.73)
        self.assertEqual(v["provincial_tax"], 3_449.73)

    def test_low_income_tax_reduction(self):
        v = run(other_income=20_000)
        # Tax 1,010.00 minus credits 655.94 = 354.06; reduction 2 x 300 - 354.06.
        self.assertEqual(v["on_tax_before_reduction"], 354.06)
        self.assertEqual(v["on_tax_reduction"], 245.94)
        self.assertEqual(v["ontario_tax"], 108.12)
        v = run({"dependants": 1}, other_income=20_000, on_reduction_children=1)
        self.assertEqual(v["ontario_tax"], 0)

    def test_high_income_surtax(self):
        v = run(other_income=300_000)
        before = v["on_tax_before_surtax"]
        self.assertEqual(v["on_surtax"], round(0.20 * (before - 5_818) + 0.36 * (before - 7_446), 2))
        self.assertEqual(v["on_health_premium"], 900)

    def test_spouse_amount(self):
        v = run({"has_spouse": True}, other_income=50_000, spouse_net_income=5_000)
        self.assertEqual(v["on_spouse_amount"], 12_132 - 5_000)
        v = run({"has_spouse": True}, other_income=50_000, spouse_net_income=0)
        self.assertEqual(v["on_spouse_amount"], 11_029)

    def test_age_amount(self):
        v = run({"birth_year": 1960}, other_income=50_000)
        self.assertEqual(v["on_age_amount"], round(6_342 - 0.15 * (50_000 - 47_210), 2))

    def test_medical_uses_ontario_ceiling(self):
        v = run({"medical_expenses": True}, other_income=200_000, medical_expenses=5_000)
        self.assertEqual(v["on_medical_floor"], 2_940)
        self.assertEqual(v["on_allowable_medical"], 2_060)

    def test_donations(self):
        v = run({"donations": True}, other_income=80_000, eligible_donations=1_200)
        self.assertEqual(v["on_donations_credit"], round(200 * 0.0505 + 1_000 * 0.1116, 2))

    def test_lift_reduces_ontario_tax(self):
        v = run(employment_income=20_000)
        self.assertEqual(v["lift_credit"], 875)
        self.assertEqual(v["ontario_tax"], 0)

    def test_not_used_outside_ontario(self):
        self.assertFalse(on428.applies({"province": "BC"}))


if __name__ == "__main__":
    unittest.main()
