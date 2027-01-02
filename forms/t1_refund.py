"""T1 Income Tax and Benefit Return (5000-R): Step 6, Refund or balance owing.

Total payable (line 43500), total credits (line 48200), and the refund
(line 48400) or balance owing (line 48500).

Line numbers, wording and arithmetic follow the 2025 return, 5000-R, e-text
version (the 2026 return is not yet published); see docs/SOURCES.md.

Provincial or territorial tax (line 42800) for provinces whose Form 428 is not
built yet, and the amounts from Schedule 6,
Schedule 8, Schedule 11, Schedule 12, Schedule 13 and Form 479 are entered by
hand until those forms are built.
"""

from cells import Cell
from forms.t1 import _inp, _sum

FORM_ID = "t1_refund"
TITLE = "T1 Step 6: Refund or balance owing"
ORDER = 30
RESULTS = ["refund", "balance_owing", "refund_or_balance_owing"]


def applies(situation):
    return True


def _in_quebec(s):
    return s.get("province") == "QC"


# Provinces whose Form 428 is built, and the cell holding its result.
BUILT_428 = {"ON": "ontario_tax"}


def cells(data, situation=None):
    d = data
    province = (situation or {}).get("province")
    out = [
        _inp("cpp_payable_self_employment", "42100", "CPP contributions payable on self-employment income and other earnings (Schedule 8)", "self_employed"),
        _inp("ei_payable_self_employment", "42120", "Employment insurance premiums payable on self-employment and other eligible earnings (Schedule 13)", "self_employed"),
        Cell("social_benefits_repayment_payable", "42200", "Social benefits repayment (amount from line 23500)",
             lambda cv: cv("social_benefits_repayment"), flags="o"),
        # Provinces whose Form 428 is built calculate line 42800; for the others it
        # is entered by hand for now. Residents of Quebec file a separate
        # provincial return with Revenu Quebec.
        Cell("provincial_tax_entered", "", "Line 42800: Provincial or territorial tax (Form 428; entered by hand for now)",
             flags="u", situation=lambda s: not _in_quebec(s) and s.get("province") not in BUILT_428),
        Cell("provincial_tax", "42800", "Provincial or territorial tax (Form 428)",
             lambda cv: cv(BUILT_428[province]) if province in BUILT_428
             else cv("provincial_tax_entered"),
             situation=lambda s: not _in_quebec(s)),
        Cell("total_payable", "43500", "Total payable",
             _sum("net_federal_tax", "cpp_payable_self_employment", "ei_payable_self_employment",
                  "social_benefits_repayment_payable", "provincial_tax")),

        Cell("income_tax_deducted", "43700", "Total income tax deducted (amounts from all Canadian slips)",
             flags="u"),
        Cell("quebec_abatement", "44000", "Refundable Quebec abatement",
             flags="uo", situation=_in_quebec),
        _inp("cpp_overpayment", "44800", "CPP or QPP overpayment", "employed", "self_employed"),
        _inp("ei_overpayment", "45000", "Employment insurance (EI) overpayment", "employed"),
        _inp("medical_expense_supplement", "45200", "Refundable medical expense supplement (Federal Worksheet)", "medical_expenses"),
        _inp("canada_workers_benefit", "45300", "Canada workers benefit (CWB) (Schedule 6)", "employed", "self_employed"),
        _inp("canada_training_credit", "45350", "Canada training credit (CTC) (Schedule 11)", "tuition"),
        _inp("multigenerational_home_credit", "45355", "Multigenerational home renovation tax credit (MHRTC) (Schedule 12)", "other_items"),
        _inp("itc_refund", "45400", "Refund of investment tax credit (Form T2038(IND))", "other_items"),
        _inp("part_xii2_credit", "45600", "Part XII.2 tax credit (box 38 of all T3 slips and box 209 of all T5013 slips)", "investment_income"),
        _inp("gst_hst_rebate", "45700", "Employee and partner GST/HST rebate (Form GST370)", "employed"),
        _inp("educator_supplies", "46800", "Eligible educator school supply expenses", "employed"),
        Cell("educator_supply_credit", "46900", "Eligible educator school supply tax credit (%g%% of up to $%s of expenses)"
             % (d.EDUCATOR_SUPPLY_CREDIT_RATE * 100, format(d.EDUCATOR_SUPPLY_EXPENSES_MAX, ",")),
             lambda cv: round(min(max(0, cv("educator_supplies")), d.EDUCATOR_SUPPLY_EXPENSES_MAX)
                              * d.EDUCATOR_SUPPLY_CREDIT_RATE, 2), flags="o"),
        _inp("journalism_credit", "47555", "Canadian journalism labour tax credit (box 236 of all T5013 slips)", "other_items"),
        _inp("fuel_charge_farmers_credit", "47556", "Return of fuel charge proceeds to farmers tax credit (Form T2043)", "self_employed"),
        _inp("instalments", "47600", "Tax paid by instalments", "self_employed", "investment_income", "rental_income", "pension_income", "other_items"),
        _inp("provincial_credits", "47900", "Provincial or territorial credits (Form 479, if it applies)", "other_items"),
    ]
    credits = ["income_tax_deducted", "quebec_abatement", "cpp_overpayment", "ei_overpayment",
               "medical_expense_supplement", "canada_workers_benefit", "canada_training_credit",
               "multigenerational_home_credit", "itc_refund", "part_xii2_credit", "gst_hst_rebate",
               "educator_supply_credit", "journalism_credit", "fuel_charge_farmers_credit",
               "instalments", "provincial_credits"]
    out += [
        Cell("total_credits", "48200", "Total credits", _sum(*credits)),
        Cell("refund_or_balance_owing", "", "Refund or balance owing (line 167: total payable minus total credits; negative is a refund)",
             lambda cv: round(cv("total_payable") - cv("total_credits"), 2)),
        Cell("refund", "48400", "Refund",
             lambda cv: max(0, -cv("refund_or_balance_owing")), flags="o"),
        Cell("balance_owing", "48500", "Balance owing",
             lambda cv: max(0, cv("refund_or_balance_owing")), flags="o"),
    ]
    return out
