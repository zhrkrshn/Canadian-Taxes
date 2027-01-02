import unittest

from tests.helper import Y
from tests.test_refund import run as run_step6

WORKER = {"birth_year": 1990, "employed": True, "province": "NS"}


def run(situation=None, **inputs):
    cs = run_step6({**WORKER, **(situation or {})}, **inputs)
    cs.compute("acwb")
    return cs.values


class DataTest(unittest.TestCase):
    def test_indexation_table(self):
        self.assertEqual((Y.CWB_MAX_SINGLE, Y.CWB_MAX_FAMILY), (1_665, 2_869))
        self.assertEqual((Y.CWB_THRESHOLD_SINGLE, Y.CWB_THRESHOLD_FAMILY), (27_392, 31_251))
        self.assertEqual((Y.CWB_DISABILITY_MAX, Y.CWB_SECONDARY_EARNER_EXEMPTION), (860, 16_714))


class CWBTest(unittest.TestCase):
    def test_phase_in(self):
        self.assertEqual(run(employment_income=5_000)["canada_workers_benefit"], 540)

    def test_maximum(self):
        self.assertEqual(run(employment_income=10_000)["canada_workers_benefit"], 1_665)

    def test_phase_out(self):
        v = run(employment_income=35_000)
        self.assertEqual(v["canada_workers_benefit"], round(1_665 - (35_000 - 27_392) * 0.15, 2))

    def test_fully_phased_out(self):
        self.assertEqual(run(employment_income=50_000)["canada_workers_benefit"], 0)

    def test_eligible_dependant(self):
        v = run({"dependants": 1}, employment_income=30_000, cwb_eligible_dependant=1)
        self.assertEqual(v["canada_workers_benefit"], 2_869)

    def test_spouse_with_secondary_earner_exemption(self):
        v = run({"has_spouse": True}, employment_income=30_000,
                spouse_working_income=10_000, spouse_net_income=10_000)
        self.assertEqual(v["cwb_secondary_earner_exemption"], 10_000)
        self.assertEqual(v["cwb_adjusted_family_net_income"], 30_000)
        self.assertEqual(v["canada_workers_benefit"], 2_869)

    def test_under_19_living_alone(self):
        self.assertEqual(run({"birth_year": 2010}, employment_income=8_000)["canada_workers_benefit"], 0)

    def test_disability_supplement(self):
        v = run({"other_items": True}, employment_income=20_000, disability_tax_credit_approved=1)
        self.assertEqual(v["cwb_disability_supplement"], 860)
        self.assertEqual(v["canada_workers_benefit"], 1_665 + 860)

    def test_not_eligible(self):
        v = run({"other_items": True}, employment_income=10_000, cwb_not_eligible=1)
        self.assertEqual(v["canada_workers_benefit"], 0)

    def test_advance_payments_added_to_tax(self):
        v = run(employment_income=10_000, acwb_paid=500)
        self.assertEqual(v["acwb"], 500)
        self.assertEqual(v["net_federal_tax"], 500)


if __name__ == "__main__":
    unittest.main()
