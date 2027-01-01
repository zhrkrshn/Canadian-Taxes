import unittest

from tax_data import load
from tax_data.brackets import bracket_tax, check_brackets, marginal_rate

Y = load(2026)
B = Y.FEDERAL_BRACKETS


class Federal2026Test(unittest.TestCase):
    def test_table_matches_cra(self):
        # CRA "Current year tax rates and income brackets (2026)".
        self.assertEqual(B, [(0, 0.14), (58523, 0.205), (117045, 0.26),
                             (181440, 0.29), (258482, 0.33)])
        check_brackets(B)

    def test_zero_and_negative(self):
        self.assertEqual(bracket_tax(0, B), 0)
        self.assertEqual(bracket_tax(-100, B), 0)

    def test_first_bracket(self):
        self.assertEqual(bracket_tax(50_000, B), 7_000.00)
        self.assertEqual(bracket_tax(58_523, B), 8_193.22)

    def test_bracket_tops(self):
        # Tax at the top of each bracket, worked by hand from the CRA table.
        top1 = 58_523 * 0.14                          # 8,193.22
        top2 = top1 + (117_045 - 58_523) * 0.205      # +11,997.01
        top3 = top2 + (181_440 - 117_045) * 0.26      # +16,742.70
        top4 = top3 + (258_482 - 181_440) * 0.29      # +22,342.18
        self.assertAlmostEqual(bracket_tax(117_045, B), round(top2, 2))
        self.assertAlmostEqual(bracket_tax(181_440, B), round(top3, 2))
        self.assertAlmostEqual(bracket_tax(258_482, B), round(top4, 2))
        self.assertAlmostEqual(bracket_tax(300_000, B),
                               round(top4 + (300_000 - 258_482) * 0.33, 2))

    def test_worked_example(self):
        # $100,000: 58,523 x 14% + 41,477 x 20.5% = 8,193.22 + 8,502.785
        self.assertEqual(bracket_tax(100_000, B), 16_696.01)

    def test_marginal_rate(self):
        self.assertEqual(marginal_rate(10_000, B), 0.14)
        self.assertEqual(marginal_rate(58_523.01, B), 0.205)
        self.assertEqual(marginal_rate(1_000_000, B), 0.33)

    def test_bad_brackets(self):
        with self.assertRaises(ValueError):
            bracket_tax(1, [(100, 0.1)])
        with self.assertRaises(ValueError):
            bracket_tax(1, [(0, 0.1), (0, 0.2)])


if __name__ == "__main__":
    unittest.main()
