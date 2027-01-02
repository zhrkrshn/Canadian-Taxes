import unittest

import forms.t1 as t1
import forms.t1_federal_tax as fed
import forms.schedule_5 as s5
import forms.t1_federal_ws as ws
from cells import CellSet
from tax_data import load

Y = load(2026)


def run(situation=None, **inputs):
    situation = situation or {"birth_year": 1990}
    cs = CellSet()
    for f in (t1, s5, ws, fed):
        cs.add_form(f.FORM_ID, f.cells(Y, situation))
    unknown = set(inputs) - set(cs.cells)
    assert not unknown, unknown
    not_inputs = [n for n in inputs if not cs.cells[n].is_input]
    assert not not_inputs, "calculated, not entered: %s" % not_inputs
    cs.inputs = inputs
    cs.compute("net_federal_tax")
    return cs.values


class FederalTaxTest(unittest.TestCase):
    def test_no_income(self):
        v = run()
        self.assertEqual(v["net_federal_tax"], 0)
        self.assertEqual(v["basic_personal_amount"], 16_452)

    def test_finance_worked_example(self):
        # Department of Finance report, Table 3: $60,000 of income, claiming only
        # the basic personal amount: tax $8,496 - credit $2,303 = $6,193.
        v = run(other_income=60_000)
        self.assertEqual(round(v["federal_tax_on_taxable_income"]), 8_496)
        self.assertEqual(round(v["non_refundable_credits"]), 2_303)
        self.assertEqual(round(v["net_federal_tax"]), 6_193)

    def test_employee_gets_canada_employment_amount(self):
        v = run(employment_income=70_000, cpp_employment=3_500, ei_premiums=1_100)
        self.assertEqual(v["canada_employment_amount"], 1_501)
        amounts = 16_452 + 1_501 + 3_500 + 1_100
        self.assertEqual(v["total_credit_amounts"], amounts)
        tax = round(58_523 * 0.14 + (70_000 - 58_523) * 0.205, 2)
        self.assertAlmostEqual(v["net_federal_tax"], round(tax - round(amounts * 0.14, 2), 2))

    def test_canada_employment_amount_limited_to_employment_income(self):
        v = run(employment_income=900)
        self.assertEqual(v["canada_employment_amount"], 900)

    def test_age_amount_only_for_65_or_older(self):
        self.assertEqual(run({"birth_year": 1962}, other_income=30_000)["age_amount"], 0)
        v = run({"birth_year": 1961}, other_income=50_000)
        self.assertEqual(v["age_amount"], round(9_208 - (50_000 - 46_432) * 0.15, 2))

    def test_medical_expenses(self):
        v = run(other_income=40_000, medical_expenses=2_000)
        self.assertEqual(v["medical_expense_floor"], 1_200)
        self.assertEqual(v["allowable_medical_expenses"], 800)
        v = run(other_income=40_000, medical_expenses=500)
        self.assertEqual(v["allowable_medical_expenses"], 0)

    def test_caps(self):
        v = run(home_buyers_claimed=15_000, volunteer_firefighters_claimed=6_000)
        self.assertEqual(v["home_buyers"], 10_000)
        self.assertEqual(v["volunteer_firefighters"], 6_000)

    def test_caregiver_children(self):
        self.assertEqual(run(caregiver_children_count=2)["caregiver_children"], 5_480)

    def test_credits_cannot_make_tax_negative(self):
        v = run(other_income=20_000, dividend_credit_on_slips=5_000)
        self.assertEqual(v["basic_federal_tax"], 0)
        self.assertEqual(v["net_federal_tax"], 0)

    def test_part_c(self):
        v = run(other_income=100_000, foreign_tax_credit=500,
                political_contributions=100, special_taxes=10)
        basic = v["basic_federal_tax"]
        self.assertAlmostEqual(v["federal_tax"], basic - 500)
        self.assertAlmostEqual(v["net_federal_tax"], basic - 500 - 75 + 10)

    def test_high_income_uses_reduced_basic_personal_amount(self):
        v = run(other_income=300_000)
        self.assertEqual(v["basic_personal_amount"], 14_829)


if __name__ == "__main__":
    unittest.main()
