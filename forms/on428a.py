"""Schedule ON428-A, Low-income Individuals and Families Tax (LIFT) Credit.

The result goes to line 62140 of Form ON428. Layout and line numbers follow the
2025 schedule (5006-A); the 2026 figures are in tax_data/y2026_on.py. See
docs/SOURCES.md.
"""

from cells import Cell
from forms.t1 import _inp
from tax_data import load_province

FORM_ID = "on428a"
TITLE = "Schedule ON428-A: LIFT credit"
ORDER = 24
RESULTS = ["lift_credit"]


def applies(situation):
    return situation.get("province") == "ON"


def _spouse_other(s):
    return bool(s.get("has_spouse")) and bool(s.get("other_items"))


def cells(data, situation=None):
    o = load_province(data.YEAR, "ON")
    has_spouse = bool((situation or {}).get("has_spouse"))
    out = [
        Cell("lift_employment_income", "", "Lines 10100 plus 10400 of your return (line 3)",
             lambda cv: cv("employment_income") + cv("other_employment_income"), flags="o"),
        Cell("lift_maximum", "", "Line 3 multiplied by %g%% (maximum $%d) (line 5)"
             % (o.LIFT_RATE * 100, o.LIFT_MAX),
             lambda cv: round(min(o.LIFT_MAX, max(0, cv("lift_employment_income")) * o.LIFT_RATE), 2),
             flags="o"),
        _inp("rdsp_repayment", "", "Registered disability savings plan (RDSP) income repayment included on line 23200 of your return", "other_items"),
        # Line 6 is net income as it would be if line 23600 could be negative.
        Cell("lift_adjusted_net_income", "", "Your adjusted net income (line 13)",
             lambda cv: round(max(0, cv("net_income_before_adjustments") - cv("social_benefits_repayment")
                                  + cv("uccb_repayment") + cv("rdsp_repayment")
                                  - cv("uccb") - cv("rdsp_income")), 2), flags="o"),
        Cell("spouse_uccb_repayment", "", "Amount from line 21300 of your spouse's or common-law partner's return",
             flags="uo", situation=_spouse_other),
        Cell("spouse_rdsp_repayment", "", "RDSP income repayment included on line 23200 of your spouse's or common-law partner's return",
             flags="uo", situation=_spouse_other),
        Cell("spouse_uccb", "", "Amount from line 11700 of your spouse's or common-law partner's return",
             flags="uo", situation=_spouse_other),
        Cell("spouse_rdsp_income", "", "RDSP income included on line 12500 of your spouse's or common-law partner's return",
             flags="uo", situation=_spouse_other),
        Cell("lift_spouse_adjusted_net_income", "", "Your spouse's or common-law partner's adjusted net income (line 28)",
             lambda cv: round(max(0, cv("spouse_net_income") + cv("spouse_uccb_repayment")
                                  + cv("spouse_rdsp_repayment") - cv("spouse_uccb")
                                  - cv("spouse_rdsp_income")), 2) if has_spouse else 0,
             flags="o", situation=lambda s: bool(s.get("has_spouse"))),
        Cell("lift_income_over_threshold", "", "Income over the threshold (line 19/38: the greater of individual and family amounts)",
             lambda cv: max(
                 max(0, cv("lift_adjusted_net_income") - o.LIFT_INDIVIDUAL_THRESHOLD),
                 max(0, cv("lift_adjusted_net_income") + cv("lift_spouse_adjusted_net_income")
                     - o.LIFT_FAMILY_THRESHOLD) if has_spouse else 0), flags="o"),
        Cell("lift_credit", "62140", "Low-income individuals and families tax (LIFT) credit",
             lambda cv: round(max(0, cv("lift_maximum")
                                  - cv("lift_income_over_threshold") * o.LIFT_REDUCTION_RATE), 2),
             flags="o"),
    ]
    return out
