# Sources

Every rate, amount and form line in this project comes from an official
government source. Record each source here, with the date it was read, when the
figures are added.

## To be consulted

| Topic | Publisher | Where |
| --- | --- | --- |
| Federal and provincial/territorial tax rates and brackets | CRA | canada.ca: "Canadian income tax rates for individuals – current and previous years" |
| 2026 T1 forms and schedules (5000-R, Schedule 1, provincial 428 forms) | CRA | canada.ca: "General income tax and benefit package" for 2026 |
| Indexed amounts (basic personal amount, credit amounts) for 2026 | CRA | canada.ca: "Indexation of the personal income tax and benefit amounts" |
| Quebec provincial tax (TP-1 return) | Revenu Québec | revenuquebec.ca — Quebec residents file a separate provincial return |

## Recorded

| Figures | Source | Read on | Used in |
| --- | --- | --- | --- |
| 2026 federal tax brackets and rates (14%, 20.5%, 26%, 29%, 33%) | CRA, [Current year tax rates and income brackets (2026)](https://www.canada.ca/en/revenue-agency/services/tax/individuals/tax-rates-brackets/current-year.html) | 2027-01-01 (page dated 2027-01-01) | `tax_data/y2026.py` |
| 2026 bracket thresholds (cross-check); 2026 non-refundable credit amounts (basic personal, age, caregiver, disability, Canada employment, adoption, medical expense ceiling) | CRA, [Indexation adjustment for personal income tax and benefit amounts](https://www.canada.ca/en/revenue-agency/services/tax/individuals/frequently-asked-questions-individuals/adjustment-personal-income-tax-benefit-amounts.html) | 2027-01-01 | `tax_data/y2026.py` |
| 14% non-refundable credit rate for 2026; basic personal amount phase-out range; pension, home buyers', home accessibility, volunteer firefighter and search-and-rescue maximums; worked example used in tests | Department of Finance, [Report on the Impact of Reducing the Lowest Marginal Personal Income Tax Rate on Non-Refundable Tax Credits](https://www.canada.ca/en/department-finance/services/publications/report-impact-reducing-lowest-marginal-personal-income-tax-rate-non-refundable-tax-credits.html) (June 2026) | 2027-01-01 | `tax_data/y2026.py`, `tests/test_federal_credits.py` |
| T1 Steps 2 to 4: line numbers, wording and arithmetic for total income (15000), net income (23600) and taxable income (26000) | CRA, [5000-R T1 Income Tax and Benefit Return, 2025](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5000-r.html) e-text (2026 not yet published) | 2027-01-02 | `forms/t1.py` |
| Layout of the line 30000 and line 30100 calculations; 15% age amount reduction rate | CRA, [5000-D1 Federal Worksheet, 2025](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5000-d1.html) (2026 not yet published) | 2027-01-01 | `tax_data/credits.py` |

## Open items

- Re-check the 15% age amount reduction rate and the basic personal amount
  calculation against the 2026 Federal Worksheet (5000-D1) when it is published.
- Re-check `forms/t1.py` against the 2026 return (5000-R) when it is published.
- Lines 23500 (social benefits repayment) and 25000 with net federal supplements
  come from Federal Worksheet calculations that are not built yet; they are
  entered by hand for now.
- The Top-Up Tax Credit (line 34990, 2025 to 2030) is not yet included; its 2026
  calculation will come from the 2026 Federal Worksheet.

Note: canada.ca refuses plain HTTP clients such as curl; read it with a browser
(for example headless Chromium through Playwright).
