import unittest

from tax_data import load
from tax_data.brackets import bracket_tax
from tax_data.credits import (age_amount, basic_personal_amount, credit_value,
                              medical_expense_floor)

Y = load(2026)


class AmountsTest(unittest.TestCase):
    def test_amounts_match_cra_indexation_table(self):
        self.assertEqual(Y.NON_REFUNDABLE_CREDIT_RATE, 0.14)
        self.assertEqual((Y.BPA_BASE, Y.BPA_SUPPLEMENT, Y.BPA_MAX),
                         (14_829, 1_623, 16_452))
        self.assertEqual(Y.BPA_BASE + Y.BPA_SUPPLEMENT, Y.BPA_MAX)
        self.assertEqual((Y.BPA_PHASE_OUT_START, Y.BPA_PHASE_OUT_END),
                         (181_440, 258_482))
        self.assertEqual((Y.AGE_AMOUNT, Y.AGE_AMOUNT_THRESHOLD), (9_208, 46_432))
        self.assertEqual(Y.CANADA_EMPLOYMENT_AMOUNT, 1_501)
        self.assertEqual(Y.DISABILITY_AMOUNT, 10_341)
        self.assertEqual(Y.MEDICAL_EXPENSE_NET_INCOME_CEILING, 2_890)

    def test_caregiver_enhanced_amounts_add_up(self):
        # [I] lists the spouse amount with the caregiver amount as 17,569 and
        # 19,192: the basic amounts plus the caregiver amount.
        self.assertEqual(Y.BPA_BASE + Y.CAREGIVER_AMOUNT_CHILD, 17_569)
        self.assertEqual(Y.BPA_MAX + Y.CAREGIVER_AMOUNT_CHILD, 19_192)


class BasicPersonalAmountTest(unittest.TestCase):
    def test_full_amount_up_to_29_percent_bracket(self):
        self.assertEqual(basic_personal_amount(0, Y), 16_452)
        self.assertEqual(basic_personal_amount(181_440, Y), 16_452)

    def test_minimum_from_33_percent_bracket(self):
        self.assertEqual(basic_personal_amount(258_482, Y), 14_829)
        self.assertEqual(basic_personal_amount(1_000_000, Y), 14_829)

    def test_phase_out_midpoint(self):
        mid = (181_440 + 258_482) / 2
        self.assertEqual(basic_personal_amount(mid, Y), 14_829 + 1_623 / 2)

    def test_phase_out_is_monotonic(self):
        values = [basic_personal_amount(i, Y) for i in range(180_000, 260_000, 500)]
        self.assertEqual(values, sorted(values, reverse=True))


class AgeAmountTest(unittest.TestCase):
    def test_full_amount_at_threshold(self):
        self.assertEqual(age_amount(46_432, Y), 9_208)

    def test_reduced_by_15_percent(self):
        self.assertEqual(age_amount(50_000, Y), round(9_208 - 3_568 * 0.15, 2))

    def test_zero_at_high_income(self):
        self.assertEqual(age_amount(46_432 + 9_208 / 0.15 + 1, Y), 0)


class OtherTest(unittest.TestCase):
    def test_medical_floor(self):
        self.assertEqual(medical_expense_floor(50_000, Y), 1_500)
        self.assertEqual(medical_expense_floor(200_000, Y), 2_890)
        self.assertEqual(medical_expense_floor(-10, Y), 0)

    def test_finance_worked_example(self):
        # [F] Table 3: $60,000 of income, claiming only the basic personal amount.
        # Tax on income $8,496, credit $2,303, tax owing $6,193 (rounded to dollars).
        tax = bracket_tax(60_000, Y.FEDERAL_BRACKETS)
        credit = credit_value(basic_personal_amount(60_000, Y), Y)
        self.assertEqual(round(tax), 8_496)
        self.assertEqual(round(credit), 2_303)
        self.assertEqual(round(tax - credit), 6_193)


if __name__ == "__main__":
    unittest.main()
