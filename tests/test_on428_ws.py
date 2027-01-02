import unittest

from tests.test_on428 import O, run


class WorksheetDataTest(unittest.TestCase):
    def test_figures_match_sources(self):
        # Fall Statement: caregiver $6,122 above $20,944, gone at $27,066.
        self.assertEqual(O.CAREGIVER_BASE - O.CAREGIVER_MAX, 20_944)
        self.assertEqual((O.DISABILITY_SUPPLEMENT_MAX, O.DISABILITY_CARE_EXPENSE_THRESHOLD), (6_121, 3_585))
        self.assertEqual(O.MEDICAL_OTHER_DEPENDANT_MAX, 15_846)
        # Ontario dividend tax credit page: 2020 to 2026, 10.0% and 2.9863%.
        self.assertEqual((O.DIVIDEND_CREDIT_ELIGIBLE, O.DIVIDEND_CREDIT_OTHER), (0.10, 0.029863))


DEP = {"dependants": 1}


class CaregiverTest(unittest.TestCase):
    def test_reduced_by_dependant_income(self):
        v = run(DEP, other_income=50_000, on_caregiver_count=1, on_caregiver_dep1_net_income=22_000)
        self.assertEqual(v["on_caregiver_amount"], 27_066 - 22_000)

    def test_maximum_and_several_dependants(self):
        v = run(DEP, other_income=50_000, on_caregiver_count=2,
                on_caregiver_dep1_net_income=10_000, on_caregiver_dep2_net_income=26_000,
                on_caregiver_dep3_net_income=0)
        # Dependant 3 is ignored because the count is 2.
        self.assertEqual(v["on_caregiver_amount"], 6_122 + 1_066)

    def test_no_dependants_counted(self):
        v = run(DEP, other_income=50_000, on_caregiver_dep1_net_income=0)
        self.assertEqual(v["on_caregiver_amount"], 0)

    def test_less_amount_claimed_as_eligible_dependant(self):
        v = run(DEP, other_income=50_000, claims_eligible_dependant=1,
                eligible_dependant_net_income=10_000, on_caregiver_count=1,
                on_caregiver_dep1_net_income=10_000, on_caregiver_dep1_is_eligible_dependant=1)
        self.assertEqual(v["on_eligible_dependant_amount"], 2_132)
        self.assertEqual(v["on_caregiver_amount"], 6_122 - 2_132)


class DisabilityTest(unittest.TestCase):
    def test_adult(self):
        v = run(other_income=30_000, disability_self_claimed=10_341)
        self.assertEqual(v["on_disability_self"], 10_494)

    def test_none_without_federal_claim(self):
        self.assertEqual(run(other_income=30_000)["on_disability_self"], 0)

    def test_under_18_supplement(self):
        v = run({"birth_year": 2010, "other_items": True}, other_income=10_000,
                disability_self_claimed=10_341, on_disability_care_expenses_self=4_000)
        self.assertEqual(v["on_disability_self"], 10_494 + 6_121 - (4_000 - 3_585))

    def test_transfer_from_dependant(self):
        v = run(DEP, other_income=60_000, on_disability_dep_claim=1, on_disability_dep_under_18=1,
                on_disability_dep_line_28=13_000, on_disability_dep_taxable_income=20_000)
        self.assertEqual(v["on_disability_dep_amount"], 10_494 + 6_121)
        self.assertEqual(v["on_disability_transferred"], 16_615 + 13_000 - 20_000)

    def test_transfer_limited_to_dependant_amount(self):
        v = run(DEP, other_income=60_000, on_disability_dep_claim=1,
                on_disability_dep_line_28=13_000, on_disability_dep_taxable_income=0)
        self.assertEqual(v["on_disability_transferred"], 10_494)


class MedicalOtherDependantsTest(unittest.TestCase):
    def test_floor_uses_dependant_net_income(self):
        v = run({"medical_expenses": True, "dependants": 1}, other_income=60_000,
                on_medical_dep1_expenses=5_000, on_medical_dep1_net_income=10_000)
        self.assertEqual(v["on_medical_other_dependants"], 4_700)

    def test_maximum_per_dependant(self):
        v = run({"medical_expenses": True, "dependants": 1}, other_income=60_000,
                on_medical_dep1_expenses=30_000, on_medical_dep2_expenses=1_000)
        self.assertEqual(v["on_medical_other_dependants"], 15_846 + 1_000)


class DividendTaxCreditTest(unittest.TestCase):
    def test_eligible_and_other(self):
        v = run({"investment_income": True}, taxable_dividends=13_800, taxable_dividends_other=2_300)
        self.assertEqual(v["on_dividend_tax_credit"], round(11_500 * 0.10 + 2_300 * 0.029863, 2))
        # Line 12010 is already included in line 12000.
        self.assertEqual(v["total_income"], 13_800)

    def test_reduces_ontario_tax(self):
        without = run(other_income=80_000)["ontario_tax"]
        v = run(other_income=70_000, taxable_dividends=10_000)
        self.assertLess(v["ontario_tax"], without)


if __name__ == "__main__":
    unittest.main()
