import unittest

from tests.helper import Y, build


def run(situation, **inputs):
    cs = build(situation, inputs, provincial=False)
    cs.compute("net_federal_tax", "net_capital_loss_for_year")
    return cs.values

CG = {"birth_year": 1990, "capital_gains": True}


class Schedule3Test(unittest.TestCase):
    def test_inclusion_rate(self):
        self.assertEqual(Y.CAPITAL_GAINS_INCLUSION_RATE, 0.5)

    def test_gains_and_losses_net(self):
        v = run(CG, cg_shares=10_000, cg_crypto=-4_000, cg_t3_slips=1_000)
        self.assertEqual(v["taxable_capital_gains"], 3_500)
        self.assertEqual(v["total_income"], 3_500)

    def test_net_capital_loss_not_reported(self):
        v = run(CG, cg_shares=-6_000, other_income=50_000)
        self.assertEqual(v["taxable_capital_gains"], 0)
        self.assertEqual(v["net_capital_loss_for_year"], 3_000)
        self.assertEqual(v["total_income"], 50_000)

    def test_personal_use_losses_ignored(self):
        v = run({**CG, "other_items": True}, cg_shares=2_000, cg_personal_use=-5_000)
        self.assertEqual(v["taxable_capital_gains"], 1_000)

    def test_full_inclusion_partnership_gains(self):
        v = run({**CG, "other_items": True}, cg_shares=2_000, cg_partnership_full_inclusion=500)
        self.assertEqual(v["taxable_capital_gains"], 1_500)


if __name__ == "__main__":
    unittest.main()
