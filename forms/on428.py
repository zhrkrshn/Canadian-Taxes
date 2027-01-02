"""Form ON428, Ontario Tax (5006-C).

Part A  Ontario tax on taxable income
Part B  Ontario non-refundable tax credits (line 61500)
Part C  Ontario tax (to line 42800 of the return)

Layout and line numbers follow the 2025 ON428 (the 2026 form is not yet
published); 2026 figures are in tax_data/y2026_on.py. See docs/SOURCES.md.

Entered by hand for now: the Ontario caregiver amount and amounts for other
dependants (Worksheet ON428), the Ontario dividend tax credit, tax on split
income, minimum tax amounts, Ontario tuition carried forward (Schedule ON(S11)),
transfers from a spouse (Schedule ON(S2)), the provincial foreign tax credit
(Form T2036), and the LIFT credit (Schedule ON428-A).
"""

from cells import Cell
from forms.t1 import _inp, _sum
from tax_data import load_province
from tax_data.brackets import bracket_tax

FORM_ID = "on428"
TITLE = "Form ON428: Ontario tax"
ORDER = 25
RESULTS = ["ontario_tax"]


def applies(situation):
    return situation.get("province") == "ON"


def _c(amount):
    """Round to the cent."""
    return round(amount, 2)


def health_premium(taxable_income, rows):
    premium = 0
    for threshold, base, rate, cap in rows:
        if taxable_income > threshold:
            premium = min(cap, base + rate * (taxable_income - threshold))
    return round(premium, 2)


def surtax(tax, rows):
    return round(sum(rate * max(0, tax - threshold) for threshold, rate in rows), 2)


def _age_65_or_older(situation, year):
    birth_year = (situation or {}).get("birth_year")
    return bool(birth_year) and birth_year <= year - 65


def cells(data, situation=None):
    o = load_province(data.YEAR, "ON")
    senior = _age_65_or_older(situation, o.YEAR)
    rate = o.CREDIT_RATE
    out = []

    # Part A
    out.append(Cell("on_tax_on_taxable_income", "", "Ontario tax on taxable income (line 8)",
                    lambda cv: bracket_tax(cv("taxable_income"), o.BRACKETS)))

    # Part B
    def reduced(base, maximum, income_cell):
        return lambda cv: min(maximum, max(0, base - cv(income_cell)))

    out += [
        Cell("on_basic_personal_amount", "58040", "Basic personal amount",
             lambda cv: o.BASIC_PERSONAL_AMOUNT),
        Cell("on_age_amount", "58080", "Age amount (65 or older at the end of the year)",
             lambda cv: round(max(0, o.AGE_AMOUNT - o.AGE_AMOUNT_REDUCTION_RATE
                                  * max(0, cv("net_income") - o.AGE_AMOUNT_THRESHOLD)), 2)
             if senior else 0, flags="o"),
        _inp("spouse_net_income", "", "Your spouse's or common-law partner's net income (line 23600 of their return)", "has_spouse"),
        Cell("on_spouse_amount", "58120", "Spouse or common-law partner amount",
             lambda cv: reduced(o.SPOUSE_AMOUNT_BASE, o.SPOUSE_AMOUNT_MAX, "spouse_net_income")(cv)
             if (situation or {}).get("has_spouse") else 0, flags="o"),
        _inp("claims_eligible_dependant", "", "Enter 1 if you claim the amount for an eligible dependant, otherwise 0", "dependants"),
        _inp("eligible_dependant_net_income", "", "Your eligible dependant's net income (line 23600 of their return)", "dependants"),
        Cell("on_eligible_dependant_amount", "58160", "Amount for an eligible dependant",
             lambda cv: reduced(o.ELIGIBLE_DEPENDANT_BASE, o.ELIGIBLE_DEPENDANT_MAX,
                                "eligible_dependant_net_income")(cv)
             if cv("claims_eligible_dependant") else 0, flags="o"),
        _inp("on_caregiver_amount", "58185", "Ontario caregiver amount (Worksheet ON428)", "dependants"),
        Cell("on_cpp_employment", "58240", "CPP or QPP contributions (line 30800 of your return)",
             lambda cv: cv("cpp_employment"), flags="o"),
        Cell("on_cpp_self_employment", "58280", "CPP or QPP contributions (line 31000 of your return)",
             lambda cv: cv("cpp_self_employment"), flags="o"),
        Cell("on_ei_premiums", "58300", "Employment insurance premiums (line 31200 of your return)",
             lambda cv: cv("ei_premiums"), flags="o"),
        Cell("on_ei_self_employment", "58305", "Employment insurance premiums (line 31217 of your return)",
             lambda cv: cv("ei_premiums_self_employment"), flags="o"),
        _inp("on_adoption_expenses_claimed", "", "Line 58330: Ontario adoption expenses (maximum $%s per child)"
             % format(o.ADOPTION_EXPENSES_MAX, ","), "dependants"),
        _inp("on_adoption_children", "", "Number of children adopted (for the Ontario adoption maximum)", "dependants"),
        Cell("on_adoption_expenses", "58330", "Adoption expenses",
             lambda cv: min(cv("on_adoption_expenses_claimed"),
                            o.ADOPTION_EXPENSES_MAX * max(1, cv("on_adoption_children"))), flags="o"),
        Cell("on_pension_income_amount", "58360", "Pension income amount",
             lambda cv: min(max(0, cv("pension_income_amount_claimed")), o.PENSION_INCOME_AMOUNT_MAX),
             flags="o"),
        Cell("on_disability_self", "58440", "Disability amount for self",
             lambda cv: o.DISABILITY_AMOUNT if cv("disability_self") > 0 else 0, flags="o"),
        _inp("on_disability_transferred", "58480", "Disability amount transferred from a dependant (Worksheet ON428)", "dependants"),
        Cell("on_student_loan_interest", "58520", "Interest paid on your student loans (line 31900 of your return)",
             lambda cv: cv("student_loan_interest"), flags="o"),
        _inp("on_tuition_carryforward", "58560", "Your unused Ontario tuition and education amounts (Schedule ON(S11))", "tuition"),
        _inp("on_spouse_transferred", "58640", "Amounts transferred from your spouse or common-law partner (Schedule ON(S2))", "has_spouse"),
    ]
    before_medical = ["on_basic_personal_amount", "on_age_amount", "on_spouse_amount",
                      "on_eligible_dependant_amount", "on_caregiver_amount", "on_cpp_employment",
                      "on_cpp_self_employment", "on_ei_premiums", "on_ei_self_employment",
                      "on_adoption_expenses", "on_pension_income_amount", "on_disability_self",
                      "on_disability_transferred", "on_student_loan_interest",
                      "on_tuition_carryforward", "on_spouse_transferred"]
    out += [
        Cell("on_credits_before_medical", "", "Credit amounts before medical expenses (line 35)",
             _sum(*before_medical)),
        Cell("on_medical_expenses", "58689", "Medical expenses for self, spouse or common-law partner and children (line 33099 of your return)",
             lambda cv: cv("medical_expenses"), flags="o"),
        Cell("on_medical_floor", "", "Lesser of $%s and 3%% of line 23600 (line 40)"
             % format(o.MEDICAL_EXPENSE_NET_INCOME_CEILING, ","),
             lambda cv: round(min(o.MEDICAL_EXPENSE_NET_INCOME_CEILING,
                                  max(0, cv("net_income")) * o.MEDICAL_EXPENSE_NET_INCOME_RATE), 2),
             flags="o", situation=lambda s: bool(s.get("medical_expenses"))),
        _inp("on_medical_other_dependants", "58729", "Allowable amount of medical expenses for other dependants (Worksheet ON428)", "medical_expenses"),
        Cell("on_allowable_medical", "58769", "Allowable medical expenses",
             lambda cv: max(0, cv("on_medical_expenses") - cv("on_medical_floor"))
             + cv("on_medical_other_dependants"), flags="o"),
        Cell("on_total_credit_amounts", "58800", "Total Ontario credit amounts",
             _sum("on_credits_before_medical", "on_allowable_medical")),
        Cell("on_credit_amounts_at_rate", "58840", "Line 58800 multiplied by %g%%" % (rate * 100),
             lambda cv: round(cv("on_total_credit_amounts") * rate, 2)),
        _inp("eligible_donations", "", "Total eligible donations and gifts you are claiming this year (Schedule 9)", "donations"),
        Cell("on_donations_credit", "58969", "Ontario credit for donations and gifts",
             lambda cv: round(min(cv("eligible_donations"), o.DONATION_LOW_RATE_LIMIT) * o.DONATION_RATE_FIRST_200
                              + max(0, cv("eligible_donations") - o.DONATION_LOW_RATE_LIMIT)
                              * o.DONATION_RATE_OVER_200, 2), flags="o"),
        Cell("on_non_refundable_credits", "61500", "Ontario non-refundable tax credits",
             _sum("on_credit_amounts_at_rate", "on_donations_credit")),
    ]

    # Part C
    out += [
        Cell("on_tax_after_credits", "", "Line 51 minus line 52 (line 53)",
             lambda cv: _c(max(0, cv("on_tax_on_taxable_income") - cv("on_non_refundable_credits")))),
        _inp("on_tosi", "61510", "Ontario tax on split income (Form T1206)", "other_items"),
        _inp("on_dividend_tax_credit", "61520", "Ontario dividend tax credit (Worksheet ON428)", "investment_income"),
        _inp("on_minimum_tax_carryover", "61540", "Ontario minimum tax carryover", "other_items"),
        Cell("on_tax_before_surtax", "", "Ontario tax before surtax (line 61)",
             lambda cv: _c(max(0, cv("on_tax_after_credits") + cv("on_tosi") - cv("on_minimum_tax_carryover")))),
        Cell("on_surtax", "", "Ontario surtax (line 68)",
             lambda cv: surtax(max(0, cv("on_tax_before_surtax") - cv("on_tosi")), o.SURTAX), flags="o"),
        _inp("on_additional_minimum_tax", "", "Line 72: Ontario additional tax for minimum tax purposes (Worksheet ON428)", "other_items"),
        Cell("on_tax_before_reduction", "", "Ontario tax before the tax reduction (line 73)",
             lambda cv: _c(max(0, cv("on_tax_before_surtax") + cv("on_surtax") - cv("on_dividend_tax_credit"))
                           + cv("on_additional_minimum_tax"))),
        _inp("on_reduction_children", "60969", "Ontario tax reduction: number of dependent children aged 18 or under (only the spouse with the higher net income claims these)", "dependants"),
        _inp("on_reduction_impaired_dependants", "60970", "Ontario tax reduction: number of dependants with a mental or physical impairment", "dependants"),
        Cell("on_tax_reduction", "", "Ontario tax reduction (line 80)",
             lambda cv: 0 if cv("on_additional_minimum_tax") else _c(max(0, o.TAX_REDUCTION_MULTIPLIER * (
                 o.TAX_REDUCTION_BASIC + o.TAX_REDUCTION_PER_DEPENDANT
                 * (cv("on_reduction_children") + cv("on_reduction_impaired_dependants")))
                 - cv("on_tax_before_reduction"))), flags="o"),
        _inp("on_foreign_tax_credit", "", "Line 82: Provincial foreign tax credit (Form T2036)", "investment_income", "other_items"),
        Cell("on_tax_after_reduction", "", "Ontario tax after the reduction and foreign tax credit (line 83)",
             lambda cv: _c(max(0, max(0, cv("on_tax_before_reduction") - cv("on_tax_reduction"))
                               - cv("on_foreign_tax_credit")))),
        _inp("lift_credit", "62140", "Low-income individuals and families tax (LIFT) credit (Schedule ON428-A)", "employed"),
        _inp("farmer_food_donations", "62150", "Qualifying donations of agricultural products to community food programs", "self_employed"),
        Cell("farmer_food_donation_credit", "", "Community food program donation tax credit for farmers (line 87)",
             lambda cv: round(cv("farmer_food_donations") * o.FARMER_FOOD_DONATION_RATE, 2), flags="o"),
        Cell("on_health_premium", "", "Ontario health premium (line 89)",
             lambda cv: health_premium(cv("taxable_income"), o.HEALTH_PREMIUM)),
        Cell("ontario_tax", "", "Ontario tax (line 90; carried to line 42800 of your return)",
             lambda cv: round(max(0, cv("on_tax_after_reduction") - cv("lift_credit")
                                  - cv("farmer_food_donation_credit"))
                              + cv("on_health_premium"), 2)),
    ]
    return out
