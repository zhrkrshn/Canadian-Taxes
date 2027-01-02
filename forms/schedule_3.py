"""Schedule 3, Capital Gains (or Losses) (5000-S3): line 12700.

Parts 3 to 5 of the 2025 schedule, with each property type entered as its
total gain or loss (column 5). Part 1 (flipped property) and Part 2 (principal
residence designation, Form T2091) are not calculated: a gain on a flipped
property is business income, and a principal residence gain that is fully
exempt is not entered. See docs/SOURCES.md.
"""

from cells import Cell

FORM_ID = "schedule_3"
TITLE = "Schedule 3: Capital gains (or losses)"
ORDER = 12
RESULTS = []

# (cell, line, text); each is the total of column 5 for that property type.
PROPERTY = [
    ("cg_qsbc_shares", "10700", "Qualified small business corporation shares: total gain or loss"),
    ("cg_farm_fishing", "11000", "Qualified farm or fishing property: total gain or loss"),
    ("cg_farm_fishing_foreclosures", "12400", "Qualified farm or fishing property mortgage foreclosures and conditional sales repossessions: total gain or loss"),
    ("cg_shares", "13200", "Publicly traded shares, mutual fund units and other shares (T5008 slips): total gain or loss"),
    ("cg_real_estate", "13800", "Real estate, depreciable property and other properties: total gain or loss"),
    ("cg_bonds", "15300", "Bonds, debentures, promissory notes and similar properties: total gain or loss"),
    ("cg_crypto", "15301", "Crypto-assets: total gain or loss"),
    ("cg_other_foreclosures", "15500", "Other mortgage foreclosures and conditional sales repossessions: total gain or loss"),
]


def applies(situation):
    # Always added: line 12700 of the return reads it (zero without gains).
    return True


def _c(x):
    return round(x + 0.0, 2)


def cells(data, situation=None):
    d = data
    cg = lambda s: bool(s.get("capital_gains"))
    cg_other = lambda s: bool(s.get("capital_gains") and s.get("other_items"))

    def inp(name, line, text, show=cg):
        return Cell(name, line, text, flags="uo", situation=show)

    out = [inp(n, line, text) for n, line, text in PROPERTY]
    out += [
        inp("cg_personal_use", "15800", "Personal-use property: total gain (losses are not deductible)", cg_other),
        inp("cg_lpp_net", "15900", "Listed personal property: net gain (gains minus losses, including unapplied losses from the previous 7 years)", cg_other),
        Cell("cg_dispositions", "", "Total gains or losses on dispositions (line 11)",
             lambda cv: _c(sum(cv(n) for n, _, _ in PROPERTY)
                           + max(0, cv("cg_personal_use")) + max(0, cv("cg_lpp_net"))),
             flags="o", situation=cg),
        inp("cg_deferral", "16100", "Capital gains deferral from qualifying dispositions of eligible small business corporation shares", cg_other),
        inp("cg_t5_slips", "17400", "Capital gains or losses from T5, T5013 and T4PS slips"),
        inp("cg_t3_slips", "17600", "Capital gains or losses from T3 slips"),
        inp("cg_abil_reduction", "17800", "Capital loss from a reduction in your business investment loss", cg_other),
        inp("cg_reserves", "19200", "Reserves to be included in (or deducted from) income (Form T2017)", cg_other),
        Cell("cg_total", "19700", "Total capital gains or losses",
             lambda cv: _c(cv("cg_dispositions") - cv("cg_deferral") + cv("cg_t5_slips") + cv("cg_t3_slips")
                           - cv("cg_abil_reduction") + cv("cg_reserves")),
             flags="o", situation=cg),
        inp("cg_partnership_full_inclusion", "19890", "Capital gains from certain dispositions of an interest in a partnership subject to 100% inclusion", cg_other),
        Cell("cg_taxable_or_net_loss", "19900", "Total taxable capital gains or net capital losses (line 19700 x %g%% plus line 19890)"
             % (d.CAPITAL_GAINS_INCLUSION_RATE * 100),
             lambda cv: _c(round(cv("cg_total") * d.CAPITAL_GAINS_INCLUSION_RATE, 2)
                           + max(0, cv("cg_partnership_full_inclusion"))),
             flags="o", situation=cg),
        Cell("net_capital_loss_for_year", "", "Net capital loss for 2026 (not deducted this year; can be carried forward, or back with Form T1A)",
             lambda cv: max(0, -cv("cg_taxable_or_net_loss")), flags="o", situation=cg),
        Cell("taxable_capital_gains", "12700", "Taxable capital gains",
             lambda cv: max(0, cv("cg_taxable_or_net_loss")), flags="o"),
    ]
    return out
