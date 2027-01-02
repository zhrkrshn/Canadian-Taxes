import unittest

import forms.t1 as t1
import forms.t1_federal_tax as fed
import forms.schedule_5 as s5
import forms.t1_federal_ws as ws
import forms.t1_refund as step6
from cells import CellSet
from tax_data import load

Y = load(2026)


def run(situation=None, **inputs):
    situation = situation or {"birth_year": 1990, "province": "NS"}
    cs = CellSet()
    cs.situation = situation
    for f in (t1, s5, ws, fed, step6):
        cs.add_form(f.FORM_ID, f.cells(Y, situation))
    unknown = set(inputs) - set(cs.cells)
    assert not unknown, unknown
    not_inputs = [n for n in inputs if not cs.cells[n].is_input]
    assert not not_inputs, "calculated, not entered: %s" % not_inputs
    cs.inputs = inputs
    cs.compute(*step6.RESULTS)
    return cs


class Step6Test(unittest.TestCase):
    def test_refund_when_too_much_tax_withheld(self):
        v = run(other_income=60_000, income_tax_deducted=7_000).values
        # Net federal tax is $6,192.73 (Finance worked example, unrounded).
        self.assertAlmostEqual(v["net_federal_tax"], 6_192.73, places=2)
        self.assertAlmostEqual(v["refund"], 807.27, places=2)
        self.assertEqual(v["balance_owing"], 0)

    def test_balance_owing(self):
        v = run(other_income=60_000, income_tax_deducted=5_000, provincial_tax_entered=2_000).values
        self.assertAlmostEqual(v["total_payable"], 8_192.73, places=2)
        self.assertAlmostEqual(v["balance_owing"], 3_192.73, places=2)
        self.assertEqual(v["refund"], 0)

    def test_nothing_owed_nothing_paid(self):
        v = run().values
        self.assertEqual((v["refund"], v["balance_owing"]), (0, 0))

    def test_social_benefits_repayment_carried_to_42200(self):
        v = run(other_income=90_000, ei_benefits=5_000, ei_benefits_repayment=1_500).values
        self.assertEqual(v["social_benefits_repayment_payable"], 1_500)

    def test_refundable_credits_can_create_refund(self):
        v = run(canada_workers_benefit=800, educator_supplies=1_500).values
        self.assertEqual(v["educator_supply_credit"], 250)
        self.assertEqual(v["refund"], 1_050)

    def test_quebec_hides_provincial_tax_and_shows_abatement(self):
        cs = run({"birth_year": 1990, "province": "QC"})
        self.assertFalse(cs.cells["provincial_tax_entered"].situation(cs.situation))
        self.assertTrue(cs.cells["quebec_abatement"].situation(cs.situation))
        cs = run()
        self.assertTrue(cs.cells["provincial_tax_entered"].situation(cs.situation))
        self.assertFalse(cs.cells["quebec_abatement"].situation(cs.situation))


if __name__ == "__main__":
    unittest.main()
