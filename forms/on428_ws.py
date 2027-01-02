"""Worksheet ON428: amounts for Form ON428 that need their own calculation.

Line 58185  Ontario caregiver amount (up to three dependants)
Line 58440  Disability amount for self (with the supplement for under 18)
Line 58480  Disability amount transferred from a dependant (one dependant)
Line 58729  Medical expenses for other dependants (up to three dependants)
Line 61520  Ontario dividend tax credit

Layout follows the 2025 Worksheet ON428 (5006-D); the 2026 figures are in
tax_data/y2026_on.py. See docs/SOURCES.md. The line 58080 age amount is
calculated on Form ON428 itself. Line 72, additional tax for minimum tax
purposes, needs Form T691 and is entered by hand on Form ON428.
"""

from cells import Cell
from tax_data import load_province

FORM_ID = "on428_ws"
TITLE = "Worksheet ON428"
ORDER = 23
RESULTS = []
MAX_DEPENDANTS = 3


def applies(situation):
    return situation.get("province") == "ON"


def _input(name, text, show):
    return Cell(name, "", text, flags="uo", situation=show)


def _has(*keys):
    return lambda s: all(s.get(k) for k in keys)


def _under_18(situation, year):
    birth_year = (situation or {}).get("birth_year")
    return bool(birth_year) and birth_year > year - 18


def disability_amount(base, supplement_max, threshold, care_expenses, under_18):
    """Lines 1 to 7 of the line 58440 and 58480 calculations."""
    if not under_18:
        return float(base)
    return float(base + max(0, supplement_max - max(0, care_expenses - threshold)))


def cells(data, situation=None):
    o = load_province(data.YEAR, "ON")
    out = []
    dependants = _has("dependants")

    # Line 58185: Ontario caregiver amount
    out.append(_input("on_caregiver_count", "Line 58185: number of infirm dependants 18 or older you claim the Ontario caregiver amount for (up to %d)" % MAX_DEPENDANTS, dependants))
    for i in range(1, MAX_DEPENDANTS + 1):
        out += [
            _input("on_caregiver_dep%d_net_income" % i, "Line 58185: caregiver dependant %d's net income (line 23600 of their return)" % i, dependants),
            _input("on_caregiver_dep%d_is_eligible_dependant" % i, "Line 58185: enter 1 if caregiver dependant %d is the person you claimed on line 58160, otherwise 0" % i, dependants),
        ]
        out.append(Cell(
            "on_caregiver_dep%d" % i, "", "Ontario caregiver amount for dependant %d" % i,
            lambda cv, i=i: 0 if cv("on_caregiver_count") < i else max(0, min(
                o.CAREGIVER_MAX, max(0, o.CAREGIVER_BASE - cv("on_caregiver_dep%d_net_income" % i)))
                - (cv("on_eligible_dependant_amount") if cv("on_caregiver_dep%d_is_eligible_dependant" % i) else 0)),
            flags="o"))
    out.append(Cell("on_caregiver_amount", "58185", "Ontario caregiver amount",
                    lambda cv: sum(cv("on_caregiver_dep%d" % i) for i in range(1, MAX_DEPENDANTS + 1)),
                    flags="o"))

    # Line 58440: Disability amount for self
    under_18 = _under_18(situation, o.YEAR)
    out += [
        _input("on_disability_care_expenses_self",
               "Line 58440: total child care and attendant care expenses for you, claimed by you or another person (under 18 only)",
               lambda s: under_18 and bool(s.get("other_items"))),
        Cell("on_disability_self", "58440", "Disability amount for self",
             lambda cv: disability_amount(o.DISABILITY_AMOUNT, o.DISABILITY_SUPPLEMENT_MAX,
                                          o.DISABILITY_CARE_EXPENSE_THRESHOLD,
                                          cv("on_disability_care_expenses_self"), under_18)
             if cv("disability_self") > 0 else 0, flags="o"),
    ]

    # Line 58480: Disability amount transferred from a dependant
    out += [
        _input("on_disability_dep_claim", "Line 58480: enter 1 if you claim a disability amount transferred from a dependant, otherwise 0", dependants),
        _input("on_disability_dep_under_18", "Line 58480: enter 1 if the dependant was under 18 at the end of the year, otherwise 0", dependants),
        _input("on_disability_dep_care_expenses", "Line 58480: child care and attendant care expenses for the dependant, claimed by you or another person", dependants),
        _input("on_disability_dep_line_28", "Line 58480: amount from line 28 of the dependant's Form ON428", dependants),
        _input("on_disability_dep_taxable_income", "Line 58480: dependant's taxable income (line 26000 of their return)", dependants),
        Cell("on_disability_dep_amount", "", "Disability amount for the dependant (line 7)",
             lambda cv: disability_amount(o.DISABILITY_AMOUNT, o.DISABILITY_SUPPLEMENT_MAX,
                                          o.DISABILITY_CARE_EXPENSE_THRESHOLD,
                                          cv("on_disability_dep_care_expenses"),
                                          bool(cv("on_disability_dep_under_18"))), flags="o"),
        Cell("on_disability_transferred", "58480", "Disability amount transferred from a dependant",
             lambda cv: 0 if not cv("on_disability_dep_claim") else min(
                 cv("on_disability_dep_amount"),
                 max(0, cv("on_disability_dep_amount") + cv("on_disability_dep_line_28")
                     - cv("on_disability_dep_taxable_income"))), flags="o"),
    ]

    # Line 58729: Medical expenses for other dependants
    medical = _has("medical_expenses", "dependants")
    for i in range(1, MAX_DEPENDANTS + 1):
        out += [
            _input("on_medical_dep%d_expenses" % i, "Line 58729: medical expenses for other dependant %d" % i, medical),
            _input("on_medical_dep%d_net_income" % i, "Line 58729: other dependant %d's net income (line 23600 of their return)" % i, medical),
            Cell("on_medical_dep%d" % i, "", "Allowable medical expenses for other dependant %d" % i,
                 lambda cv, i=i: min(o.MEDICAL_OTHER_DEPENDANT_MAX, max(0, cv("on_medical_dep%d_expenses" % i) - round(
                     min(o.MEDICAL_EXPENSE_NET_INCOME_CEILING,
                         max(0, cv("on_medical_dep%d_net_income" % i)) * o.MEDICAL_EXPENSE_NET_INCOME_RATE), 2))),
                 flags="o"),
        ]
    out.append(Cell("on_medical_other_dependants", "58729", "Allowable amount of medical expenses for other dependants",
                    lambda cv: round(sum(cv("on_medical_dep%d" % i) for i in range(1, MAX_DEPENDANTS + 1)), 2),
                    flags="o"))

    # Line 61520: Ontario dividend tax credit
    out.append(Cell("on_dividend_tax_credit", "61520",
                    "Ontario dividend tax credit (%g%% of eligible and %g%% of other taxable dividends)"
                    % (o.DIVIDEND_CREDIT_ELIGIBLE * 100, o.DIVIDEND_CREDIT_OTHER * 100),
                    lambda cv: round(max(0, cv("taxable_dividends") - cv("taxable_dividends_other")) * o.DIVIDEND_CREDIT_ELIGIBLE
                                     + cv("taxable_dividends_other") * o.DIVIDEND_CREDIT_OTHER, 2),
                    flags="o"))
    return out
