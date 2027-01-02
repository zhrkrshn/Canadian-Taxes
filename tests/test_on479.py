import unittest

import forms.on479 as on479
from tests.test_on428 import O, run


class FunctionsTest(unittest.TestCase):
    def test_care_rate_table(self):
        # Schedule ON479-A table and the ontario.ca example ($45,500 -> 55%).
        cases = [(0, 0.75), (20_000, 0.75), (20_001, 0.73), (22_500, 0.73), (40_000, 0.59),
                 (45_500, 0.55), (60_000, 0.51), (63_600, 0.49), (146_401, 0.01),
                 (150_000, 0.01), (150_001, 0)]
        for income, rate in cases:
            self.assertEqual(on479.care_rate(income, O), rate, income)

    def test_political_credit(self):
        self.assertEqual(on479.political_credit(400, O), 300)
        self.assertEqual(on479.political_credit(1_000, O), round(509.42 * 0.75 + (1_000 - 509.42) * 0.5, 2))
        # The tiers reach the published maximum at $3,863.33, give or take a cent of rounding.
        self.assertAlmostEqual(on479.political_credit(3_863.33, O), 1_698.08, delta=0.011)
        self.assertEqual(on479.political_credit(10_000, O), 1_698.08)


class OntarioCreditsTest(unittest.TestCase):
    def test_care_credit(self):
        v = run({"child_care_expenses": True}, employment_income=30_000, child_care_expenses=5_000,
                care_supporting_adjusted_income=15_000)
        # Family adjusted income 30,000 + 15,000 = 45,000: 57%.
        self.assertEqual(v["care_rate"], 0.57)
        self.assertEqual(v["care_credit"], 2_850)
        self.assertEqual(v["provincial_credits"], 2_850)

    def test_seniors_care_at_home(self):
        # ontario.ca example: single senior, net income $35,000, claimable expenses $3,000 -> $750.
        v = run({"birth_year": 1950, "medical_expenses": True}, other_income=35_000, medical_expenses=4_050)
        self.assertEqual(v["on_allowable_medical"], 3_000)
        self.assertEqual(v["seniors_care_credit"], 750)

    def test_seniors_care_reduced_by_family_income(self):
        v = run({"birth_year": 1950, "medical_expenses": True}, other_income=45_000, medical_expenses=4_000)
        allowable = 4_000 - 45_000 * 0.03
        self.assertEqual(v["seniors_care_credit"], round(allowable * 0.25 - 10_000 * 0.05, 2))

    def test_seniors_care_not_under_70(self):
        v = run({"birth_year": 1960, "medical_expenses": True}, other_income=30_000, medical_expenses=4_000)
        self.assertEqual(v["seniors_care_credit"], 0)

    def test_seniors_transit(self):
        v = run({"birth_year": 1960}, other_income=30_000, seniors_transit_expenses=4_000)
        self.assertEqual(v["seniors_transit_credit"], 450)

    def test_fertility(self):
        v = run({"medical_expenses": True, "other_items": True}, other_income=30_000, fertility_expenses=8_000)
        self.assertEqual(v["fertility_credit"], 2_000)

    def test_political_contributions(self):
        v = run({"donations": True}, other_income=30_000, on_political_contributions=400)
        self.assertEqual(v["ontario_credits"], 300)
        self.assertEqual(v["provincial_credits"], 300)


if __name__ == "__main__":
    unittest.main()
