"""Form ON479, Ontario Credits (5006-TC), with Worksheet ON479 (political
contributions) and Schedule ON479-A (childcare access and relief from
expenses, CARE, tax credit). Refundable; the total goes on line 47900.

Layout follows the 2025 forms; 2026 figures are in tax_data/y2026_on.py. The
Ontario co-operative education tax credit (line 63300) is claimed by a business
and is entered as its result. See docs/SOURCES.md.
"""

import math

from cells import Cell
from tax_data import load_province

FORM_ID = "on479"
TITLE = "Form ON479: Ontario credits"
ORDER = 27
RESULTS = ["ontario_credits"]


def applies(situation):
    return situation.get("province") == "ON"


def _c(x):
    return round(x + 0.0, 2)


def care_rate(income, o):
    """Schedule ON479-A line 7: the rate for a family adjusted income."""
    if income <= 0:
        return o.CARE_RATE_BANDS[0][1]
    start = 0
    for top, rate, step in o.CARE_RATE_BANDS:
        if income <= top:
            if not step:
                return rate
            return round(rate - 0.02 * math.ceil((income - start) / step), 2)
        start = top
    return 0


def political_credit(contributions, o):
    """Worksheet ON479, line 16."""
    credit = 0
    tiers = o.POLITICAL_CONTRIBUTION_TIERS
    for i, (start, rate) in enumerate(tiers):
        end = tiers[i + 1][0] if i + 1 < len(tiers) else math.inf
        credit += max(0, min(contributions, end) - start) * rate
    return min(_c(credit), o.POLITICAL_CONTRIBUTION_MAX)


def cells(data, situation=None):
    s = situation or {}
    o = load_province(data.YEAR, "ON")
    age = data.YEAR - s["birth_year"] if s.get("birth_year") else 0
    has_spouse = bool(s.get("has_spouse"))
    med = lambda s: bool(s.get("medical_expenses"))
    child = lambda s: bool(s.get("child_care_expenses"))
    other = lambda s: bool(s.get("other_items"))
    senior_care_possible = lambda s: bool(s.get("medical_expenses")) and (
        age >= o.SENIORS_CARE_AGE or bool(s.get("has_spouse")))
    transit = age - 1 >= o.SENIORS_TRANSIT_AGE_PREVIOUS_YEAR

    def inp(name, line, text, show):
        return Cell(name, line, text, flags="uo", situation=show)

    def out(name, line, text, calc, show=lambda s: True):
        return Cell(name, line, text, calc, flags="o", situation=show)

    return [
        inp("fertility_expenses", "61268", "Eligible medical expenses for fertility treatment and surrogacy (also claimed as medical expenses)", lambda s: med(s) and other(s)),
        out("fertility_credit", "", "Ontario fertility treatment tax credit (%g%%, maximum $%s)" % (o.FERTILITY_RATE * 100, format(o.FERTILITY_MAX_CREDIT, ",")),
            lambda cv: min(_c(cv("fertility_expenses") * o.FERTILITY_RATE), o.FERTILITY_MAX_CREDIT)),

        # Schedule ON479-A
        inp("care_supporting_adjusted_income", "63047", "Schedule ON479-A: adjusted income of the supporting person(s), usually your spouse or common-law partner (their net income plus their child care expenses deduction and social benefits repayment)", child),
        out("care_adjusted_income", "", "Your adjusted income (Schedule ON479-A line 4)",
            lambda cv: max(0, _c(cv("net_income_before_adjustments") + cv("child_care_expenses"))), show=child),
        out("care_family_adjusted_income", "", "Family adjusted income (Schedule ON479-A line 5)",
            lambda cv: _c(cv("care_adjusted_income") + cv("care_supporting_adjusted_income")), show=child),
        out("care_rate", "", "CARE tax credit rate (Schedule ON479-A line 7)",
            lambda cv: care_rate(cv("care_family_adjusted_income"), o), show=child),
        out("care_credit", "63050", "Ontario childcare access and relief from expenses (CARE) tax credit",
            lambda cv: _c(cv("child_care_expenses") * cv("care_rate")) if cv("child_care_expenses") > 0 else 0),

        # Seniors care at home
        inp("spouse_70_or_older", "", "Form ON479: enter 1 if your spouse or common-law partner turned 70 or older in 2026, otherwise 0",
            lambda s: bool(s.get("medical_expenses") and s.get("has_spouse"))),
        out("seniors_care_credit", "63095", "Ontario seniors care at home tax credit (%g%% of line 58769, maximum $%s, less %g%% of family net income over $%s)"
            % (o.SENIORS_CARE_RATE * 100, format(o.SENIORS_CARE_MAX, ","), o.SENIORS_CARE_REDUCTION_RATE * 100,
               format(o.SENIORS_CARE_THRESHOLD, ",")),
            lambda cv: 0 if not (age >= o.SENIORS_CARE_AGE or (has_spouse and cv("spouse_70_or_older"))) else max(0, _c(
                min(_c(cv("on_allowable_medical") * o.SENIORS_CARE_RATE), o.SENIORS_CARE_MAX)
                - _c(max(0, cv("net_income") + (cv("spouse_net_income") if has_spouse else 0)
                         - o.SENIORS_CARE_THRESHOLD) * o.SENIORS_CARE_REDUCTION_RATE))),
            show=senior_care_possible),

        inp("seniors_transit_expenses", "", "Amount paid in 2026 for your use of Ontario public transit services", lambda s: transit),
        out("seniors_transit_credit", "63100", "Ontario seniors' public transit tax credit (%g%% of up to $%s)"
            % (o.SENIORS_TRANSIT_RATE * 100, format(o.SENIORS_TRANSIT_MAX_EXPENSES, ",")),
            lambda cv: _c(min(cv("seniors_transit_expenses"), o.SENIORS_TRANSIT_MAX_EXPENSES) * o.SENIORS_TRANSIT_RATE)
            if transit else 0),

        inp("on_political_contributions", "63110", "Ontario political contributions made in 2026", lambda s: bool(s.get("donations"))),
        out("on_political_contribution_credit", "", "Ontario political contribution tax credit (Worksheet ON479)",
            lambda cv: political_credit(cv("on_political_contributions"), o)),

        inp("flow_through_expenses", "63220", "Ontario focused flow-through share expenses (Form T1221)", lambda s: bool(s.get("investment_income") and s.get("other_items"))),
        out("flow_through_credit", "", "Ontario focused flow-through share tax credit (%g%%)" % (o.FLOW_THROUGH_RATE * 100),
            lambda cv: _c(cv("flow_through_expenses") * o.FLOW_THROUGH_RATE)),
        inp("coop_education_credit", "63300", "Ontario co-operative education tax credit claimed for qualifying work placements", lambda s: bool(s.get("self_employed") and s.get("other_items"))),

        Cell("ontario_credits", "", "Ontario credits (Form ON479 line 21; carried to line 47900 of your return)",
             lambda cv: _c(cv("fertility_credit") + cv("care_credit") + cv("seniors_care_credit") + cv("seniors_transit_credit")
                           + cv("on_political_contribution_credit") + cv("flow_through_credit") + cv("coop_education_credit"))),
    ]
