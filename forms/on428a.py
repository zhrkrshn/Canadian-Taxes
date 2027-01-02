"""Schedule ON428-A, Low-income Individuals and Families Tax (LIFT) Credit.

The result goes to line 62140 of Form ON428. Layout and line numbers follow the
2025 schedule (5006-A); the 2026 figures are in tax_data/y2026_on.py. See
docs/SOURCES.md.
"""

from cells import Cell
from tax_data import load_province

FORM_ID = "on428a"
TITLE = "Schedule ON428-A: LIFT credit"
ORDER = 24
RESULTS = ["lift_credit"]


def applies(situation):
    return situation.get("province") == "ON"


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
        # Adjusted net income for you and your spouse or common-law partner is
        # calculated on the Federal Worksheet (forms/t1_federal_ws.py); it is
        # defined the same way as lines 13 and 28 of this schedule.
        Cell("lift_adjusted_net_income", "", "Your adjusted net income (line 13)",
             lambda cv: cv("adjusted_net_income"), flags="o"),
        Cell("lift_spouse_adjusted_net_income", "", "Your spouse's or common-law partner's adjusted net income (line 28)",
             lambda cv: cv("spouse_adjusted_net_income") if has_spouse else 0,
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
