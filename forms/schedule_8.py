"""Schedule 8, Canada Pension Plan Contributions (5000-S8), and Form T2204,
Employee Overpayment of Employment Insurance Premiums.

Schedule 8 gives:
  Line 30800  Base CPP contributions through employment income (credit)
  Line 31000  Base CPP contributions on self-employment income (credit)
  Line 22215  Deduction for CPP enhanced contributions on employment income
  Line 22200  Deduction for CPP contributions on self-employment income
  Line 42100  CPP contributions payable on self-employment income
  Line 44800  CPP overpayment
Form T2204 gives:
  Line 31200  EI premiums through employment (credit)
  Line 45000  EI overpayment

Layout follows the 2025 Schedule 8 (Parts 2 to 5) and Form T2204; 2026 rates
and maximums are from the T4127 payroll formulas (tax_data/y2026.py). See
docs/SOURCES.md.

Not handled: Part 1 elections to stop contributing (enter the months on
cpp_months_excluded), Form CPT20 elections beyond the two amounts asked for,
Quebec (QPP and QPIP), and EI on self-employment (Schedule 13) beyond entering
its amounts.
"""

from cells import Cell

FORM_ID = "schedule_8"
TITLE = "Schedule 8: CPP contributions, and Form T2204: EI overpayment"
ORDER = 16
RESULTS = []


def applies(situation):
    return True


def _c(x):
    return round(x + 0.0, 2)


def _input(name, line, text, show):
    return Cell(name, line, text, flags="uo", situation=show)


def _has_any(*keys):
    return lambda s: any(s.get(k) for k in keys)


def base_share(d):
    """Share of base plus first additional contributions that is base (83.1933%)."""
    return round(d.CPP_BASE_RATE / (d.CPP_BASE_RATE + d.CPP_FIRST_ADDITIONAL_RATE), 6)


def part_2(months, d):
    """Lines B to E, prorated by the number of months on line A."""
    f = months / 12
    return {"B": _c(d.CPP_YMPE * f), "C": _c((d.CPP_YAMPE - d.CPP_YMPE) * f),
            "D": _c(d.CPP_YAMPE * f), "E": _c(d.CPP_BASIC_EXEMPTION * f)}


def _earnings_split(earnings, p2):
    """Earnings subject to second additional, and to base and first additional."""
    capped = min(p2["D"], earnings)
    second = max(0, capped - p2["B"])
    first = max(0, max(0, capped - second) - p2["E"])
    return second, first


def _max(rate, d):
    return _c((d.CPP_YMPE - d.CPP_BASIC_EXEMPTION) * rate)


def part_3(earnings, box16, box16a, p2, d):
    """Part 3: contributions and overpayment on employment income (lines 1 to 24,
    then 3a or 3b)."""
    L = {}
    L[4], L[7] = _earnings_split(earnings, p2)
    L[1], L[2] = earnings, min(p2["D"], earnings)
    L[8] = box16
    L[9] = _c(box16 * base_share(d))
    L[10] = _c(L[8] - L[9])
    L[11] = min(_c(L[7] * d.CPP_BASE_RATE), _max(d.CPP_BASE_RATE, d))
    L[12] = min(_c(L[7] * d.CPP_FIRST_ADDITIONAL_RATE), _max(d.CPP_FIRST_ADDITIONAL_RATE, d))
    L[16] = _c(L[9] - L[11])
    L[19] = _c(L[10] - L[12])
    L[20] = _c(L[16] + L[19])
    L[21] = box16a
    L[22] = min(_c(L[4] * d.CPP_SECOND_ADDITIONAL_RATE),
                _c((d.CPP_YAMPE - d.CPP_YMPE) * d.CPP_SECOND_ADDITIONAL_RATE))
    L[23] = _c(L[21] - L[22])
    L[24] = _c(L[20] + L[23])
    # Lines 30 to 48 (Part 3b); Part 5 repeats them as lines 51 to 69.
    if L[16] >= 0:
        L[35] = 0
        L[36] = L[11]
    else:
        L[31] = -L[16]
        L[32] = min(L[19], L[31]) if L[19] > 0 else 0
        L[33] = L[31] - L[32]
        L[35] = min(L[23], L[33]) if L[23] > 0 and L[33] > 0 else 0
        L[36] = _c(L[9] + L[32] + L[35])
    if L[19] >= 0:
        L[43] = L[12]
    else:
        L[38] = -L[19]
        L[39] = min(L[16], L[38]) if L[16] > 0 else 0
        L[40] = L[38] - L[39]
        L[42] = min(L[40], L[23] - L[35]) if L[23] > 0 and L[40] > 0 else 0
        L[43] = _c(L[10] + L[39] + L[42])
    if L[23] >= 0:
        L[47] = L[22]
    else:
        L[47] = _c(L[21] + (min(L[20], -L[23]) if L[20] > 0 else 0))
    if L[24] > 0:   # Part 3a
        L["30800"], L["22215"], L["44800"] = L[11], _c(L[12] + L[22]), L[24]
    else:           # Part 3b
        L["30800"], L["22215"], L["44800"] = L[36], _c(L[43] + L[47]), 0
    return L


def part_4(se, p2, d):
    """Part 4: self-employment income and other earnings only."""
    second, first = _earnings_split(max(0, se), p2)
    base = min(_c(first * 2 * d.CPP_BASE_RATE), 2 * _max(d.CPP_BASE_RATE, d))
    add1 = min(_c(first * 2 * d.CPP_FIRST_ADDITIONAL_RATE), 2 * _max(d.CPP_FIRST_ADDITIONAL_RATE, d))
    add2 = min(_c(second * 2 * d.CPP_SECOND_ADDITIONAL_RATE),
               _c(2 * (d.CPP_YAMPE - d.CPP_YMPE) * d.CPP_SECOND_ADDITIONAL_RATE))
    enhanced = _c(add1 + add2)
    return {"42100": _c(base + enhanced), "31000": _c(base * 0.5),
            "22200": _c(base * 0.5 + enhanced)}


def part_5(se, p3, p2, d):
    """Part 5: self-employment income and other earnings with employment income.
    Returns None when lines 30 and 42 are both zero (Part 3 then applies)."""
    L = {4: max(0, se)}
    L[7] = _c(p3[8] - max(0, p3[20]))
    L[9] = min(p3[23], -p3[20]) if p3[20] < 0 and p3[23] > 0 else 0
    L[10] = _c(L[7] + L[9])
    L[13] = _c(p3[21] - max(0, p3[23]))
    L[15] = min(p3[20], -p3[23]) if p3[20] > 0 and p3[23] < 0 else 0
    L[16] = _c(L[13] + L[15])
    L[19] = max(0, p2["B"] - p2["E"])
    L[20] = _c(L[10] * round(1 / (d.CPP_BASE_RATE + d.CPP_FIRST_ADDITIONAL_RATE), 5))
    L[21] = max(0, L[19] - L[20])
    L[22] = min(L[4], L[21])
    L[25] = L[29] = 0
    if p3[1] < p2["E"]:
        L[25] = max(0, p2["E"] - p3[1])
        if L[25]:
            L[29] = max(0, L[25] - max(0, L[4] - L[19]))
    L[30] = max(0, _c(L[22] - L[29]))
    L[42] = 0
    if L[4] + p3[2] > p2["B"]:
        L[36] = _c(p2["C"] - L[16] / d.CPP_SECOND_ADDITIONAL_RATE)
        L[41] = _c(L[4] - L[25] - L[30])
        L[42] = max(0, min(L[36], L[41]))
    if not L[30] and not L[42]:
        return None
    L[43] = min(_c(L[30] * 2 * d.CPP_BASE_RATE), 2 * _max(d.CPP_BASE_RATE, d))
    L[44] = min(_c(L[30] * 2 * d.CPP_FIRST_ADDITIONAL_RATE), 2 * _max(d.CPP_FIRST_ADDITIONAL_RATE, d))
    L[45] = min(_c(L[42] * 2 * d.CPP_SECOND_ADDITIONAL_RATE),
                _c(2 * (d.CPP_YAMPE - d.CPP_YMPE) * d.CPP_SECOND_ADDITIONAL_RATE))
    L[47] = _c(L[43] + L[44] + L[45])
    L[49] = _c(L[47] - 2 * max(0, p3[24]))
    L["42100"] = max(0, L[49])
    L["44800"] = _c(-L[49] * 0.5) if L[49] < 0 else 0
    # Lines 51 to 69 are lines 30 to 48 of Part 3.
    L["30800"], L["22215"] = p3[36], _c(p3[43] + p3[47])
    L[70] = _c(L[43] * 0.5)
    L[71] = _c(L[44] * 0.5)
    L[72] = _c(L[70] + L[71])
    L[73] = max(0, p3[24])
    L[74] = _c(L[72] - L[73])
    a = min(L[72], L[73])
    L[75] = _c(a * base_share(d))
    L[77] = _c(a - L[75])
    L[84] = _c(L[45] * 0.5)
    L[87] = max(0, _c(L[84] + L[74])) if L[74] < 0 else L[84]
    L["31000"] = L[70]
    L["22200"] = _c((L[70] - L[75]) + L[71] + (L[71] - L[77]) + L[84] + L[87])
    return L


def schedule_8(d, months, earnings, box16, box16a, se):
    """The Schedule 8 amounts that go on the return, keyed by line number."""
    p2 = part_2(months, d)
    p3 = part_3(earnings, box16, box16a, p2, d)
    out = {"30800": 0, "22215": 0, "44800": 0, "31000": 0, "22200": 0, "42100": 0}
    has_employment = earnings or box16 or box16a
    if se > 0 and not has_employment:
        out.update(part_4(se, p2, d))
        return out
    p5 = part_5(se, p3, p2, d) if se > 0 else None
    for k in out:
        out[k] = (p5 or p3).get(k, 0)
    return out


def t2204(d, insurable, premiums, se_earnings=0, se_payable=0):
    """Form T2204 lines 15 (overpayment, line 45000) and 16 (credit, line 31200)."""
    line1 = 0 if insurable < d.EI_MIN_INSURABLE_EARNINGS and not se_earnings else insurable
    line3 = min(line1 + se_earnings, d.EI_MAX_INSURABLE_EARNINGS)
    line7 = max(0, line3 - d.EI_MIN_INSURABLE_EARNINGS)
    line8 = max(0, premiums + se_payable - line7)
    line12 = min(_c(line1 * d.EI_RATE), _c(d.EI_MAX_INSURABLE_EARNINGS * d.EI_RATE))
    line13 = max(0, _c(premiums - line12))
    line15 = min(premiums, max(line8, line13))
    return {"45000": line15 if line15 > 1 else 0, "31200": min(line7, premiums, line12)}


def cells(data, situation=None):
    d = data
    s = situation or {}
    age = d.YEAR - s["birth_year"] if s.get("birth_year") else None
    # Part 2, line A: no contributions for a whole year under 18 or after 70.
    outside_ages = age is not None and (age < 18 or age > 70)
    employed = _has_any("employed")
    work = _has_any("employed", "self_employed")
    other = _has_any("other_items")

    def s8(cv):
        months = 0 if outside_ages else max(0, 12 - cv("cpp_months_excluded"))
        se = (cv("net_partnership_income") + cv("net_self_employment_income")
              + cv("cpp_elected_non_t4") + cv("cpp_elected_t4"))
        return schedule_8(d, months, cv("cpp_pensionable_earnings"), cv("cpp_contributions_box16"),
                          cv("cpp_contributions_box16a"), se)

    def ei(cv):
        return t2204(d, cv("ei_insurable_earnings"), cv("ei_premiums_deducted"),
                     cv("ei_special_benefits_earnings"), cv("ei_payable_self_employment"))

    line = lambda key: (lambda cv: s8(cv)[key])
    return [
        _input("cpp_pensionable_earnings", "50339", "CPP pensionable earnings (box 26 of all T4 slips; if box 26 is blank, box 14)", employed),
        _input("cpp_contributions_box16", "50340", "CPP base and first additional contributions (box 16 of all T4 slips)", employed),
        _input("cpp_contributions_box16a", "50341", "CPP second additional contributions (box 16A of all T4 slips)", employed),
        _input("cpp_months_excluded", "", "Schedule 8 Part 2: number of 2026 months you did not contribute (after turning 18, receiving a CPP disability pension, an election to stop at 65 to 70, or after turning 70)", other),
        _input("cpp_elected_non_t4", "50373", "Employment earnings not on a T4 slip you elect to pay CPP contributions on (Form CPT20)", other),
        _input("cpp_elected_t4", "50399", "Employment earnings on a T4 slip you elect to pay additional CPP contributions on (Form CPT20)", other),
        Cell("cpp_employment", "30800", "Base CPP contributions through employment income", line("30800"), flags="o"),
        Cell("cpp_self_employment", "31000", "Base CPP contributions on self-employment income and other earnings", line("31000"), flags="o"),
        Cell("cpp_enhanced_deduction", "22215", "Deduction for CPP enhanced contributions on employment income", line("22215"), flags="o"),
        Cell("cpp_self_employment_deduction", "22200", "Deduction for CPP contributions on self-employment income and other earnings", line("22200"), flags="o"),
        Cell("cpp_payable_self_employment", "42100", "CPP contributions payable on self-employment income and other earnings", line("42100"), flags="o"),
        Cell("cpp_overpayment", "44800", "CPP overpayment", line("44800"), flags="o"),

        _input("ei_insurable_earnings", "", "EI insurable earnings (box 24 of all T4 slips; if box 24 is blank, box 14)", employed),
        _input("ei_premiums_deducted", "", "EI premiums deducted (boxes 18 and 55 of all T4 slips)", employed),
        _input("ei_special_benefits_earnings", "", "Self-employment earnings under an agreement for EI special benefits (Schedule 13)", lambda s: bool(s.get("self_employed") and s.get("other_items"))),
        Cell("ei_premiums", "31200", "Employment insurance premiums through employment",
             lambda cv: ei(cv)["31200"], flags="o"),
        Cell("ei_overpayment", "45000", "Employment insurance overpayment",
             lambda cv: ei(cv)["45000"], flags="o"),
    ]
