"""Schedule 9, Donations and Gifts (5000-S9): line 34900.

Layout follows the 2025 Schedule 9; 2026 rates are in tax_data/y2026.py. The
charts for lines 33700 and 33900 (gifts of capital property) are entered as
their results. Line 12 (the total claimed) also feeds the Ontario credit on
line 58969 of Form ON428. See docs/SOURCES.md.
"""

from cells import Cell

FORM_ID = "schedule_9"
TITLE = "Schedule 9: Donations and gifts"
ORDER = 17
RESULTS = []


def applies(situation):
    # Always added: Step 5 and Form ON428 read its lines (zero without donations).
    return True


def _c(x):
    return round(x + 0.0, 2)


def cells(data, situation=None):
    d = data
    don = lambda s: bool(s.get("donations"))
    don_other = lambda s: bool(s.get("donations") and s.get("other_items"))

    def inp(name, line, text, show=don):
        return Cell(name, line, text, flags="uo", situation=show)

    return [
        inp("donations_charities", "", "Line 1: donations to registered charities and other qualified donees resident in Canada (official receipts), including your spouse's or common-law partner's if you claim them"),
        inp("donations_carried_forward", "", "Unused donations from the previous 5 years that you want to claim this year (claimed before this year's gifts)"),
        inp("donations_government", "32900", "Donations to the Government of Canada, a province or territory, or a registered municipality or public body", don_other),
        inp("donations_foreign_universities", "33300", "Donations to registered universities outside Canada", don_other),
        inp("donations_un", "33400", "Donations to the United Nations and its agencies, and registered foreign charities that received a gift from the Government of Canada", don_other),
        Cell("donations_total", "", "Total eligible amount of charitable donations (line 5)",
             lambda cv: _c(cv("donations_charities") + cv("donations_carried_forward") + cv("donations_government")
                           + cv("donations_foreign_universities") + cv("donations_un")), flags="o", situation=don),
        inp("gifts_depreciable_property", "33700", "Gifts of depreciable capital property (chart for line 33700)", don_other),
        inp("gifts_capital_property", "33900", "Gifts of capital property (chart for line 33900)", don_other),
        Cell("donations_limit", "", "Total charitable donations limit (line 9: %g%% of net income, plus %g%% of lines 33700 and 33900, up to net income)"
             % (d.DONATION_NET_INCOME_LIMIT * 100, d.DONATION_CAPITAL_GIFT_RATE * 100),
             lambda cv: min(cv("net_income"), _c(cv("net_income") * d.DONATION_NET_INCOME_LIMIT
                                                 + (cv("gifts_depreciable_property") + cv("gifts_capital_property"))
                                                 * d.DONATION_CAPITAL_GIFT_RATE)), flags="o", situation=don),
        Cell("donations_allowable", "34000", "Allowable charitable donations",
             lambda cv: min(cv("donations_total"), cv("donations_limit")), flags="o", situation=don),
        inp("ecological_cultural_gifts", "34200", "Eligible amount of ecological gifts and cultural gifts", don_other),
        Cell("donations_claimed", "", "Total donations and gifts claimed (line 12)",
             lambda cv: _c(cv("donations_allowable") + cv("ecological_cultural_gifts")), situation=don),
        Cell("donations_first_200", "", "Line 13: the lesser of line 12 and $%d" % d.DONATION_LOW_RATE_LIMIT,
             lambda cv: min(cv("donations_claimed"), d.DONATION_LOW_RATE_LIMIT), flags="o", situation=don),
        Cell("donations_over_200", "", "Line 14: line 12 minus line 13",
             lambda cv: _c(cv("donations_claimed") - cv("donations_first_200")), flags="o", situation=don),
        inp("ecological_gifts_2014_2015", "34210", "Ecological gifts made after February 10, 2014, and before 2016 included on line 34200", don_other),
        Cell("donations_at_top_rate", "", "Line 20 (amount F): the lesser of line 14 minus line 34210, and taxable income above $%s"
             % format(d.DONATION_TOP_THRESHOLD, ","),
             lambda cv: min(max(0, _c(cv("donations_over_200") - cv("ecological_gifts_2014_2015"))),
                            max(0, _c(cv("taxable_income") - d.DONATION_TOP_THRESHOLD))), flags="o", situation=don),
        Cell("donations_credit", "34900", "Donations and gifts (%g%% of line 13, %g%% of amount F, %g%% of the rest of line 14)"
             % (d.DONATION_RATE_FIRST_200 * 100, d.DONATION_RATE_TOP * 100, d.DONATION_RATE_OVER_200 * 100),
             lambda cv: _c(round(cv("donations_at_top_rate") * d.DONATION_RATE_TOP, 2)
                           + round((cv("donations_over_200") - cv("donations_at_top_rate")) * d.DONATION_RATE_OVER_200, 2)
                           + round(cv("donations_first_200") * d.DONATION_RATE_FIRST_200, 2)),
             flags="o", situation=don),
    ]
