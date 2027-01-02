"""Schedule 6, Canada Workers Benefit (5000-S6).

Line 45300  Canada workers benefit: the basic CWB (Step 2) plus the CWB
            disability supplement (Step 3)
Line 41500  Advanced Canada workers benefit (Step 4): payments received in
            advance, added to tax payable

Layout follows the 2025 Schedule 6; 2026 amounts are in tax_data/y2026.py.
Adjusted net incomes come from the Federal Worksheet (forms/t1_federal_ws.py),
which defines them the same way as Part B. Tax-exempt income earned on a reserve
(Form T90) is not included. Whether you may claim (for example, not a full-time
student for more than 13 weeks without an eligible dependant) follows the
schedule's conditions: enter cwb_not_eligible if one applies. See docs/SOURCES.md.
"""

from cells import Cell
from forms.t1 import SELF_EMPLOYMENT_INPUTS

FORM_ID = "schedule_6"
TITLE = "Schedule 6: Canada workers benefit"
ORDER = 30
RESULTS = []


def applies(situation):
    # Always added: Steps 5 and 6 read its lines (zero when not claimed).
    return True


def _c(x):
    return round(x + 0.0, 2)


def cells(data, situation=None):
    d = data
    s = situation or {}
    has_spouse = bool(s.get("has_spouse"))
    work = lambda s: bool(s.get("employed") or s.get("self_employed"))
    work_spouse = lambda s: work(s) and bool(s.get("has_spouse"))
    work_dep = lambda s: work(s) and bool(s.get("dependants"))
    work_other = lambda s: work(s) and bool(s.get("other_items"))
    # 19 or older at the end of the year, or living with a spouse or child.
    old_enough = (d.YEAR - s["birth_year"] >= 19) if s.get("birth_year") else True

    def inp(name, line, text, show=work):
        return Cell(name, line, text, flags="uo", situation=show)

    def out(name, line, text, calc, show=work):
        return Cell(name, line, text, calc, flags="o", situation=show)

    def family(cv):
        return has_spouse or bool(cv("cwb_eligible_dependant"))

    def eligible(cv):
        return not cv("cwb_not_eligible") and (old_enough or family(cv))

    return [
        inp("cwb_not_eligible", "", "Schedule 6: enter 1 if you cannot claim the CWB (full-time student for more than 13 weeks without an eligible dependant, in prison for 90 days or more, or a diplomat's household), otherwise 0", work_other),
        inp("cwb_eligible_dependant", "38100", "Schedule 6: enter 1 if you had an eligible dependant (your child under 19 who lived with you on December 31 and is not eligible for the CWB), otherwise 0", work_dep),
        inp("spouse_working_income", "38108", "Your spouse's or common-law partner's working income (line 5 of Schedule 6, column 2)", work_spouse),
        out("cwb_working_income", "", "Your working income (line 5: employment, taxable scholarships, and self-employment income excluding losses)",
            lambda cv: _c(cv("employment_income") + cv("other_employment_income") + cv("taxable_scholarships")
                          + sum(max(0, cv(n)) for n, _, _ in SELF_EMPLOYMENT_INPUTS))),
        out("cwb_family_working_income", "", "Family working income (line 6)",
            lambda cv: _c(cv("cwb_working_income") + (cv("spouse_working_income") if has_spouse else 0))),
        out("cwb_secondary_earner_exemption", "", "Secondary earner exemption (line 14, maximum $%s)"
            % format(d.CWB_SECONDARY_EARNER_EXEMPTION, ","),
            lambda cv: 0 if not has_spouse else min(d.CWB_SECONDARY_EARNER_EXEMPTION, *(
                (cv("cwb_working_income"), cv("adjusted_net_income"))
                if cv("cwb_working_income") < cv("spouse_working_income")
                else (cv("spouse_working_income"), cv("spouse_adjusted_net_income")))),
            show=work_spouse),
        out("cwb_adjusted_family_net_income", "", "Adjusted family net income (line 15)",
            lambda cv: _c(cv("adjusted_net_income") + (cv("spouse_adjusted_net_income") if has_spouse else 0)
                          - cv("cwb_secondary_earner_exemption"))),
        out("cwb_basic", "", "Basic CWB (line 28: %g%% of working income over $%s, up to the maximum, less %g%% of adjusted family net income over the base amount)"
            % (d.CWB_RATE * 100, format(d.CWB_MIN_WORKING_INCOME, ","), d.CWB_REDUCTION_RATE * 100),
            lambda cv: 0 if not eligible(cv) else max(0, _c(
                min(_c(max(0, cv("cwb_family_working_income") - d.CWB_MIN_WORKING_INCOME) * d.CWB_RATE),
                    d.CWB_MAX_FAMILY if family(cv) else d.CWB_MAX_SINGLE)
                - _c(max(0, cv("cwb_adjusted_family_net_income")
                         - (d.CWB_THRESHOLD_FAMILY if family(cv) else d.CWB_THRESHOLD_SINGLE))
                     * d.CWB_REDUCTION_RATE)))),
        inp("spouse_disability_tax_credit", "38104", "Schedule 6: enter 1 if your spouse or common-law partner is eligible for the disability tax credit, otherwise 0",
            lambda s: work_spouse(s) and bool(s.get("other_items"))),
        out("cwb_disability_supplement", "", "CWB disability supplement (line 40)",
            lambda cv: 0 if not (eligible(cv) and cv("disability_tax_credit_approved")) else max(0, _c(
                min(_c(max(0, cv("cwb_working_income") - d.CWB_DISABILITY_MIN_WORKING_INCOME) * d.CWB_RATE),
                    d.CWB_DISABILITY_MAX)
                - _c(max(0, cv("cwb_adjusted_family_net_income")
                         - (d.CWB_DISABILITY_THRESHOLD_FAMILY if family(cv) else d.CWB_DISABILITY_THRESHOLD_SINGLE))
                     * (d.CWB_DISABILITY_REDUCTION_RATE_SPOUSE_DTC
                        if has_spouse and cv("spouse_disability_tax_credit") else d.CWB_REDUCTION_RATE))))),
        Cell("canada_workers_benefit", "45300", "Canada workers benefit",
             lambda cv: _c(cv("cwb_basic") + cv("cwb_disability_supplement")), flags="o"),
        inp("acwb_paid", "38120", "Advanced CWB paid to you (box 10 of your RC210 slip)"),
        inp("acwb_paid_spouse", "38121", "Advanced CWB paid to your spouse or common-law partner (box 10 of their RC210 slip)", work_spouse),
        inp("acwb_disability_paid", "38122", "Advanced CWB disability supplement paid to you (box 11 of your RC210 slip)", work_other),
        Cell("acwb", "41500", "Advanced Canada workers benefit (ACWB) (the lesser of the CWB and the advance payments)",
             lambda cv: min(max(cv("cwb_basic"), cv("canada_workers_benefit")),
                            _c(cv("acwb_paid") + cv("acwb_paid_spouse") + cv("acwb_disability_paid"))),
             flags="o"),
    ]
