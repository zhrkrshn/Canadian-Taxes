"""T1 Income Tax and Benefit Return (5000-R): Step 5, Federal tax.

Part A  Federal tax on taxable income (line 26000)
Part B  Federal non-refundable tax credits (line 35000)
Part C  Net federal tax (line 42000)

Line numbers, wording and arithmetic follow the 2025 return, 5000-R, e-text
version (the 2026 return is not yet published); 2026 amounts and rates come
from tax_data/y2026.py. See docs/SOURCES.md. Re-check against the 2026 return
when the CRA publishes it.

Amounts that the return takes from a schedule, form or worksheet not built yet
(for example Schedule 5, Schedule 8, Schedule 9, Schedule 11, the dividend tax
credit) are entered by hand for now.
"""

from cells import Cell
from forms.t1 import _inp, _sum
from tax_data.brackets import bracket_tax
from tax_data.credits import (age_amount, basic_personal_amount, credit_value,
                              medical_expense_floor)

FORM_ID = "t1_federal_tax"
TITLE = "T1 Step 5: Federal tax"
ORDER = 20
RESULTS = ["net_federal_tax"]


def applies(situation):
    return True


def _capped(name, line, text, cap, *keys):
    """An amount the user enters, limited to `cap` on the return. Returns the
    input cell and the line cell."""
    raw = name + "_claimed"
    return [
        _inp(raw, "", "Line %s: %s (maximum $%s)" % (line, text, format(cap, ",")), *keys),
        Cell(name, line, text, lambda cv: min(max(0, cv(raw)), cap), flags="o"),
    ]


def _age_65_or_older(situation, data):
    birth_year = (situation or {}).get("birth_year")
    return bool(birth_year) and birth_year <= data.YEAR - 65


def cells(data, situation=None):
    d = data
    out = []

    # Part A: Federal tax on taxable income
    out.append(Cell("federal_tax_on_taxable_income", "", "Federal tax on taxable income (line 76)",
                    lambda cv: bracket_tax(cv("taxable_income"), d.FEDERAL_BRACKETS)))

    # Part B: Federal non-refundable tax credits
    is_senior = _age_65_or_older(situation, d)
    out += [
        Cell("basic_personal_amount", "30000", "Basic personal amount",
             lambda cv: basic_personal_amount(cv("net_income"), d)),
        Cell("age_amount", "30100", "Age amount (65 or older at the end of the year)",
             lambda cv: age_amount(cv("net_income"), d) if is_senior else 0, flags="o"),
        _inp("spouse_amount", "30300", "Spouse or common-law partner amount (Schedule 5)", "has_spouse"),
        _inp("eligible_dependant_amount", "30400", "Amount for an eligible dependant (Schedule 5)", "dependants"),
        _inp("caregiver_spouse_or_dependant", "30425", "Canada caregiver amount for spouse or common-law partner, or eligible dependant age 18 or older (Schedule 5)", "has_spouse", "dependants"),
        _inp("caregiver_other_infirm", "30450", "Canada caregiver amount for other infirm dependants age 18 or older (Schedule 5)", "dependants"),
        _inp("caregiver_children_count", "30499", "Number of infirm children under 18 you are claiming the Canada caregiver amount for", "dependants"),
        Cell("caregiver_children", "30500", "Canada caregiver amount for infirm children under 18",
             lambda cv: cv("caregiver_children_count") * d.CAREGIVER_AMOUNT_CHILD, flags="o"),
        _inp("cpp_employment", "30800", "Base CPP or QPP contributions through employment income (Schedule 8)", "employed"),
        _inp("cpp_self_employment", "31000", "Base CPP or QPP contributions on self-employment income and other earnings (Schedule 8)", "self_employed"),
        _inp("ei_premiums", "31200", "Employment insurance premiums through employment (boxes 18 and 55 of all T4 slips)", "employed"),
        _inp("ei_premiums_self_employment", "31217", "Employment insurance premiums on self-employment and other eligible earnings (Schedule 13)", "self_employed"),
    ]
    out += _capped("volunteer_firefighters", "31220", "Volunteer firefighters' amount",
                   d.VOLUNTEER_FIREFIGHTERS_AMOUNT, "other_items")
    out += _capped("search_and_rescue", "31240", "Search and rescue volunteers' amount",
                   d.SEARCH_AND_RESCUE_VOLUNTEERS_AMOUNT, "other_items")
    out.append(Cell("canada_employment_amount", "31260",
                    "Canada employment amount (lesser of the maximum and lines 10100 plus 10400)",
                    lambda cv: min(d.CANADA_EMPLOYMENT_AMOUNT,
                                   max(0, cv("employment_income") + cv("other_employment_income"))),
                    flags="o"))
    out += _capped("home_buyers", "31270", "Home buyers' amount",
                   d.HOME_BUYERS_AMOUNT_MAX, "other_items")
    out += _capped("home_accessibility", "31285", "Home accessibility expenses",
                   d.HOME_ACCESSIBILITY_EXPENSES_MAX, "other_items")
    out.append(_inp("adoption_expenses", "31300", "Adoption expenses", "dependants"))
    out += _capped("pension_income_amount", "31400", "Pension income amount (Federal Worksheet)",
                   d.PENSION_INCOME_AMOUNT_MAX, "pension_income")
    out += _capped("disability_self", "31600", "Disability amount for self (if approved for the disability tax credit)",
                   d.DISABILITY_AMOUNT, "other_items")
    out += [
        _inp("disability_transferred", "31800", "Disability amount transferred from a dependant (Federal Worksheet)", "dependants"),
        _inp("student_loan_interest", "31900", "Interest paid on your student loans", "tuition"),
        _inp("tuition_amount", "32300", "Your federal tuition amount (Schedule 11)", "tuition"),
        _inp("tuition_transferred", "32400", "Tuition amount transferred from a child or grandchild", "dependants"),
        _inp("spouse_transferred", "32600", "Amounts transferred from your spouse or common-law partner (Schedule 2)", "has_spouse"),
    ]
    before_medical = ["basic_personal_amount", "age_amount", "spouse_amount",
                      "eligible_dependant_amount", "caregiver_spouse_or_dependant",
                      "caregiver_other_infirm", "caregiver_children", "cpp_employment",
                      "cpp_self_employment", "ei_premiums", "ei_premiums_self_employment",
                      "volunteer_firefighters", "search_and_rescue",
                      "canada_employment_amount", "home_buyers", "home_accessibility",
                      "adoption_expenses", "pension_income_amount", "disability_self",
                      "disability_transferred", "student_loan_interest", "tuition_amount",
                      "tuition_transferred", "spouse_transferred"]
    out += [
        Cell("credits_before_medical", "", "Credit amounts before medical expenses (line 106)",
             _sum(*before_medical)),
        _inp("medical_expenses", "33099", "Medical expenses for self, spouse or common-law partner and your dependent children under 18", "medical_expenses"),
        Cell("medical_expense_floor", "", "Lesser of the ceiling and 3% of line 23600 (line 109)",
             lambda cv: medical_expense_floor(cv("net_income"), d), flags="o",
             situation=lambda s: bool(s.get("medical_expenses"))),
        _inp("medical_expenses_other_dependants", "33199", "Allowable amount of medical expenses for other dependants (Federal Worksheet)", "medical_expenses"),
        Cell("allowable_medical_expenses", "33200", "Allowable medical expenses",
             lambda cv: max(0, cv("medical_expenses") - cv("medical_expense_floor"))
             + cv("medical_expenses_other_dependants"), flags="o"),
        Cell("total_credit_amounts", "33500", "Total federal non-refundable credit amounts",
             _sum("credits_before_medical", "allowable_medical_expenses")),
        Cell("credit_amounts_at_rate", "33800", "Line 33500 multiplied by the credit rate (%g%%)"
             % (d.NON_REFUNDABLE_CREDIT_RATE * 100),
             lambda cv: credit_value(cv("total_credit_amounts"), d)),
        _inp("donations_credit", "34900", "Donations and gifts (Schedule 9)", "donations"),
        # The 2026 Top-Up Tax Credit calculation is not yet published; see docs/SOURCES.md.
        _inp("top_up_credit", "34990", "Top-up tax credit (Federal Worksheet)", "other_items"),
        Cell("non_refundable_credits", "35000", "Total federal non-refundable tax credits",
             _sum("credit_amounts_at_rate", "donations_credit", "top_up_credit")),
    ]

    # Part C: Net federal tax
    out += [
        _inp("tosi", "40424", "Federal tax on split income (Form T1206)", "other_items"),
        Cell("federal_tax_before_credits", "40400", "Federal tax on taxable income plus tax on split income",
             _sum("federal_tax_on_taxable_income", "tosi")),
        _inp("dividend_tax_credit", "40425", "Federal dividend tax credit (Federal Worksheet)", "investment_income"),
        _inp("minimum_tax_carryover", "40427", "Minimum tax carryover (Form T691)", "other_items"),
        Cell("basic_federal_tax", "42900", "Basic federal tax",
             lambda cv: max(0, cv("federal_tax_before_credits") - cv("non_refundable_credits")
                            - cv("dividend_tax_credit") - cv("minimum_tax_carryover"))),
        _inp("foreign_income_surtax", "", "Line 127: Federal surtax on income earned outside Canada (Form T2203)", "other_items"),
        _inp("foreign_tax_credit", "40500", "Federal foreign tax credit (Form T2209)", "investment_income", "other_items"),
        _inp("itc_recapture", "", "Line 131: Recapture of investment tax credit (Form T2038(IND))", "other_items"),
        _inp("logging_tax_credit", "", "Line 133: Federal logging tax credit", "other_items"),
        Cell("federal_tax", "40600", "Federal tax",
             lambda cv: max(0, cv("basic_federal_tax") + cv("foreign_income_surtax")
                            - cv("foreign_tax_credit") + cv("itc_recapture")
                            - cv("logging_tax_credit"))),
        _inp("political_contribution_credit", "41000", "Federal political contribution tax credit (Federal Worksheet)", "donations"),
        _inp("investment_tax_credit", "41200", "Investment tax credit (Form T2038(IND))", "other_items"),
        _inp("labour_sponsored_funds_credit", "41400", "Labour-sponsored funds tax credit: allowable credit", "other_items"),
        Cell("federal_tax_credits_part_c", "41600", "Total of lines 41000, 41200 and 41400",
             _sum("political_contribution_credit", "investment_tax_credit",
                  "labour_sponsored_funds_credit"), flags="o"),
        Cell("federal_tax_after_credits", "41700", "Line 40600 minus line 41600",
             lambda cv: max(0, cv("federal_tax") - cv("federal_tax_credits_part_c"))),
        _inp("acwb", "41500", "Advanced Canada workers benefit (ACWB) (Schedule 6)", "employed", "self_employed"),
        _inp("special_taxes", "41800", "Special taxes", "other_items"),
        Cell("net_federal_tax", "42000", "Net federal tax",
             _sum("federal_tax_after_credits", "acwb", "special_taxes")),
    ]
    return out
