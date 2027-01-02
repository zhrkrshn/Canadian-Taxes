"""T1 Income Tax and Benefit Return (5000-R): Steps 2 to 4.

Step 2 Total income (line 15000), Step 3 Net income (line 23600) and Step 4
Taxable income (line 26000).

Line numbers, wording and arithmetic are from the 2025 return, 5000-R, e-text
version (the 2026 return is not yet published); see docs/SOURCES.md. Re-check
against the 2026 return when the CRA publishes it.

Amounts that the return takes from a schedule or worksheet not built yet
(for example Schedule 3 for capital gains, Form T776 for rental income,
Schedule 8 for CPP) are entered by hand for now.
"""

from cells import Cell

FORM_ID = "t1"
TITLE = "T1 Income Tax and Benefit Return: Steps 2 to 4"
ORDER = 10
RESULTS = ["taxable_income"]


def applies(situation):
    return True


def _when(*keys):
    """Show an input only when one of these interview answers is true."""
    return lambda s: any(s.get(k) for k in keys)


def _inp(name, line, text, *keys, optional=True):
    return Cell(name, line, text, flags="u" + ("o" if optional else ""),
                situation=_when(*keys) if keys else (lambda s: True))


def _sum(*names):
    return lambda cv: sum(cv(n) for n in names)


TOTAL_INCOME_INPUTS = [
    # (name, line, text, interview answers that show it)
    ("employment_income", "10100", "Employment income (box 14 of all T4 slips)", "employed"),
    ("other_employment_income", "10400", "Other employment income", "employed"),
    ("oas_pension", "11300", "Old age security (OAS) pension (box 18 of the T4A(OAS) slip)", "pension_income"),
    ("cpp_qpp_benefits", "11400", "CPP or QPP benefits (box 20 of the T4A(P) slip)", "pension_income"),
    ("other_pensions", "11500", "Other pensions and superannuation", "pension_income"),
    ("elected_split_pension", "11600", "Elected split-pension amount (Form T1032)", "pension_income"),
    ("uccb", "11700", "Universal child care benefit (UCCB) (RC62 slip)", "other_items"),
    ("ei_benefits", "11900", "Employment insurance (EI) and other benefits (box 14 of the T4E slip)", "government_benefits"),
    ("taxable_dividends", "12000", "Taxable amount of dividends from taxable Canadian corporations", "investment_income"),
    ("taxable_dividends_other", "12010", "Taxable amount of dividends other than eligible dividends (included on line 12000)", "investment_income"),
    ("interest_income", "12100", "Interest and other investment income", "investment_income"),
    ("net_partnership_income", "12200", "Net partnership income (limited or non-active partners only)", "investment_income"),
    ("rdsp_income", "12500", "Registered disability savings plan (RDSP) income (box 131 of the T4A slip)", "other_items"),
    ("net_rental_income", "12600", "Net rental income (Form T776)", "rental_income"),
    ("taxable_capital_gains", "12700", "Taxable capital gains (Schedule 3)", "capital_gains"),
    ("support_payments_received", "12800", "Support payments received: taxable amount", "support_payments"),
    ("rrsp_income", "12900", "RRSP income (from all T4RSP slips)", "rrsp_fhsa"),
    ("fhsa_income", "12905", "Taxable FHSA income (T4FHSA slip)", "rrsp_fhsa"),
    ("fhsa_income_other", "12906", "Taxable FHSA income - other (T4FHSA slip)", "rrsp_fhsa"),
    ("other_income", "13000", "Other income", "other_items"),
    ("taxable_scholarships", "13010", "Taxable scholarships, fellowships, bursaries and artists' project grants", "tuition", "other_items"),
]

# Lines reported for information that are already included in another line.
INFORMATION_ONLY = {"taxable_dividends_other"}

SELF_EMPLOYMENT_INPUTS = [
    ("net_business_income", "13500", "Net business income"),
    ("net_professional_income", "13700", "Net professional income"),
    ("net_commission_income", "13900", "Net commission income"),
    ("net_farming_income", "14100", "Net farming income"),
    ("net_fishing_income", "14300", "Net fishing income"),
]

OTHER_PAYMENT_INPUTS = [
    ("workers_compensation", "14400", "Workers' compensation benefits (box 10 of the T5007 slip)", "government_benefits"),
    ("social_assistance", "14500", "Social assistance payments", "government_benefits"),
    ("net_federal_supplements", "14600", "Net federal supplements paid (box 21 of the T4A(OAS) slip)", "pension_income"),
]

NET_INCOME_DEDUCTIONS = [
    ("rpp_deduction", "20700", "Registered pension plan (RPP) deduction (box 20 of all T4 slips and box 032 of all T4A slips)", "employed", "pension_income"),
    ("rrsp_deduction", "20800", "RRSP deduction (Schedule 7)", "rrsp_fhsa"),
    ("fhsa_deduction", "20805", "FHSA deduction (Schedule 15)", "rrsp_fhsa"),
    ("split_pension_deduction", "21000", "Deduction for elected split-pension amount (Form T1032)", "pension_income"),
    ("union_dues", "21200", "Annual union, professional, or like dues (receipts and box 44 of all T4 slips)", "employed"),
    ("uccb_repayment", "21300", "Universal child care benefit (UCCB) repayment (box 12 of all RC62 slips)", "other_items"),
    ("child_care_expenses", "21400", "Child care expenses (Form T778)", "child_care_expenses"),
    ("disability_supports", "21500", "Disability supports deduction (Form T929)", "other_items"),
    ("business_investment_loss", "21700", "Business investment loss: allowable deduction", "other_items"),
    ("moving_expenses", "21900", "Moving expenses (Form T1-M)", "moving_expenses"),
    ("support_payments_made", "22000", "Support payments made: allowable deduction", "support_payments"),
    ("carrying_charges", "22100", "Carrying charges, interest expenses and other expenses", "investment_income"),
    ("cpp_self_employment_deduction", "22200", "Deduction for CPP or QPP contributions on self-employment income and other earnings (Schedule 8)", "self_employed"),
    ("cpp_enhanced_deduction", "22215", "Deduction for CPP or QPP enhanced contributions on employment income (Schedule 8)", "employed"),
    ("exploration_expenses", "22400", "Exploration and development expenses (Form T1229)", "other_items"),
    ("other_employment_expenses", "22900", "Other employment expenses (Guide T4044)", "employed"),
    ("clergy_residence", "23100", "Clergy residence deduction (Form T1223)", "other_items"),
    ("other_deductions", "23200", "Other deductions", "other_items"),
]

# Lines calculated on a schedule: 12700 (Schedule 3), 22200 and 22215 (Schedule 8).
FROM_SCHEDULES = {"taxable_capital_gains", "cpp_self_employment_deduction", "cpp_enhanced_deduction"}

TAXABLE_INCOME_DEDUCTIONS = [
    ("armed_forces_police_deduction", "24400", "Canadian Armed Forces personnel and police deduction (box 43 of all T4 slips)", "employed"),
    ("security_options_deduction", "24900", "Security options deductions (boxes 39, 41, 91 and 92 of all T4 slips or Form T1212)", "employed"),
    # line 25000 is calculated below
    ("limited_partnership_losses", "25100", "Limited partnership losses of other years", "other_items"),
    ("non_capital_losses", "25200", "Non-capital losses of other years", "other_items"),
    ("net_capital_losses", "25300", "Net capital losses of other years", "capital_gains"),
    ("cg_deduction_business_transfers", "25395", "Capital gains deduction for qualifying business transfers or qualifying cooperative conversions (Form T2048)", "capital_gains"),
    ("capital_gains_deduction", "25400", "Capital gains deduction (Form T657)", "capital_gains"),
    ("northern_residents_deduction", "25500", "Northern residents deductions (Form T2222)", "other_items"),
    ("additional_deductions", "25600", "Additional deductions", "other_items"),
]


def _names(rows):
    return [r[0] for r in rows]


def cells(data, situation=None):
    out = []

    # Step 2: Total income
    # Line 12700 comes from Schedule 3, forms/schedule_3.py.
    out += [_inp(n, line, text, *keys) for n, line, text, *keys in TOTAL_INCOME_INPUTS
            if n not in FROM_SCHEDULES]
    # Line 12010 is part of line 12000, so it is not added again.
    out.append(Cell("income_subtotal", "", "Lines 10100 to 13010 (line 21)",
                    _sum(*[n for n in _names(TOTAL_INCOME_INPUTS) if n not in INFORMATION_ONLY])))
    out += [_inp(n, line, text, "self_employed") for n, line, text in SELF_EMPLOYMENT_INPUTS]
    out.append(Cell("net_self_employment_income", "", "Net self-employment income (line 27)",
                    _sum(*_names(SELF_EMPLOYMENT_INPUTS)), flags="o"))
    out += [_inp(n, line, text, *keys) for n, line, text, *keys in OTHER_PAYMENT_INPUTS]
    out.append(Cell("other_payments", "14700", "Workers' compensation, social assistance and net federal supplements",
                    _sum(*_names(OTHER_PAYMENT_INPUTS)), flags="o"))
    out.append(Cell("total_income", "15000", "Total income",
                    _sum("income_subtotal", "net_self_employment_income", "other_payments")))

    # Step 3: Net income
    # Lines 22200 and 22215 come from Schedule 8, forms/schedule_8.py.
    out += [_inp(n, line, text, *keys) for n, line, text, *keys in NET_INCOME_DEDUCTIONS
            if n not in FROM_SCHEDULES]
    out.append(Cell("net_income_deductions", "23300", "Total deductions from total income",
                    _sum(*_names(NET_INCOME_DEDUCTIONS))))
    out.append(Cell("net_income_before_adjustments", "23400", "Net income before adjustments",
                    lambda cv: cv("total_income") - cv("net_income_deductions")))
    # Line 23500 is calculated on the Federal Worksheet, forms/t1_federal_ws.py.
    out.append(Cell("net_income", "23600", "Net income",
                    lambda cv: max(0, cv("net_income_before_adjustments") - cv("social_benefits_repayment"))))

    # Step 4: Taxable income
    out += [_inp(n, line, text, *keys) for n, line, text, *keys
            in TAXABLE_INCOME_DEDUCTIONS[:2]]
    # Line 25000: the amount from line 14700 if line 14600 is blank; otherwise
    # from the Federal Worksheet, entered by hand for now.
    out.append(_inp("other_payments_deduction_worksheet", "",
                    "Line 25000 from the Federal Worksheet (only if you have net federal supplements on line 14600)",
                    "pension_income"))
    out.append(Cell("other_payments_deduction", "25000", "Other payments deduction",
                    lambda cv: cv("other_payments") if cv("net_federal_supplements") == 0
                    else cv("other_payments_deduction_worksheet"), flags="o"))
    out += [_inp(n, line, text, *keys) for n, line, text, *keys
            in TAXABLE_INCOME_DEDUCTIONS[2:]]
    taxable_deductions = _names(TAXABLE_INCOME_DEDUCTIONS) + ["other_payments_deduction"]
    out.append(Cell("taxable_income_deductions", "25700", "Total deductions from net income",
                    _sum(*taxable_deductions)))
    out.append(Cell("taxable_income", "26000", "Taxable income",
                    lambda cv: max(0, cv("net_income") - cv("taxable_income_deductions"))))
    return out
