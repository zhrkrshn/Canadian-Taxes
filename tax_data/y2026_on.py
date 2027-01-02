"""Ontario tax figures for the 2026 tax year (Form ON428).

Sources (read 2027-01-02, see docs/SOURCES.md):
  [R]   CRA, "Current year tax rates and income brackets (2026)", Ontario table
        https://www.canada.ca/en/revenue-agency/services/tax/individuals/tax-rates-brackets/current-year.html
  [OFS] Ontario Ministry of Finance, 2026 Fall Statement, "Descriptions of Tax
        Provisions" and "Summary of 2026 Indexed Amounts for Ontario
        Non-Refundable Tax Credits"
        https://budget.ontario.ca/2026/fallstatement/provisions.html
  [TD1] CRA, Form TD1ON, 2026 Ontario Personal Tax Credits Return
        https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/td1on/td1on-26e.pdf
  [P]   CRA, T4127 Payroll Deductions Formulas, 122nd edition (January 1, 2026),
        Ontario factors V1 (surtax), V2 (health premium) and S (tax reduction)
        https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/payroll-deductions-t4127-payroll-deductions-formulas/t4127-jan-122nd-edition-effective-january-1-2026/t4127-jan-payroll-deductions-formulas-computer-programs.html
  [F25] CRA, Form ON428 (5006-C), 2025. Used only for the form's layout and for
        figures marked as such; re-check against the 2026 form when published.
"""

YEAR = 2026

# Part A. [R] "Ontario rate: 2026"; matches [P] Table 8.1 (ON, A and V rows).
BRACKETS = [
    (0, 0.0505),
    (53_891, 0.0915),
    (107_785, 0.1116),
    (150_000, 0.1216),
    (220_000, 0.1316),
]

# Part B. Credit rate: [OFS] "5.05 per cent" for each credit.
CREDIT_RATE = 0.0505
BASIC_PERSONAL_AMOUNT = 12_989                 # [OFS], [TD1], [P] Table 8.2
AGE_AMOUNT = 6_342                             # [OFS], [TD1]
AGE_AMOUNT_THRESHOLD = 47_210                  # [OFS], [TD1]
AGE_AMOUNT_REDUCTION_RATE = 0.15               # [OFS] "15 per cent of the individual's net income above $47,210"
SPOUSE_AMOUNT_MAX = 11_029                     # [OFS], [TD1]
SPOUSE_AMOUNT_BASE = 12_132                    # [OFS] "fully phased out when ... net income reaches $12,132"
ELIGIBLE_DEPENDANT_MAX = 11_029                # [OFS], [TD1]
ELIGIBLE_DEPENDANT_BASE = 12_132               # [OFS]
PENSION_INCOME_AMOUNT_MAX = 1_796              # [OFS], [TD1]
DISABILITY_AMOUNT = 10_494                     # [OFS], [TD1]
ADOPTION_EXPENSES_MAX = 15_846                 # [OFS], per child
MEDICAL_EXPENSE_NET_INCOME_CEILING = 2_940     # [OFS]
MEDICAL_EXPENSE_NET_INCOME_RATE = 0.03         # [OFS]
DONATION_RATE_FIRST_200 = 0.0505               # [OFS] "5.05 per cent of the first $200"
DONATION_RATE_OVER_200 = 0.1116                # [OFS] "11.16 per cent on the part ... above $200"
DONATION_LOW_RATE_LIMIT = 200                  # [OFS]

# Part C.
# Surtax on Ontario tax: [P] factor V1.
SURTAX = [(5_818, 0.20), (7_446, 0.36)]
# Ontario tax reduction: [OFS] and [P] factor S: basic $300 plus $554 per
# dependent child aged 18 or under and per dependant with a disability; the
# reduction is twice that total minus Ontario tax.
TAX_REDUCTION_BASIC = 300
TAX_REDUCTION_PER_DEPENDANT = 554
TAX_REDUCTION_MULTIPLIER = 2                   # [P] "2 x ($300 + Y)"; [F25] line 78
# Community food program donation tax credit for farmers: [OFS] "up to 25 per
# cent"; [F25] line 87 "multiplied by 25%".
FARMER_FOOD_DONATION_RATE = 0.25

# Ontario health premium: [P] factor V2 (same chart as [F25] line 89).
# Each row: (taxable income above, premium at that point, rate, premium cap).
HEALTH_PREMIUM = [
    (20_000, 0, 0.06, 300),
    (36_000, 300, 0.06, 450),
    (48_000, 450, 0.25, 600),
    (72_000, 600, 0.25, 750),
    (200_000, 750, 0.25, 900),
]

# Low-income individuals and families tax (LIFT) credit, Schedule ON428-A.
# [OFS]: "5.05 per cent of their employment income, to a maximum of $875. The
# amount claimed is reduced by 5 per cent of the greater of adjusted individual
# net income over $32,500, and adjusted family net income over $65,000."
# Same figures as the 2025 Schedule ON428-A.
LIFT_RATE = 0.0505
LIFT_MAX = 875
LIFT_INDIVIDUAL_THRESHOLD = 32_500
LIFT_FAMILY_THRESHOLD = 65_000
LIFT_REDUCTION_RATE = 0.05

# Worksheet ON428.
#   [ODTC] Ontario, "Ontario dividend tax credit", rate table (updated 2026-04-27)
#          https://www.ontario.ca/page/ontario-dividend-tax-credit
#   [OB]   Ontario, 2026 Budget, Annex: the non-eligible rate falls to 1.9863%
#          only from January 1, 2027.  https://budget.ontario.ca/2026/annex.html
# Line 58185, Ontario caregiver amount, per dependant: [OFS] maximum $6,122,
# reduced by the dependant's net income above $20,944, gone at $27,066.
CAREGIVER_MAX = 6_122
CAREGIVER_BASE = 27_066
# Lines 58440 and 58480, disability supplement for people under 18: [OFS]
# maximum $6,121, reduced by child and attendant care expenses over $3,585.
DISABILITY_SUPPLEMENT_MAX = 6_121
DISABILITY_CARE_EXPENSE_THRESHOLD = 3_585
# Line 58729, medical expenses for other dependants: [OFS] maximum per dependant.
MEDICAL_OTHER_DEPENDANT_MAX = 15_846
# Line 61520, Ontario dividend tax credit, as a share of the taxable amount of
# dividends: [ODTC] 2020 to 2026, 10.0% eligible and 2.9863% other; [OB].
DIVIDEND_CREDIT_ELIGIBLE = 0.10
DIVIDEND_CREDIT_OTHER = 0.029863

# ---------------------------------------------------------------------------
# Form ON479, Ontario credits (refundable). Layout from the 2025 Form ON479,
# Worksheet ON479 and Schedule ON479-A [F479-25]. More sources (read 2027-01-02):
#   [OPC] ontario.ca, "Political contribution tax credit for individuals"
#         (updated March 17, 2026): 2026 tiers and maximum credit
#   [OSC] ontario.ca, "Ontario Seniors Care at Home Tax Credit"
#   [OFT] ontario.ca, "Ontario Fertility Treatment Tax Credit"
#   [OST] ontario.ca, "Ontario Seniors' Public Transit Tax Credit"
#   [OCC] ontario.ca, "Ontario Child Care Tax Credit" (CARE) rate table
# ---------------------------------------------------------------------------

# [OFT] "25% of eligible expenses, up to $20,000, for a maximum tax credit of $5,000"
FERTILITY_RATE = 0.25
FERTILITY_MAX_CREDIT = 5_000

# [OSC] 25% of expenses, maximum $1,500, reduced by 5% of family net income over
# $35,000; you or your spouse or common-law partner turned 70 or older in the year.
SENIORS_CARE_RATE = 0.25
SENIORS_CARE_MAX = 1_500
SENIORS_CARE_THRESHOLD = 35_000
SENIORS_CARE_REDUCTION_RATE = 0.05
SENIORS_CARE_AGE = 70

# [OST] up to $3,000 of expenses, credit up to $450 (15%); 65 or older on the
# last day of the previous tax year.
SENIORS_TRANSIT_RATE = 0.15
SENIORS_TRANSIT_MAX_EXPENSES = 3_000
SENIORS_TRANSIT_AGE_PREVIOUS_YEAR = 65

# [OPC] "75% on the first $509.42 ... 50% on the portion ... between $509.42 and
# $1,698.08 ... 33.33% on the portion between $1,698.08 and $3,863.33 ... The
# maximum credit is $1,698.08."
POLITICAL_CONTRIBUTION_TIERS = [(0, 0.75), (509.42, 0.50), (1_698.08, 0.3333)]
POLITICAL_CONTRIBUTION_MAX = 1_698.08

# [F479-25] line 17: 5% of Ontario focused flow-through share expenses (Form T1221).
FLOW_THROUGH_RATE = 0.05

# [OCC] and [F479-25] Schedule ON479-A: rate on the child care expenses deduction
# by family adjusted income: 75% up to $20,000, then 2 points less for each
# $2,500 (or part) to $40,000, each $5,000 to $60,000, each $3,600 to $150,000;
# 0% above $150,000.
CARE_RATE_BANDS = [(20_000, 0.75, 0), (40_000, 0.75, 2_500), (60_000, 0.59, 5_000), (150_000, 0.51, 3_600)]
