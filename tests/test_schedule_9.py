import unittest

from tests.helper import Y
from tests.test_federal_tax import run

DON = {"birth_year": 1990, "donations": True}


class DataTest(unittest.TestCase):
    def test_rates(self):
        # 2026: the first $200 at the lowest rate, 14%; the top bracket starts at $258,482.
        self.assertEqual((Y.DONATION_RATE_FIRST_200, Y.DONATION_RATE_OVER_200, Y.DONATION_RATE_TOP),
                         (0.14, 0.29, 0.33))
        self.assertEqual(Y.DONATION_TOP_THRESHOLD, 258_482)


class Schedule9Test(unittest.TestCase):
    def test_basic(self):
        v = run(DON, other_income=80_000, donations_charities=1_200)
        self.assertEqual(v["donations_credit"], 200 * 0.14 + 1_000 * 0.29)
        self.assertEqual(v["non_refundable_credits"], round(v["credit_amounts_at_rate"] + 318, 2))

    def test_under_200(self):
        self.assertEqual(run(DON, other_income=80_000, donations_charities=150)["donations_credit"], 21)

    def test_carried_forward_added(self):
        v = run(DON, other_income=80_000, donations_charities=700, donations_carried_forward=500)
        self.assertEqual(v["donations_claimed"], 1_200)

    def test_limited_to_75_percent_of_net_income(self):
        v = run(DON, other_income=10_000, donations_charities=9_000)
        self.assertEqual(v["donations_claimed"], 7_500)
        self.assertEqual(v["donations_credit"], round(28 + 7_300 * 0.29, 2))

    def test_gifts_of_capital_property_raise_the_limit(self):
        v = run({**DON, "other_items": True}, other_income=10_000,
                donations_charities=9_000, gifts_capital_property=4_000)
        self.assertEqual(v["donations_limit"], 8_500)

    def test_top_rate(self):
        v = run(DON, other_income=300_000, donations_charities=50_000)
        top = 300_000 - 258_482
        self.assertEqual(v["donations_at_top_rate"], top)
        self.assertEqual(v["donations_credit"],
                         round(28 + round(top * 0.33, 2) + round((49_800 - top) * 0.29, 2), 2))

    def test_no_donations(self):
        self.assertEqual(run(other_income=80_000)["donations_credit"], 0)


if __name__ == "__main__":
    unittest.main()
