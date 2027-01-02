"""Schedule 5, Amounts for Spouse or Common-Law Partner and Dependants (5000-S5).

Line 30300  Spouse or common-law partner amount
Line 30400  Amount for an eligible dependant
Line 30425  Canada caregiver amount for spouse or common-law partner, or
            eligible dependant age 18 or older
Line 30450  Canada caregiver amount for other infirm dependants age 18 or older
            (up to three dependants)

Line 30500 (infirm children under 18) is on Step 5, forms/t1_federal_tax.py.
Layout follows the 2025 Schedule 5; 2026 amounts are in tax_data/y2026.py.
See docs/SOURCES.md.

Whether you may claim each amount (for example, only one claim on line 30400 per
household, and none on line 30400 if you lived with and supported a spouse or
common-law partner) is for you to decide from the schedule's conditions; this
program calculates the amounts you say you are claiming.
"""

from cells import Cell

FORM_ID = "schedule_5"
TITLE = "Schedule 5: Amounts for spouse or common-law partner and dependants"
ORDER = 14
RESULTS = []
MAX_DEPENDANTS = 3


def applies(situation):
    return True


def _input(name, text, show):
    return Cell(name, "", text, flags="uo", situation=show)


def _has(*keys):
    return lambda s: all(s.get(k) for k in keys)


def caregiver_base(data):
    """Net income at which the caregiver amount for an infirm dependant 18 or
    older is fully reduced: the threshold plus the maximum."""
    return data.CAREGIVER_NET_INCOME_THRESHOLD + data.CAREGIVER_AMOUNT_INFIRM_18_PLUS


def caregiver_18_plus(net_income, data):
    return min(data.CAREGIVER_AMOUNT_INFIRM_18_PLUS, max(0, caregiver_base(data) - net_income))


def cells(data, situation=None):
    d = data
    spouse = _has("has_spouse")
    dependants = _has("dependants")
    has_spouse = bool((situation or {}).get("has_spouse"))
    out = []

    # Line 30300 (spouse_net_income is entered on the Federal Worksheet)
    out += [
        _input("spouse_infirm", "Line 30300: enter 1 if you are eligible for the Canada caregiver amount for your spouse or common-law partner (infirmity), otherwise 0", spouse),
        Cell("spouse_caregiver_addition", "51090", "Canada caregiver amount included in the spouse amount",
             lambda cv: d.CAREGIVER_AMOUNT_CHILD if cv("spouse_infirm") else 0, flags="o", situation=spouse),
        Cell("spouse_amount", "30300", "Spouse or common-law partner amount",
             lambda cv: max(0, cv("basic_personal_amount") + cv("spouse_caregiver_addition")
                            - cv("spouse_net_income")) if has_spouse else 0, flags="o"),
    ]

    # Line 30400
    out += [
        _input("claims_eligible_dependant", "Line 30400: enter 1 if you claim the amount for an eligible dependant, otherwise 0", dependants),
        _input("eligible_dependant_net_income", "Line 30400: your eligible dependant's net income (line 23600 of their return)", dependants),
        _input("eligible_dependant_infirm", "Line 30400: enter 1 if you are eligible for the Canada caregiver amount for this dependant (not an infirm child of yours under 18, who goes on line 30500), otherwise 0", dependants),
        Cell("eligible_dependant_caregiver_addition", "51100", "Canada caregiver amount included in the amount for an eligible dependant",
             lambda cv: d.CAREGIVER_AMOUNT_CHILD if cv("claims_eligible_dependant") and cv("eligible_dependant_infirm") else 0,
             flags="o", situation=dependants),
        Cell("eligible_dependant_amount", "30400", "Amount for an eligible dependant",
             lambda cv: max(0, cv("basic_personal_amount") + cv("eligible_dependant_caregiver_addition")
                            - cv("eligible_dependant_net_income")) if cv("claims_eligible_dependant") else 0,
             flags="o"),
    ]

    # Line 30425: for the spouse if infirm, otherwise for an infirm eligible
    # dependant 18 or older (only one claim).
    def line_30425(cv):
        if has_spouse and cv("spouse_infirm"):
            return max(0, caregiver_18_plus(cv("spouse_net_income"), d) - cv("spouse_amount"))
        if cv("eligible_dependant_caregiver_addition"):
            return max(0, caregiver_18_plus(cv("eligible_dependant_net_income"), d)
                       - cv("eligible_dependant_amount"))
        return 0
    out.append(Cell("caregiver_spouse_or_dependant", "30425",
                    "Canada caregiver amount for spouse or common-law partner, or eligible dependant age 18 or older",
                    line_30425, flags="o"))

    # Line 30450
    out.append(_input("caregiver_other_count", "Line 51120: number of other infirm dependants 18 or older you claim the Canada caregiver amount for (up to %d; not anyone claimed on line 30300 or 30400)" % MAX_DEPENDANTS, dependants))
    for i in range(1, MAX_DEPENDANTS + 1):
        out += [
            _input("caregiver_other_dep%d_net_income" % i, "Line 30450: infirm dependant %d's net income (line 23600 of their return)" % i, dependants),
            Cell("caregiver_other_dep%d" % i, "", "Canada caregiver amount for infirm dependant %d" % i,
                 lambda cv, i=i: caregiver_18_plus(cv("caregiver_other_dep%d_net_income" % i), d)
                 if cv("caregiver_other_count") >= i else 0, flags="o"),
        ]
    out.append(Cell("caregiver_other_infirm", "30450", "Canada caregiver amount for other infirm dependants age 18 or older",
                    lambda cv: sum(cv("caregiver_other_dep%d" % i) for i in range(1, MAX_DEPENDANTS + 1)),
                    flags="o"))
    return out
