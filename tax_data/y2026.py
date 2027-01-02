"""Tax figures for the 2026 tax year (returns filed in 2027).

Sources (both read 2027-01-01, see docs/SOURCES.md):
  [R] CRA, "Current year tax rates and income brackets (2026)"
      https://www.canada.ca/en/revenue-agency/services/tax/individuals/tax-rates-brackets/current-year.html
  [I] CRA, "Indexation adjustment for personal income tax and benefit amounts"
      https://www.canada.ca/en/revenue-agency/services/tax/individuals/frequently-asked-questions-individuals/adjustment-personal-income-tax-benefit-amounts.html
"""

YEAR = 2026

# Federal income tax rates on taxable income, as (bracket starts above, rate).
# [R] "Federal rate: 2026" table; thresholds also match [I] "Tax bracket thresholds".
#   $0          to $58,523     14%
#   $58,523.01  to $117,045    20.5%
#   $117,045.01 to $181,440    26%
#   $181,440.01 to $258,482    29%
#   $258,482.01 and up         33%
FEDERAL_BRACKETS = [
    (0, 0.14),
    (58_523, 0.205),
    (117_045, 0.26),
    (181_440, 0.29),
    (258_482, 0.33),
]


# ---------------------------------------------------------------------------
# Federal non-refundable tax credits
#
# More sources (read 2027-01-01, see docs/SOURCES.md):
#   [F]  Department of Finance, "Report on the Impact of Reducing the Lowest
#        Marginal Personal Income Tax Rate on Non-Refundable Tax Credits" (June 2026)
#        https://www.canada.ca/en/department-finance/services/publications/report-impact-reducing-lowest-marginal-personal-income-tax-rate-non-refundable-tax-credits.html
#   [W25] CRA, 5000-D1 Federal Worksheet, 2025 (the 2026 version is not yet
#        published). Used for how a calculation is laid out, and for a figure only
#        where no 2026 source was found; each such figure is marked to re-check.
# ---------------------------------------------------------------------------

# Rate applied to the total of the credit amounts. [F]: "The credit rate applied to
# most non-refundable tax credits ... is legislatively based on the lowest personal
# income tax rate (14 per cent in 2026)."
NON_REFUNDABLE_CREDIT_RATE = 0.14

# Line 30000, basic personal amount. [I] and [F] footnote 1: a minimum amount
# available to everyone plus a supplement that phases out between the start of the
# 29% bracket and the start of the 33% bracket. The straight-line phase-out follows
# the layout of the [W25] line 30000 calculation.
BPA_BASE = 14_829                  # [I], [F]
BPA_SUPPLEMENT = 1_623             # [I], [F]
BPA_MAX = 16_452                   # [I], [F]: BPA_BASE + BPA_SUPPLEMENT
BPA_PHASE_OUT_START = FEDERAL_BRACKETS[3][0]   # 181,440, start of the 29% bracket
BPA_PHASE_OUT_END = FEDERAL_BRACKETS[4][0]     # 258,482, start of the 33% bracket

# Line 30100, age amount (65 or older at the end of the year). [I].
AGE_AMOUNT = 9_208
AGE_AMOUNT_THRESHOLD = 46_432
# Rate at which the age amount falls as net income exceeds the threshold.
# From [W25] line 30100, line 5 ("Applicable rate 15%"). Re-check against the
# 2026 Federal Worksheet when it is published.
AGE_AMOUNT_REDUCTION_RATE = 0.15

# Other amounts from [I] "Amounts relating to non-refundable tax credits".
# Line numbers in these comments are from the 2025 return (5000-R).
CANADA_EMPLOYMENT_AMOUNT = 1_501               # line 31260, maximum
CAREGIVER_AMOUNT_CHILD = 2_740                 # children under 18, dependent spouse, eligible dependant
CAREGIVER_AMOUNT_INFIRM_18_PLUS = 8_773        # other infirm dependants 18 or older, maximum
CAREGIVER_NET_INCOME_THRESHOLD = 20_601
DISABILITY_AMOUNT = 10_341                     # line 31600
DISABILITY_SUPPLEMENT_CHILD = 6_032            # maximum supplement for children
DISABILITY_CARE_EXPENSE_THRESHOLD = 3_533      # child care and attendant care expenses
ADOPTION_EXPENSES_MAX = 19_972                 # line 31300, per adoption
MEDICAL_EXPENSE_NET_INCOME_CEILING = 2_890     # line 33099: lesser of this and 3% of net income
MEDICAL_EXPENSE_NET_INCOME_RATE = 0.03         # [I] "(3% of net income ceiling)", [F] Table 2

# Fixed amounts from [F] Table 2, "Maximum Credit Amount (2026)".
PENSION_INCOME_AMOUNT_MAX = 2_000              # line 31400
HOME_BUYERS_AMOUNT_MAX = 10_000                # line 31270
HOME_ACCESSIBILITY_EXPENSES_MAX = 20_000       # line 31285
VOLUNTEER_FIREFIGHTERS_AMOUNT = 6_000          # line 31220
SEARCH_AND_RESCUE_VOLUNTEERS_AMOUNT = 6_000    # line 31240

# Not yet included: the Top-Up Tax Credit (line 34990), which [F] says applies
# for 2025 to 2030. Its 2026 calculation will come from the 2026 Federal Worksheet.


# ---------------------------------------------------------------------------
# Step 6: Refund or balance owing
# ---------------------------------------------------------------------------

# Line 46900, eligible educator school supply tax credit: 25% of supplies
# expenses (line 46800), up to $1,000 of expenses. From the 2025 return
# (5000-R, line 161). No 2026 source found yet; re-check against the 2026 return.
EDUCATOR_SUPPLY_EXPENSES_MAX = 1_000
EDUCATOR_SUPPLY_CREDIT_RATE = 0.25


# ---------------------------------------------------------------------------
# Federal Worksheet (5000-D1)
# ---------------------------------------------------------------------------

# Lines 31600 and 31800, disability supplement for people under 18: maximum
# DISABILITY_SUPPLEMENT_CHILD, reduced by child care and attendant care expenses
# over DISABILITY_CARE_EXPENSE_THRESHOLD (both above, from [I]).

# Line 40425, federal dividend tax credit for dividends not shown on a slip,
# as a share of the taxable amount. From [W25] line 40425 (the same rates appear
# in CRA's 2019 guide). No 2026 source yet; re-check against the 2026 worksheet.
DIVIDEND_CREDIT_ELIGIBLE = 0.150198
DIVIDEND_CREDIT_OTHER = 0.090301

# Line 41000, federal political contribution tax credit: 75% of the first $400,
# 50% of the next $350, 33.33% of the rest, maximum $650 (reached at $1,275).
# From [W25] line 41000; re-check against the 2026 worksheet.
POLITICAL_CONTRIBUTION_TIERS = [(0, 0.75), (400, 0.50), (750, 0.3333)]
POLITICAL_CONTRIBUTION_CREDIT_MAX = 650
POLITICAL_CONTRIBUTION_FOR_MAX = 1_275

# Line 23500, social benefits repayment (OAS part). Threshold from [I] "Old age
# security repayment threshold" ($95,323 for 2026). The 15% rate is from [W25]
# line 23500, line 18; re-check against the 2026 worksheet.
OAS_REPAYMENT_THRESHOLD = 95_323
OAS_REPAYMENT_RATE = 0.15

# Line 45200, refundable medical expense supplement. Amounts from [I]
# "Refundable medical expense supplement" (2026 column). The 25% and 5% rates
# are from [W25] line 45200, lines 12 and 15; re-check against the 2026 worksheet.
MEDICAL_SUPPLEMENT_MAX = 1_534
MEDICAL_SUPPLEMENT_MIN_EARNINGS = 4_478
MEDICAL_SUPPLEMENT_FAMILY_THRESHOLD = 33_960
MEDICAL_SUPPLEMENT_RATE = 0.25
MEDICAL_SUPPLEMENT_REDUCTION_RATE = 0.05

# ---------------------------------------------------------------------------
# CPP contributions (Schedule 8) and EI premiums (Form T2204)
#
# [T4127] CRA, T4127 Payroll Deductions Formulas, 122nd edition (January 1,
#         2026), chapter 8 tables for CPP and EI. [S8-25] and [T2204-25], the
#         2025 Schedule 8 and Form T2204, for the layout and the $2,000 rule.
# ---------------------------------------------------------------------------

# [T4127] "CPP (Canada except QC) 74,600.00 3,500.00 71,100.00 0.0595 4,230.45";
# base 0.0495 (maximum 3,519.45); first additional 0.0100 (711.00); second
# additional 0.0400 on earnings from 74,600 to 85,000 (416.00).
CPP_YMPE = 74_600
CPP_YAMPE = 85_000
CPP_BASIC_EXEMPTION = 3_500
CPP_BASE_RATE = 0.0495
CPP_FIRST_ADDITIONAL_RATE = 0.01
CPP_SECOND_ADDITIONAL_RATE = 0.04

# [T4127] "Canada except QC 68,900.00 0.0163 ... 1,123.07"
EI_MAX_INSURABLE_EARNINGS = 68_900
EI_RATE = 0.0163
# [T2204-25] premiums are refunded, not claimed, on insurable earnings of $2,000 or less.
EI_MIN_INSURABLE_EARNINGS = 2_000

# ---------------------------------------------------------------------------
# Schedule 9, donations and gifts. Layout from the 2025 Schedule 9 [S9-25].
# [F] "Only the first $200 of an individual's charitable donation claim is
# subject to the lowest income tax rate": 14% for 2026 ([R]). The rates above
# $200 are the 29% and 33% bracket rates ([R]); 33% applies to the part of the
# claim matching taxable income above the start of the 33% bracket. The 75% of
# net income limit is from [S9-25] and CRA's line 34900 page.
# ---------------------------------------------------------------------------
DONATION_LOW_RATE_LIMIT = 200
DONATION_RATE_FIRST_200 = FEDERAL_BRACKETS[0][1]
DONATION_RATE_OVER_200 = 0.29
DONATION_RATE_TOP = FEDERAL_BRACKETS[-1][1]
DONATION_TOP_THRESHOLD = FEDERAL_BRACKETS[-1][0]
DONATION_NET_INCOME_LIMIT = 0.75
DONATION_CAPITAL_GIFT_RATE = 0.25

# Schedule 11: at most $5,000 of the current year's tuition amount can be
# transferred ([S11-25] line 21, "maximum $5,000"; not indexed). Re-check
# against the 2026 schedule.
TUITION_TRANSFER_MAX = 5_000

# Schedule 3: capital gains inclusion rate. [S3-25] line 23 "Inclusion rate 50%".
# CRA (January 31, 2025) administers "the currently enacted capital gains
# inclusion rate of one-half"; the proposed increase to two-thirds from 2026 was
# cancelled (Department of Finance, September 2026 backgrounder: "cancelling the
# proposed increase in the capital gains inclusion rate").
CAPITAL_GAINS_INCLUSION_RATE = 0.5

# ---------------------------------------------------------------------------
# Schedule 6, Canada workers benefit. Amounts from [I] "Federal Canada Workers
# Benefit (CWB)" and "CWB disability supplement", 2026 column. The 27% phase-in
# and 15% (7.5%) phase-out rates are from the 2025 Schedule 6 [S6-25]; re-check
# against the 2026 schedule.
# ---------------------------------------------------------------------------
CWB_MIN_WORKING_INCOME = 3_000
CWB_RATE = 0.27
CWB_MAX_SINGLE = 1_665
CWB_MAX_FAMILY = 2_869
CWB_THRESHOLD_SINGLE = 27_392
CWB_THRESHOLD_FAMILY = 31_251
CWB_REDUCTION_RATE = 0.15
CWB_SECONDARY_EARNER_EXEMPTION = 16_714
CWB_DISABILITY_MIN_WORKING_INCOME = 1_150
CWB_DISABILITY_MAX = 860
CWB_DISABILITY_THRESHOLD_SINGLE = 38_495
CWB_DISABILITY_THRESHOLD_FAMILY = 50_377
CWB_DISABILITY_REDUCTION_RATE_SPOUSE_DTC = 0.075
