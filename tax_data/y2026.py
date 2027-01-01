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
