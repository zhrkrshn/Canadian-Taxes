import unittest

import forms.schedule_5 as s5
from tests.test_federal_tax import Y, run

SPOUSE = {"has_spouse": True}
DEP = {"dependants": 1}


class DataTest(unittest.TestCase):
    def test_caregiver_base(self):
        # CRA indexation table: $8,773 maximum, reduced above $20,601. The same
        # rule gives the 2025 schedule's base amount of $28,798 from 2025 figures.
        self.assertEqual(s5.caregiver_base(Y), 29_374)
        self.assertEqual(20_197 + 8_601, 28_798)


class SpouseAmountTest(unittest.TestCase):
    def test_reduced_by_spouse_income(self):
        v = run(SPOUSE, other_income=60_000, spouse_net_income=5_000)
        self.assertEqual(v["spouse_amount"], 16_452 - 5_000)

    def test_matches_cra_maximums(self):
        # CRA indexation table, 2026: spouse amount $16,452 / $14,829, or
        # $19,192 / $17,569 with the caregiver amount.
        self.assertEqual(run(SPOUSE, other_income=60_000)["spouse_amount"], 16_452)
        self.assertEqual(run(SPOUSE, other_income=300_000)["spouse_amount"], 14_829)
        self.assertEqual(run(SPOUSE, other_income=60_000, spouse_infirm=1)["spouse_amount"], 19_192)
        self.assertEqual(run(SPOUSE, other_income=300_000, spouse_infirm=1)["spouse_amount"], 17_569)

    def test_no_spouse(self):
        self.assertEqual(run(other_income=60_000, spouse_net_income=0)["spouse_amount"], 0)


class EligibleDependantTest(unittest.TestCase):
    def test_amount(self):
        v = run(DEP, other_income=60_000, claims_eligible_dependant=1, eligible_dependant_net_income=3_000)
        self.assertEqual(v["eligible_dependant_amount"], 13_452)

    def test_infirm(self):
        v = run(DEP, other_income=60_000, claims_eligible_dependant=1, eligible_dependant_infirm=1)
        self.assertEqual(v["eligible_dependant_amount"], 19_192)

    def test_not_claimed(self):
        v = run(DEP, other_income=60_000, eligible_dependant_net_income=3_000)
        self.assertEqual(v["eligible_dependant_amount"], 0)


class Line30425Test(unittest.TestCase):
    def test_low_income_spouse_gets_it_all_through_30300(self):
        v = run(SPOUSE, other_income=60_000, spouse_infirm=1, spouse_net_income=5_000)
        self.assertEqual(v["spouse_amount"], 14_192)
        self.assertEqual(v["caregiver_spouse_or_dependant"], 0)

    def test_middle_income_spouse(self):
        v = run(SPOUSE, other_income=60_000, spouse_infirm=1, spouse_net_income=15_000)
        self.assertEqual(v["spouse_amount"], 4_192)
        self.assertEqual(v["caregiver_spouse_or_dependant"], 8_773 - 4_192)

    def test_higher_income_spouse(self):
        v = run(SPOUSE, other_income=60_000, spouse_infirm=1, spouse_net_income=25_000)
        self.assertEqual(v["spouse_amount"], 0)
        self.assertEqual(v["caregiver_spouse_or_dependant"], 29_374 - 25_000)

    def test_eligible_dependant(self):
        v = run(DEP, other_income=60_000, claims_eligible_dependant=1,
                eligible_dependant_infirm=1, eligible_dependant_net_income=22_000)
        self.assertEqual(v["caregiver_spouse_or_dependant"], 29_374 - 22_000)


class Line30450Test(unittest.TestCase):
    def test_dependants(self):
        v = run(DEP, other_income=60_000, caregiver_other_count=2,
                caregiver_other_dep1_net_income=10_000, caregiver_other_dep2_net_income=25_000,
                caregiver_other_dep3_net_income=0)
        self.assertEqual(v["caregiver_other_infirm"], 8_773 + 4_374)

    def test_counts_in_credits(self):
        v = run(DEP, other_income=60_000, caregiver_other_count=1)
        self.assertEqual(v["total_credit_amounts"], 16_452 + 8_773)


if __name__ == "__main__":
    unittest.main()
