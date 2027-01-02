import unittest

from tests.helper import Y, build


def run(situation=None, **inputs):
    cs = build(situation or {"birth_year": 1990}, inputs, provincial=False)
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
        # A T4 with the full CPP and EI deducted on $70,000:
        # CPP (70,000 - 3,500) x 5.95% = 3,956.75; EI 68,900 x 1.63% = 1,123.07.
        v = run(employment_income=70_000, cpp_pensionable_earnings=70_000,
                cpp_contributions_box16=3_956.75, ei_insurable_earnings=70_000,
                ei_premiums_deducted=1_123.07)
        self.assertEqual(v["canada_employment_amount"], 1_501)
        # Schedule 8: base 66,500 x 4.95% on line 30800; first additional
        # 66,500 x 1% deducted on line 22215.
        self.assertEqual(v["cpp_employment"], 3_291.75)
        self.assertEqual(v["cpp_enhanced_deduction"], 665)
        self.assertEqual(v["ei_premiums"], 1_123.07)
        amounts = round(16_452 + 1_501 + 3_291.75 + 1_123.07, 2)
        self.assertEqual(v["total_credit_amounts"], amounts)
        tax = round(58_523 * 0.14 + (69_335 - 58_523) * 0.205, 2)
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
