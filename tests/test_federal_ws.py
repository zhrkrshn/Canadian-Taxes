import unittest

import forms.t1_federal_ws as ws
from tests.test_federal_tax import Y, run
from tests.test_refund import run as run_with_step6


def run6(situation, **inputs):
    """Run through Step 6, where the refundable supplement goes."""
    return run_with_step6({"birth_year": 1990, "province": "NS", **situation}, **inputs).values


class PensionTest(unittest.TestCase):
    def test_capped_at_maximum(self):
        v = run({"birth_year": 1955, "pension_income": True}, other_pensions=30_000)
        self.assertEqual(v["pension_income_amount"], 2_000)

    def test_excludes_ineligible_amounts(self):
        v = run({"birth_year": 1955, "pension_income": True}, other_pensions=3_000,
                pension_us_ira=1_200, pension_rrif_transferred=500)
        self.assertEqual(v["pension_income_amount"], 1_300)

    def test_rrsp_annuity(self):
        v = run({"birth_year": 1955, "pension_income": True}, rrsp_income=800, rrsp_annuity_payments=800)
        self.assertEqual(v["pension_income_amount"], 800)

    def test_none_without_pension(self):
        self.assertEqual(run(other_income=50_000)["pension_income_amount"], 0)


class DisabilityTest(unittest.TestCase):
    def test_adult(self):
        v = run({"birth_year": 1980, "other_items": True}, other_income=30_000,
                disability_tax_credit_approved=1)
        self.assertEqual(v["disability_self"], 10_341)

    def test_not_approved(self):
        self.assertEqual(run(other_income=30_000)["disability_self"], 0)

    def test_under_18_supplement(self):
        v = run({"birth_year": 2010, "other_items": True}, other_income=5_000,
                disability_tax_credit_approved=1, disability_care_expenses_self=4_033)
        self.assertEqual(v["disability_self"], 10_341 + 6_032 - 500)

    def test_transfer_from_dependant(self):
        v = run({"dependants": 1}, other_income=60_000, disability_dep_claim=1,
                disability_dep_under_18=1, disability_dep_line_98=16_452,
                disability_dep_taxable_income=20_000)
        self.assertEqual(v["disability_dep_amount"], 16_373)
        self.assertEqual(v["disability_transferred"], 16_373 + 16_452 - 20_000)


class MedicalOtherDependantsTest(unittest.TestCase):
    def test_floor_per_dependant(self):
        v = run({"medical_expenses": True, "dependants": 1}, other_income=60_000,
                medical_dep1_expenses=5_000, medical_dep1_net_income=10_000,
                medical_dep2_expenses=4_000, medical_dep2_net_income=200_000)
        # 5,000 - 300 and 4,000 - 2,890; no federal maximum per dependant.
        self.assertEqual(v["medical_expenses_other_dependants"], 4_700 + 1_110)
        self.assertEqual(v["allowable_medical_expenses"], 5_810)


class DividendTaxCreditTest(unittest.TestCase):
    def test_from_slips(self):
        v = run(taxable_dividends=13_800, dividend_credit_on_slips=2_000)
        self.assertEqual(v["dividend_tax_credit"], 2_000)

    def test_without_slips(self):
        v = run(taxable_dividends=13_800, taxable_dividends_other=2_300,
                taxable_dividends_no_slip=13_800, taxable_dividends_other_no_slip=2_300)
        self.assertEqual(v["dividend_tax_credit"], round(11_500 * 0.150198 + 2_300 * 0.090301, 2))


class PoliticalContributionTest(unittest.TestCase):
    def test_tiers(self):
        credit = lambda c: ws.political_contribution_credit(c, Y)
        self.assertEqual(credit(0), 0)
        self.assertEqual(credit(400), 300)
        self.assertEqual(credit(750), 475)
        self.assertEqual(credit(1_000), round(475 + 250 * 0.3333, 2))
        self.assertEqual(credit(1_275), 650)
        self.assertEqual(credit(5_000), 650)


class SocialBenefitsRepaymentTest(unittest.TestCase):
    SENIOR = {"birth_year": 1955, "pension_income": True}

    def test_figures_match_cra(self):
        # CRA indexation table, 2026 column.
        self.assertEqual(Y.OAS_REPAYMENT_THRESHOLD, 95_323)
        self.assertEqual((Y.MEDICAL_SUPPLEMENT_MAX, Y.MEDICAL_SUPPLEMENT_MIN_EARNINGS,
                          Y.MEDICAL_SUPPLEMENT_FAMILY_THRESHOLD), (1_534, 4_478, 33_960))

    def test_no_repayment_below_threshold(self):
        v = run(self.SENIOR, oas_pension=8_000, other_pensions=80_000)
        self.assertEqual(v["social_benefits_repayment"], 0)

    def test_oas_repayment(self):
        v = run(self.SENIOR, oas_pension=8_000, other_pensions=100_000)
        # 15% x (108,000 - 95,323)
        self.assertEqual(v["social_benefits_repayment"], 1_901.55)
        self.assertEqual(v["net_income"], 108_000 - 1_901.55)

    def test_limited_to_oas_received(self):
        v = run(self.SENIOR, oas_pension=2_000, other_pensions=200_000)
        self.assertEqual(v["social_benefits_repayment"], 2_000)

    def test_ei_repayment_added_and_lowers_oas_income(self):
        v = run({**self.SENIOR, "government_benefits": True}, oas_pension=8_000,
                other_pensions=100_000, ei_benefits_repayment=1_000)
        self.assertEqual(v["oas_repayment"], round(0.15 * (107_000 - 95_323), 2))
        self.assertEqual(v["social_benefits_repayment"], round(0.15 * 11_677 + 1_000, 2))


class MedicalSupplementTest(unittest.TestCase):
    MED = {"medical_expenses": True}

    def test_basic(self):
        v = run6(self.MED, employment_income=20_000, medical_expenses=3_000)
        # Allowable 3,000 - 600 = 2,400; 25% = 600; family income under $33,960.
        self.assertEqual(v["medical_expense_supplement"], 600)
        # Plus the full Canada workers benefit for a single person ($1,665).
        self.assertEqual(v["refund"], 600 + 1_665)

    def test_capped_and_reduced(self):
        v = run6(self.MED, employment_income=40_000, medical_expenses=10_000)
        # min(1,534, 25% x 8,800) - 5% x (40,000 - 33,960)
        self.assertEqual(v["medical_expense_supplement"], round(1_534 - 0.05 * 6_040, 2))

    def test_needs_minimum_earnings(self):
        v = run6(self.MED, other_income=20_000, medical_expenses=3_000)
        self.assertEqual(v["medical_expense_supplement"], 0)
        v = run6(self.MED, net_business_income=4_000, medical_expenses=3_000, other_income=5_000)
        self.assertEqual(v["medical_expense_supplement"], 0)

    def test_must_be_18(self):
        v = run6({**self.MED, "birth_year": 2010}, employment_income=20_000, medical_expenses=3_000)
        self.assertEqual(v["medical_expense_supplement"], 0)

    def test_spouse_income_counts(self):
        v = run6({**self.MED, "has_spouse": True}, employment_income=20_000,
                medical_expenses=3_000, spouse_net_income=30_000)
        self.assertEqual(v["medical_supplement_family_income"], 50_000)
        self.assertEqual(v["medical_expense_supplement"], 0)


if __name__ == "__main__":
    unittest.main()
