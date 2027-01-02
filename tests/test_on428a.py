import unittest

from tests.test_on428 import O, run


class LiftDataTest(unittest.TestCase):
    def test_figures_match_fall_statement(self):
        # Ontario 2026 Fall Statement: 5.05% of employment income, maximum $875,
        # reduced by 5% of adjusted net income over $32,500 or family over $65,000.
        self.assertEqual((O.LIFT_RATE, O.LIFT_MAX), (0.0505, 875))
        self.assertEqual((O.LIFT_INDIVIDUAL_THRESHOLD, O.LIFT_FAMILY_THRESHOLD), (32_500, 65_000))
        self.assertEqual(O.LIFT_REDUCTION_RATE, 0.05)


class LiftTest(unittest.TestCase):
    def test_low_employment_income(self):
        self.assertEqual(run(employment_income=10_000)["lift_credit"], 505)

    def test_maximum(self):
        self.assertEqual(run(employment_income=20_000)["lift_credit"], 875)

    def test_reduced_above_individual_threshold(self):
        # 875 - 5% x (40,000 - 32,500)
        self.assertEqual(run(employment_income=40_000)["lift_credit"], 500)

    def test_gone_at_higher_income(self):
        self.assertEqual(run(employment_income=50_000)["lift_credit"], 0)

    def test_no_employment_income_no_credit(self):
        self.assertEqual(run(other_income=15_000)["lift_credit"], 0)

    def test_family_threshold(self):
        # Adjusted family net income 30,000 + 40,000 = 70,000: 5% x 5,000 = 250.
        v = run({"has_spouse": True}, employment_income=30_000, spouse_net_income=40_000)
        self.assertEqual(v["lift_income_over_threshold"], 5_000)
        self.assertEqual(v["lift_credit"], 625)

    def test_greater_of_individual_and_family(self):
        # Individual 40,000 - 32,500 = 7,500; family 40,000 + 10,000 - 65,000 < 0.
        v = run({"has_spouse": True}, employment_income=40_000, spouse_net_income=10_000)
        self.assertEqual(v["lift_credit"], 500)

    def test_deductions_lower_adjusted_net_income(self):
        v = run(employment_income=40_000, rrsp_deduction=7_500)
        self.assertEqual(v["lift_adjusted_net_income"], 32_500)
        self.assertEqual(v["lift_credit"], 875)

    def test_credit_cannot_exceed_ontario_tax(self):
        v = run(employment_income=17_000)
        self.assertEqual(v["ontario_tax"], 0)


if __name__ == "__main__":
    unittest.main()
