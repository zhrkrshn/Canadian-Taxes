import unittest

import forms.schedule_8 as s8
from tests.helper import Y
from tests.test_refund import run as run_step6


def run(situation, **inputs):
    return run_step6({"province": "NS", **situation}, **inputs).values

EMP = {"birth_year": 1990, "employed": True}


class DataTest(unittest.TestCase):
    def test_t4127_figures(self):
        # T4127 (January 2026), chapter 8 tables.
        self.assertEqual((Y.CPP_YMPE, Y.CPP_YAMPE, Y.CPP_BASIC_EXEMPTION), (74_600, 85_000, 3_500))
        self.assertEqual(s8._max(Y.CPP_BASE_RATE, Y), 3_519.45)
        self.assertEqual(s8._max(Y.CPP_FIRST_ADDITIONAL_RATE, Y), 711)
        self.assertEqual(round(Y.EI_MAX_INSURABLE_EARNINGS * Y.EI_RATE, 2), 1_123.07)
        self.assertEqual(s8.base_share(Y), 0.831933)   # 83.1933% on Schedule 8

    def test_part_2_proration(self):
        self.assertEqual(s8.part_2(12, Y), {"B": 74_600, "C": 10_400, "D": 85_000, "E": 3_500})
        self.assertEqual(s8.part_2(6, Y)["E"], 1_750)


class EmploymentTest(unittest.TestCase):
    def test_two_employers_overpayment(self):
        # Each of two employers deducted on $50,000: 2 x 46,500 x 5.95%.
        r = s8.schedule_8(Y, 12, 100_000, 5_533.50, 0, 0)
        # Required: 3,519.45 base, 711 first additional, 416 second additional.
        self.assertEqual(r["30800"], 3_519.45)
        self.assertEqual(r["22215"], 711 + 416)
        self.assertEqual(r["44800"], round(5_533.50 - 3_519.45 - 711 - 416, 2))

    def test_second_additional(self):
        r = s8.schedule_8(Y, 12, 80_000, 4_230.45, 216, 0)
        # 5,400 over $74,600 at 4%.
        self.assertEqual(r, {"30800": 3_519.45, "22215": 711 + 216, "44800": 0,
                             "31000": 0, "22200": 0, "42100": 0})

    def test_under_18_all_year_gets_contributions_back(self):
        v = run({"birth_year": 2010, "employed": True}, employment_income=10_000,
                cpp_pensionable_earnings=10_000, cpp_contributions_box16=386.75)
        self.assertEqual(v["cpp_overpayment"], 386.75)
        self.assertEqual(v["cpp_employment"], 0)

    def test_months_excluded(self):
        v = run({**EMP, "other_items": True}, employment_income=30_000,
                cpp_pensionable_earnings=30_000, cpp_contributions_box16=1_576.75,
                cpp_months_excluded=6)
        # Exemption halves to 1,750; required 28,250 x 5.95% = 1,680.88, more
        # than was deducted, so nothing is refunded.
        self.assertEqual(v["cpp_overpayment"], 0)
        self.assertEqual(v["cpp_employment"], round(1_576.75 * s8.base_share(Y), 2))


class SelfEmploymentTest(unittest.TestCase):
    def test_maximum(self):
        r = s8.schedule_8(Y, 12, 0, 0, 0, 200_000)
        self.assertEqual(r["42100"], round(7_038.90 + 1_422 + 832, 2))
        self.assertEqual(r["31000"], 3_519.45)
        self.assertEqual(r["22200"], round(3_519.45 + 1_422 + 832, 2))

    def test_loss_pays_nothing(self):
        self.assertEqual(s8.schedule_8(Y, 12, 0, 0, 0, -5_000)["42100"], 0)

    def test_with_employment(self):
        # $50,000 of employment with CPP deducted, and $30,000 of business income.
        # Room left for base and first additional: 71,100 - 46,500 = 24,600;
        # earnings above $74,600: 5,400, all from the business.
        r = s8.schedule_8(Y, 12, 50_000, 2_766.75, 0, 30_000)
        self.assertEqual(r["30800"], round(46_500 * 0.0495, 2))
        self.assertEqual(r["22215"], 465)
        self.assertAlmostEqual(r["42100"], 24_600 * 0.119 + 5_400 * 0.08, delta=0.01)
        self.assertEqual(r["31000"], round(24_600 * 0.0495, 2))
        self.assertAlmostEqual(r["22200"], 24_600 * (0.0495 + 0.02) + 5_400 * 0.08, delta=0.01)

    def test_flows_to_return(self):
        v = run({"birth_year": 1990, "self_employed": True}, net_business_income=40_000)
        self.assertEqual(v["cpp_payable_self_employment"], round(36_500 * 0.119, 2))
        self.assertEqual(v["net_income"], round(40_000 - v["cpp_self_employment_deduction"], 2))


class EITest(unittest.TestCase):
    def test_two_employers(self):
        self.assertEqual(s8.t2204(Y, 100_000, 1_630), {"45000": 506.93, "31200": 1_123.07})

    def test_earnings_of_2000_or_less_refunded(self):
        self.assertEqual(s8.t2204(Y, 1_900, 31), {"45000": 31, "31200": 0})

    def test_no_overpayment(self):
        self.assertEqual(s8.t2204(Y, 40_000, 652), {"45000": 0, "31200": 652})

    def test_one_dollar_or_less_not_refunded(self):
        self.assertEqual(s8.t2204(Y, 40_000, 653)["45000"], 0)

    def test_flows_to_refund(self):
        v = run(EMP, employment_income=100_000, ei_insurable_earnings=100_000,
                ei_premiums_deducted=1_630)
        self.assertEqual(v["ei_overpayment"], 506.93)


if __name__ == "__main__":
    unittest.main()
