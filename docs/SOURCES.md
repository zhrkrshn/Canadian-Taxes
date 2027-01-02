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
| T1 Step 5 (Parts A, B and C): line numbers, wording and arithmetic from federal tax on taxable income to net federal tax (42000); Canada employment amount rule (lesser of the maximum and lines 10100 plus 10400); age amount for people 65 or older at year end | CRA, [5000-R T1 Income Tax and Benefit Return, 2025](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5000-r.html) e-text (2026 not yet published) | 2027-01-02 | `forms/t1_federal_tax.py` |
| T1 Step 6: line numbers, wording and arithmetic from total payable (43500) to refund (48400) or balance owing (48500); educator school supply credit (25% of up to $1,000) | CRA, [5000-R T1 Income Tax and Benefit Return, 2025](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5000-r.html) e-text (2026 not yet published) | 2027-01-02 | `forms/t1_refund.py`, `tax_data/y2026.py` |
| 2026 Ontario tax brackets and rates | CRA, [Current year tax rates and income brackets (2026)](https://www.canada.ca/en/revenue-agency/services/tax/individuals/tax-rates-brackets/current-year.html), Ontario table | 2027-01-02 | `tax_data/y2026_on.py` |
| 2026 Ontario credit rate (5.05%), indexed credit amounts, medical expense ceiling ($2,940), donation rates, tax reduction amounts ($300, $554), farmer food donation rate, LIFT credit description | Ontario Ministry of Finance, [2026 Fall Statement: Descriptions of Tax Provisions](https://budget.ontario.ca/2026/fallstatement/provisions.html) | 2027-01-02 | `tax_data/y2026_on.py` |
| 2026 Ontario basic personal, age, pension, disability and spouse amounts (cross-check) | CRA, [Form TD1ON, 2026](https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/td1on/td1on-26e.pdf) | 2027-01-02 | `tax_data/y2026_on.py` |
| 2026 Ontario surtax thresholds ($5,818 at 20%, $7,446 at 36%), health premium chart, tax reduction formula | CRA, [T4127 Payroll Deductions Formulas, 122nd edition (January 1, 2026)](https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/payroll-deductions-t4127-payroll-deductions-formulas/t4127-jan-122nd-edition-effective-january-1-2026/t4127-jan-payroll-deductions-formulas-computer-programs.html), Ontario factors V1, V2 and S; July 2026 edition for the basic amount and surtax table | 2027-01-02 | `tax_data/y2026_on.py` |
| 2026 LIFT credit figures (5.05%, $875, $32,500, $65,000, 5%) | Ontario Ministry of Finance, [2026 Fall Statement: Descriptions of Tax Provisions](https://budget.ontario.ca/2026/fallstatement/provisions.html) | 2027-01-02 | `tax_data/y2026_on.py` |
| Schedule ON428-A layout: employment income, adjusted net income and family net income | CRA, [Schedule ON428-A (5006-A), 2025](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5006-a.html) e-text (2026 not yet published) | 2027-01-02 | `forms/on428a.py` |
| 2026 Worksheet ON428 figures: caregiver ($6,122, $20,944, $27,066), disability supplement ($6,121, $3,585), medical expenses for other dependants ($15,846) | Ontario Ministry of Finance, [2026 Fall Statement: Descriptions of Tax Provisions](https://budget.ontario.ca/2026/fallstatement/provisions.html) | 2027-01-02 | `tax_data/y2026_on.py` |
| 2026 Ontario dividend tax credit rates (10.0% eligible, 2.9863% other) | Ontario, [Ontario dividend tax credit](https://www.ontario.ca/page/ontario-dividend-tax-credit) (updated 2026-04-27); [2026 Ontario Budget, Annex](https://budget.ontario.ca/2026/annex.html) (other-dividend rate changes only from 2027) | 2027-01-02 | `tax_data/y2026_on.py` |
| Worksheet ON428 layout (lines 58185, 58440, 58480, 58729, 61520) | CRA, [Worksheet ON428 (5006-D), 2025](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5006-d.html) e-text (2026 not yet published) | 2027-01-02 | `forms/on428_ws.py` |
| ON428 layout and line numbers | CRA, [Form ON428 (5006-C), 2025](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5006-c.html) e-text (2026 not yet published) | 2027-01-02 | `forms/on428.py` |
| Federal Worksheet lines 31400, 31600, 31800, 33199, 40425 and 41000: layout; dividend tax credit rates for dividends without a slip (15.0198%, 9.0301%); political contribution credit tiers (75%, 50%, 33.33%, maximum $650) | CRA, [5000-D1 Federal Worksheet, 2025](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5000-d1.html) (2026 not yet published) | 2027-01-02 | `forms/t1_federal_ws.py`, `tax_data/y2026.py` |
| 2026 OAS repayment threshold ($95,323); refundable medical expense supplement maximum ($1,534), minimum earnings ($4,478) and family income threshold ($33,960) | CRA, [Indexation adjustment for personal income tax and benefit amounts](https://www.canada.ca/en/revenue-agency/services/tax/individuals/frequently-asked-questions-individuals/adjustment-personal-income-tax-benefit-amounts.html) | 2027-01-01 | `tax_data/y2026.py` |
| Lines 23500 and 45200: layout; OAS repayment rate (15%); supplement rates (25%, 5%) | CRA, [5000-D1 Federal Worksheet, 2025](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5000-d1.html) (2026 not yet published) | 2027-01-02 | `forms/t1_federal_ws.py`, `tax_data/y2026.py` |
| 2026 disability amount ($10,341), supplement for under 18 ($6,032) and care expense threshold ($3,533) | CRA, [Indexation adjustment for personal income tax and benefit amounts](https://www.canada.ca/en/revenue-agency/services/tax/individuals/frequently-asked-questions-individuals/adjustment-personal-income-tax-benefit-amounts.html) | 2027-01-01 | `tax_data/y2026.py` |
| 2026 CPP figures (maximum pensionable earnings $74,600, additional maximum $85,000, basic exemption $3,500, rates 4.95% base, 1% first additional, 4% second additional) and EI figures (maximum insurable earnings $68,900, rate 1.63%, maximum premium $1,123.07) | CRA, [T4127 Payroll Deductions Formulas, 122nd edition (January 1, 2026)](https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/payroll-deductions-t4127-payroll-deductions-formulas/t4127-jan-122nd-edition-effective-january-1-2026/t4127-jan-payroll-deductions-formulas-computer-programs.html), chapter 8 tables | 2027-01-02 | `tax_data/y2026.py` |
| Schedule 8 (lines 22200, 22215, 30800, 31000, 42100, 44800): layout of Parts 2 to 5, proration by months, the 83.1933% base share | CRA, [Schedule 8 (5000-S8), 2025](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5000-s8.html) e-text (2026 not yet published) | 2027-01-02 | `forms/schedule_8.py` |
| Form T2204 (lines 31200, 45000): layout; premiums on insurable earnings of $2,000 or less are refunded; overpayments of $1 or less are not | CRA, [T2204 Employee Overpayment of Employment Insurance Premiums, 2025](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/t2204.html); [Line 31200](https://www.canada.ca/en/revenue-agency/services/tax/individuals/topics/about-your-tax-return/tax-return/completing-a-tax-return/deductions-credits-expenses/line-31200-employment-insurance-premiums-through-employment.html) | 2027-01-02 | `forms/schedule_8.py` |
| Schedule 9 (line 34900): layout, the 75% of net income limit, 25% of gifts of capital property; federal rates on the first $200 (lowest rate) and above (29%, or 33% on the part matching taxable income in the top bracket) | CRA, [Schedule 9 (5000-S9), 2025](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5000-s9.html) e-text and [Line 34900: how much you can claim](https://www.canada.ca/en/revenue-agency/services/tax/individuals/topics/about-your-tax-return/tax-return/completing-a-tax-return/deductions-credits-expenses/line-34900-donations-gifts/how-much-claim.html); Department of Finance report above ("Only the first $200 ... is subject to the lowest income tax rate"); 2026 rates and top bracket from the CRA rates page | 2027-01-02 | `forms/schedule_9.py`, `tax_data/y2026.py` |
| Schedule 11 (lines 32300, 45350, 32700): layout; claim limited to the amount that brings federal tax to zero (taxable income, or tax on taxable income divided by the lowest rate above the first bracket, minus lines 30000 to 31800); Canada training credit of the lesser of 50% of fees and the limit on the notice of assessment; transfer of at most $5,000 | CRA, [Schedule 11 (5000-S11), 2025](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5000-s11.html) e-text (2026 not yet published) | 2027-01-02 | `forms/schedule_11.py` |
| Schedule 3 (line 12700): layout of Parts 3 to 5; inclusion rate of one-half | CRA, [Schedule 3 (5000-S3), 2025](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5000-s3.html) e-text (line 23 "Inclusion rate 50%"); CRA, [Update on the CRA's administration of the proposed capital gains taxation changes](https://www.canada.ca/en/revenue-agency/news/newsroom/tax-tips/tax-tips-2025/update-cra-administration-proposed-capital-gains-taxation-changes.html) ("the currently enacted capital gains inclusion rate of one-half"); Department of Finance, [Productivity Mega Deduction backgrounder (September 2026)](https://www.canada.ca/en/department-finance/news/2026/09/government-of-canada-introduces-new-productivity-mega-deduction-to-boost-canadas-advantage-as-the-most-competitive-g7-country-for-new-business-inve.html) ("cancelling the proposed increase in the capital gains inclusion rate") | 2027-01-02 | `forms/schedule_3.py`, `tax_data/y2026.py` |
| 2026 Canada workers benefit amounts (working income threshold $3,000; maximum $1,665 single, $2,869 family; phase-out from $27,392 single, $31,251 family; secondary earner exemption $16,714) and disability supplement ($1,150; $860; $38,495; $50,377) | CRA, [Indexation adjustment for personal income tax and benefit amounts](https://www.canada.ca/en/revenue-agency/services/tax/individuals/frequently-asked-questions-individuals/adjustment-personal-income-tax-benefit-amounts.html) | 2027-01-02 | `tax_data/y2026.py` |
| Schedule 6 (lines 45300, 41500): layout; eligibility conditions; phase-in rate 27%; phase-out rates 15% (7.5% for the supplement when the spouse is also eligible for the DTC) | CRA, [Schedule 6 (5000-S6), 2025](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5000-s6.html) e-text (2026 not yet published) | 2027-01-02 | `forms/schedule_6.py`, `tax_data/y2026.py` |
| Form ON479 (line 47900), Worksheet ON479 and Schedule ON479-A: layout; fertility credit 25% (maximum $5,000); seniors care at home 25% (maximum $1,500), reduced by 5% over $35,000; seniors' transit 15% of up to $3,000; flow-through 5%; CARE rate table | CRA, [Form ON479 (5006-TC)](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5006-tc.html), [Worksheet ON479 (5006-D1)](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5006-d1.html) and [Schedule ON479-A (5006-TCA)](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5006-tca.html), 2025 e-text; ontario.ca pages for the [fertility treatment](https://www.ontario.ca/page/ontario-fertility-treatment-tax-credit), [seniors care at home](https://www.ontario.ca/page/ontario-seniors-care-home-tax-credit), [seniors' public transit](https://www.ontario.ca/page/ontario-seniors-public-transit-tax-credit) and [child care (CARE)](https://www.ontario.ca/page/ontario-child-care-tax-credit) credits | 2027-01-02 | `forms/on479.py`, `tax_data/y2026_on.py` |
| 2026 Ontario political contribution credit: 75% of the first $509.42, 50% to $1,698.08, 33.33% to $3,863.33, maximum $1,698.08 | Ontario, [Political contribution tax credit for individuals](https://www.ontario.ca/page/political-contribution-tax-credit-individuals) (updated March 17, 2026) | 2027-01-02 | `tax_data/y2026_on.py` |
| Schedule 5 (lines 30300, 30400, 30425, 30450): layout and rules (claimant's basic personal amount plus the caregiver amount, minus the spouse's or dependant's net income; caregiver base = threshold + maximum) | CRA, [Schedule 5 (5000-S5), 2025](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5000-s5.html) e-text (2026 not yet published) | 2027-01-02 | `forms/schedule_5.py` |
| 2026 Canada caregiver amounts ($2,740; $8,773 above $20,601) and the spouse and eligible dependant maximums used to check Schedule 5 | CRA, [Indexation adjustment for personal income tax and benefit amounts](https://www.canada.ca/en/revenue-agency/services/tax/individuals/frequently-asked-questions-individuals/adjustment-personal-income-tax-benefit-amounts.html) | 2027-01-01 | `tax_data/y2026.py`, `tests/test_schedule_5.py` |
| Layout of the line 30000 and line 30100 calculations; 15% age amount reduction rate | CRA, [5000-D1 Federal Worksheet, 2025](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/5000-d1.html) (2026 not yet published) | 2027-01-01 | `tax_data/credits.py` |

## Open items

- Re-check the 15% age amount reduction rate and the basic personal amount
  calculation against the 2026 Federal Worksheet (5000-D1) when it is published.
- Step 5 lines entered by hand until their schedules or forms are built:
  Schedule 2 (amounts transferred from a spouse or common-law partner), line
  32400 (tuition transferred from a child or grandchild), and the Part C credits
  other than the dividend and political contribution credits.
- Re-check the federal dividend tax credit rates and the political contribution
  tiers against the 2026 Federal Worksheet when it is published.
- Schedule 5 calculates the amounts you say you are claiming; whether you may
  claim each one (for example, one line 30400 claim per household) follows the
  schedule's conditions. It handles up to three dependants on line 30450.
- Schedule 8 does not handle Part 1 elections to stop contributing or turning
  18 or 70 during the year except through the number of months entered, Form
  CPT20 beyond the two amounts asked for, or the QPP. Net self-employment losses
  are taken as zero earnings. Form T2204 does not handle Quebec (Schedule 10).
- Schedule 9: the charts for gifts of capital property (lines 33700 and 33900)
  are entered as their results. Gifts in the year of death (100% limit) are not
  handled.
- Schedule 11: the Canada training credit is claimed in full (the lesser of 50%
  of Canadian fees and the limit entered). Re-check the $5,000 transfer maximum
  against the 2026 schedule.
- Schedule 3: each property type is entered as its total gain or loss; Part 1
  (flipped property) and Part 2 (principal residence, Form T2091) are not
  calculated. Line 25300 (net capital losses of other years) is entered by hand
  and should not be more than line 12700.
- Schedule 6: re-check the 27% and 15% rates against the 2026 schedule.
  Tax-exempt income earned on a reserve (Form T90) and the tax-exempt part of
  emergency volunteer allowances are not included. Only one spouse or
  common-law partner claims the basic CWB; if your spouse claims it, enter 1 on
  cwb_not_eligible. The Build Canada Workers Benefit proposed in Budget 2026
  starts in 2027 and is not used here.
- Form ON479: the CARE credit takes the supporting persons' adjusted income as
  one amount (line 63047); the co-operative education tax credit is entered as
  the amount claimed.
- The pension income amount does not yet handle pension splitting (Form T1032).
- The Federal Worksheet handles up to three other dependants for line 33199 and
  one dependant for the line 31800 disability transfer.
- Re-check the OAS repayment rate (15%) and the medical expense supplement
  rates (25%, 5%) against the 2026 Federal Worksheet when it is published. The
  2025 worksheet's line 23500 shows a base amount of $93,343, while its own
  instructions and the indexation table give $93,454; the 2026 figure used here
  is the indexation table's $95,323.
- Line 23500: the EI part is entered from the T4E slip's repayment chart; the
  chart is not calculated here.
- Line 45200: employment income from a wage-loss replacement plan should be left
  out of the minimum earnings test; this program cannot tell it apart, so enter
  it accordingly.
- Step 6 lines entered by hand until their forms are built: provincial or
  territorial tax (line 42800, Form 428) outside Ontario, Schedule 13
  amounts payable, and Form 479 credits outside Ontario.
- ON428 lines entered by hand until built: tax on split income, minimum tax
  carryover and additional tax for minimum tax purposes (Form T691), Schedule
  ON(S11) tuition, Schedule ON(S2) transfers, provincial foreign tax credit
  (Form T2036).
- Worksheet ON428 handles up to three dependants for the caregiver amount and
  for other dependants' medical expenses, and one dependant for the disability
  transfer.
- Re-check `forms/on428_ws.py` against the 2026 Worksheet ON428 when published.
- Re-check `forms/on428.py` and `forms/on428a.py` against the 2026 ON428 and
  Schedule ON428-A when they are published.
- Schedule ON428-A uses your spouse's net income from line 23600 of their
  return; if it would be negative before the floor at zero, enter that negative
  amount.
- Find a 2026 source for the educator school supply credit (25%, $1,000).
- Re-check `forms/t1.py`, `forms/t1_federal_tax.py` and `forms/t1_refund.py` against the 2026 return (5000-R) when it is published.
- Line 25000 with net federal supplements above the threshold is entered by
  hand (the worksheet sends you to canada.ca/line-25000).
- The Top-Up Tax Credit (line 34990, 2025 to 2030) is not yet included; its 2026
  calculation will come from the 2026 Federal Worksheet.

Note: canada.ca refuses plain HTTP clients such as curl; read it with a browser
(for example headless Chromium through Playwright).
