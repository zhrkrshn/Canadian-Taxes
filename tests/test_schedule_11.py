import unittest

from tests.test_refund import run as run_step6

STUDENT = {"birth_year": 2004, "tuition": True, "province": "NS"}


def run(situation=None, **inputs):
    cs = run_step6({**STUDENT, **(situation or {})}, **inputs)
    for name in cs.cells:
        cs.value(name)
    return cs.values


class Schedule11Test(unittest.TestCase):
    def test_no_tax_to_reduce(self):
        v = run(other_income=8_000, tuition_fees_canada=10_000)
        self.assertEqual(v["tuition_amount"], 0)
        self.assertEqual(v["tuition_transferable"], 5_000)
        self.assertEqual(v["tuition_carryforward"], 10_000)

    def test_all_claimed(self):
        v = run(other_income=40_000, tuition_fees_canada=6_000)
        self.assertEqual(v["tuition_tax_room"], 40_000 - 16_452)
        self.assertEqual(v["tuition_amount"], 6_000)
        self.assertEqual(v["tuition_carryforward"], 0)

    def test_prior_years_claimed_first(self):
        v = run({"other_items": True}, other_income=20_000, tuition_unused_prior=3_000,
                tuition_fees_canada=6_000, tuition_transferred_out=4_000)
        # Room 20,000 - 16,452 = 3,548: 3,000 from earlier years, 548 from 2026.
        self.assertEqual(v["tuition_prior_claimed"], 3_000)
        self.assertEqual(v["tuition_current_claimed"], 548)
        self.assertEqual(v["tuition_amount"], 3_548)
        self.assertEqual(v["net_federal_tax"], 0)
        self.assertEqual(v["tuition_transferable"], 5_000 - 548)
        self.assertEqual(v["tuition_carryforward"], 9_000 - 3_548 - 4_000)

    def test_above_first_bracket_uses_tax(self):
        v = run(other_income=100_000, tuition_fees_canada=8_000)
        tax = round(58_523 * 0.14 + 41_477 * 0.205, 2)
        self.assertEqual(v["tuition_tax_room"], round(round(tax / 0.14, 2) - 16_452, 2))
        self.assertEqual(v["tuition_amount"], 8_000)

    def test_canada_training_credit(self):
        v = run(other_income=40_000, tuition_fees_canada=4_000, ctc_limit=1_500)
        self.assertEqual(v["canada_training_credit"], 1_500)
        self.assertEqual(v["tuition_amount"], 2_500)
        v = run(other_income=40_000, tuition_fees_canada=2_000, ctc_limit=1_500)
        self.assertEqual(v["canada_training_credit"], 1_000)


if __name__ == "__main__":
    unittest.main()
