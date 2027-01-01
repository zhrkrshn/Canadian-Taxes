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
| 2026 bracket thresholds (cross-check) | CRA, [Indexation adjustment for personal income tax and benefit amounts](https://www.canada.ca/en/revenue-agency/services/tax/individuals/frequently-asked-questions-individuals/adjustment-personal-income-tax-benefit-amounts.html) | 2027-01-01 | `tax_data/y2026.py` |

Note: canada.ca refuses plain HTTP clients such as curl; read it with a browser
(for example headless Chromium through Playwright).
