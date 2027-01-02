import unittest

import forms.t1 as t1
import forms.t1_federal_tax as fed
import forms.schedule_5 as s5
import forms.t1_federal_ws as ws
from cells import CellSet
from tax_data import load


def t1_set(**inputs):
    cs = CellSet()
    # Line 23500 comes from the Federal Worksheet, which reads lines of Step 5.
    for f in (t1, s5, ws, fed):
        cs.add_form(f.FORM_ID, f.cells(load(2026), {}))
    unknown = set(inputs) - set(cs.cells)
    assert not unknown, unknown
    not_inputs = [n for n in inputs if not cs.cells[n].is_input]
    assert not not_inputs, "calculated, not entered: %s" % not_inputs
    cs.inputs = inputs
    cs.compute(*t1.RESULTS)
    return cs


class T1Test(unittest.TestCase):
    def test_all_cells_evaluate_with_no_input(self):
        cs = t1_set()
        self.assertEqual(cs.values["taxable_income"], 0)
        for name in cs.cells:
            cs.value(name)
        self.assertEqual(cs.values["social_benefits_repayment"], 0)

    def test_employee(self):
        cs = t1_set(employment_income=70_000, interest_income=500,
                    rpp_deduction=3_000, union_dues=800, rrsp_deduction=5_000)
        self.assertEqual(cs.values["total_income"], 70_500)
        self.assertEqual(cs.values["net_income_deductions"], 8_800)
        self.assertEqual(cs.values["net_income"], 61_700)
        self.assertEqual(cs.values["taxable_income"], 61_700)

    def test_self_employment_and_other_payments(self):
        cs = t1_set(net_business_income=20_000, net_farming_income=-5_000,
                    workers_compensation=4_000, social_assistance=1_000)
        self.assertEqual(cs.values["net_self_employment_income"], 15_000)
        self.assertEqual(cs.values["other_payments"], 5_000)
        self.assertEqual(cs.values["total_income"], 20_000)
        # Line 25000 takes line 14700 when there are no net federal supplements.
        self.assertEqual(cs.values["other_payments_deduction"], 5_000)
        self.assertEqual(cs.values["taxable_income"], 15_000)

    def test_line_25000_with_net_federal_supplements(self):
        cs = t1_set(oas_pension=8_000, net_federal_supplements=2_000,
                    other_payments_deduction_worksheet=1_500)
        self.assertEqual(cs.values["other_payments_deduction"], 1_500)
        self.assertEqual(cs.values["taxable_income"], 10_000 - 1_500)

    def test_losses_floor_at_zero(self):
        cs = t1_set(net_business_income=-10_000, employment_income=2_000)
        self.assertEqual(cs.values["net_income_before_adjustments"], -8_000)
        self.assertEqual(cs.values["net_income"], 0)
        cs = t1_set(employment_income=10_000, non_capital_losses=15_000)
        self.assertEqual(cs.values["taxable_income"], 0)

    def test_social_benefits_repayment(self):
        cs = t1_set(employment_income=100_000, ei_benefits=5_000,
                    ei_benefits_repayment=1_500)
        self.assertEqual(cs.values["net_income"], 103_500)

    def test_every_input_has_a_line_or_note(self):
        for c in t1.cells(load(2026)):
            if c.is_input:
                self.assertTrue(c.line or "Line" in c.text, c.name)

    def test_inputs_hidden_by_interview(self):
        cells = {c.name: c for c in t1.cells(load(2026))}
        employee = {"employed": True}
        self.assertTrue(cells["employment_income"].situation(employee))
        self.assertFalse(cells["net_business_income"].situation(employee))
        self.assertTrue(cells["net_business_income"].situation({"self_employed": True}))


if __name__ == "__main__":
    unittest.main()
