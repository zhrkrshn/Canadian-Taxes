"""Federal Worksheet (5000-D1): amounts for the return that need their own
calculation.

Line 31400  Pension income amount
Line 31600  Disability amount for self (with the supplement for under 18)
Line 31800  Disability amount transferred from a dependant (one dependant)
Line 33199  Medical expenses for other dependants (up to three dependants)
Line 40425  Federal dividend tax credit
Line 41000  Federal political contribution tax credit

Layout follows the 2025 Federal Worksheet; 2026 figures are in
tax_data/y2026.py. See docs/SOURCES.md. Lines 30000 and 30100 are calculated in
tax_data/credits.py.
"""

from cells import Cell
from forms.on428_ws import disability_amount
from tax_data.credits import medical_expense_floor

FORM_ID = "federal_ws"
TITLE = "Federal Worksheet"
ORDER = 15
RESULTS = []
MAX_DEPENDANTS = 3


def applies(situation):
    return True


def _input(name, text, show):
    return Cell(name, "", text, flags="uo", situation=show)


def _has(*keys):
    return lambda s: all(s.get(k) for k in keys)


def _age_at_least(situation, year, age):
    birth_year = (situation or {}).get("birth_year")
    return bool(birth_year) and birth_year <= year - age


def political_contribution_credit(contributions, data):
    if contributions >= data.POLITICAL_CONTRIBUTION_FOR_MAX:
        return float(data.POLITICAL_CONTRIBUTION_CREDIT_MAX)
    tiers = data.POLITICAL_CONTRIBUTION_TIERS
    credit = 0.0
    for i, (start, rate) in enumerate(tiers):
        end = tiers[i + 1][0] if i + 1 < len(tiers) else contributions
        credit += max(0, min(contributions, end) - start) * rate
    return round(min(credit, data.POLITICAL_CONTRIBUTION_CREDIT_MAX), 2)


def cells(data, situation=None):
    d = data
    out = []
    pension = _has("pension_income")
    dependants = _has("dependants")
    other = _has("other_items")

    # Line 31400: Pension income amount
    senior = _age_at_least(situation, d.YEAR, 65)
    out += [
        _input("pension_foreign_deducted", "Line 31400: foreign pension income included on line 11500 and deducted on line 25600", pension),
        _input("pension_us_ira", "Line 31400: income from a U.S. individual retirement account (IRA) included on line 11500", pension),
        _input("pension_rrif_transferred", "Line 31400: RRIF or PRPP amounts included on line 11500 and transferred to an RRSP, RRIF, PRPP or annuity", pension),
        _input("rrsp_annuity_payments", "Line 31400: annuity payments included on line 12900 (box 16 of T4RSP slips), if 65 or older or received because your spouse or common-law partner died", pension),
        Cell("eligible_pension_income", "", "Eligible pension income (line 8)",
             lambda cv: max(0, cv("other_pensions") - cv("pension_foreign_deducted")
                            - cv("pension_us_ira") - cv("pension_rrif_transferred"))
             + cv("rrsp_annuity_payments"), flags="o"),
        # Split-pension elections (Form T1032) are not built; see docs/SOURCES.md.
        Cell("pension_income_amount", "31400", "Pension income amount",
             lambda cv: min(cv("eligible_pension_income"), d.PENSION_INCOME_AMOUNT_MAX), flags="o"),
    ]

    # Line 31600: Disability amount for self
    under_18 = not _age_at_least(situation, d.YEAR, 18) and bool((situation or {}).get("birth_year"))
    out += [
        _input("disability_tax_credit_approved", "Line 31600: enter 1 if the CRA approved Form T2201 (disability tax credit certificate) for you for this year, otherwise 0", other),
        _input("disability_care_expenses_self",
               "Line 31600: total child care and attendant care expenses for you, claimed by you or another person (under 18 only)",
               lambda s: under_18 and bool(s.get("other_items"))),
        Cell("disability_self", "31600", "Disability amount for self",
             lambda cv: disability_amount(d.DISABILITY_AMOUNT, d.DISABILITY_SUPPLEMENT_CHILD,
                                          d.DISABILITY_CARE_EXPENSE_THRESHOLD,
                                          cv("disability_care_expenses_self"), under_18)
             if cv("disability_tax_credit_approved") else 0, flags="o"),
    ]

    # Line 31800: Disability amount transferred from a dependant
    out += [
        _input("disability_dep_claim", "Line 31800: enter 1 if you claim a disability amount transferred from a dependant, otherwise 0", dependants),
        _input("disability_dep_under_18", "Line 31800: enter 1 if the dependant was under 18 at the end of the year, otherwise 0", dependants),
        _input("disability_dep_care_expenses", "Line 31800: child care and attendant care expenses for the dependant, claimed by you or another person", dependants),
        _input("disability_dep_line_98", "Line 31800: amount from line 98 of the dependant's return", dependants),
        _input("disability_dep_taxable_income", "Line 31800: dependant's taxable income (line 26000 of their return)", dependants),
        Cell("disability_dep_amount", "", "Disability amount for the dependant (line 8)",
             lambda cv: disability_amount(d.DISABILITY_AMOUNT, d.DISABILITY_SUPPLEMENT_CHILD,
                                          d.DISABILITY_CARE_EXPENSE_THRESHOLD,
                                          cv("disability_dep_care_expenses"),
                                          bool(cv("disability_dep_under_18"))), flags="o"),
        Cell("disability_transferred", "31800", "Disability amount transferred from a dependant",
             lambda cv: 0 if not cv("disability_dep_claim") else min(
                 cv("disability_dep_amount"),
                 max(0, cv("disability_dep_amount") + cv("disability_dep_line_98")
                     - cv("disability_dep_taxable_income"))), flags="o"),
    ]

    # Line 33199: Medical expenses for other dependants
    medical = _has("medical_expenses", "dependants")
    for i in range(1, MAX_DEPENDANTS + 1):
        out += [
            _input("medical_dep%d_expenses" % i, "Line 33199: medical expenses for other dependant %d" % i, medical),
            _input("medical_dep%d_net_income" % i, "Line 33199: other dependant %d's net income (line 23600 of their return)" % i, medical),
            Cell("medical_dep%d" % i, "", "Allowable medical expenses for other dependant %d" % i,
                 lambda cv, i=i: max(0, cv("medical_dep%d_expenses" % i)
                                     - medical_expense_floor(cv("medical_dep%d_net_income" % i), d)),
                 flags="o"),
        ]
    out.append(Cell("medical_expenses_other_dependants", "33199", "Allowable amount of medical expenses for other dependants",
                    lambda cv: round(sum(cv("medical_dep%d" % i) for i in range(1, MAX_DEPENDANTS + 1)), 2),
                    flags="o"))

    # Line 40425: Federal dividend tax credit
    invest = _has("investment_income")
    out += [
        _input("dividend_credit_on_slips", "Line 40425: dividend tax credit shown on your slips (boxes 39 and 51 of T3, 26 and 32 of T4PS, 12 and 26 of T5, 131 and 134 of T5013)", invest),
        _input("taxable_dividends_no_slip", "Line 40425: taxable amount of dividends included on line 12000 that were not on a slip", invest),
        _input("taxable_dividends_other_no_slip", "Line 40425: of those, the taxable amount of dividends other than eligible (included on line 12010)", invest),
        Cell("dividend_tax_credit", "40425", "Federal dividend tax credit",
             lambda cv: round(cv("dividend_credit_on_slips")
                              + cv("taxable_dividends_other_no_slip") * d.DIVIDEND_CREDIT_OTHER
                              + max(0, cv("taxable_dividends_no_slip") - cv("taxable_dividends_other_no_slip"))
                              * d.DIVIDEND_CREDIT_ELIGIBLE, 2), flags="o"),
    ]

    # Line 41000: Federal political contribution tax credit
    out += [
        _input("political_contributions", "Line 40900: total federal political contributions", _has("donations")),
        Cell("political_contribution_credit", "41000", "Federal political contribution tax credit",
             lambda cv: political_contribution_credit(max(0, cv("political_contributions")), d), flags="o"),
    ]
    return out
