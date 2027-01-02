"""Schedule 11, Federal Tuition, Education, and Textbook Amounts and Canada
Training Credit (5000-S11).

Line 32300  Your federal tuition amount: unused amounts from earlier years
            first, then this year's fees, only as much as is needed to bring
            federal tax to zero
Line 45350  Canada training credit (refundable, Step 6)
Also shows the unused amount available to transfer to a parent or grandparent
(line 32700) and to carry forward.

Layout follows the 2025 Schedule 11; the 2026 lowest rate and first bracket
come from tax_data/y2026.py. See docs/SOURCES.md.
"""

from cells import Cell

FORM_ID = "schedule_11"
TITLE = "Schedule 11: Federal tuition amount and Canada training credit"
ORDER = 18
RESULTS = []


def applies(situation):
    # Always added: Steps 5 and 6 read its lines (zero without tuition).
    return True


def _c(x):
    return round(x + 0.0, 2)


def cells(data, situation=None):
    d = data
    rate = d.FEDERAL_BRACKETS[0][1]
    first_bracket_top = d.FEDERAL_BRACKETS[1][0]
    tui = lambda s: bool(s.get("tuition"))
    tui_other = lambda s: bool(s.get("tuition") and s.get("other_items"))

    def inp(name, line, text, show=tui):
        return Cell(name, line, text, flags="uo", situation=show)

    def out(name, line, text, calc, show=tui):
        return Cell(name, line, text, calc, flags="o", situation=show)

    return [
        inp("tuition_fees_canada", "32000", "Eligible tuition fees paid to Canadian educational institutions for 2026 (T2202 and similar slips; more than $100 per institution)"),
        inp("ctc_limit", "", "Your Canada training credit limit from your latest notice of assessment (0 if none)"),
        out("ctc_maximum", "", "Canada training credit you can claim (the lesser of 50% of line 32000 and your limit)",
            lambda cv: min(_c(cv("tuition_fees_canada") * 0.5), cv("ctc_limit"))),
        Cell("canada_training_credit", "45350", "Canada training credit",
             lambda cv: cv("ctc_maximum"), flags="o"),
        inp("tuition_fees_foreign", "32001", "Eligible tuition fees paid to foreign educational institutions for 2026", tui_other),
        out("tuition_current_year", "", "Tuition amount for 2026 (line 8: fees minus the Canada training credit)",
            lambda cv: _c(cv("tuition_fees_canada") - cv("canada_training_credit") + cv("tuition_fees_foreign"))),
        inp("tuition_unused_prior", "", "Unused federal tuition amounts from your 2025 notice of assessment"),
        out("tuition_available", "", "Total tuition amount available for 2026 (line 10)",
            lambda cv: _c(cv("tuition_current_year") + cv("tuition_unused_prior"))),
        out("tuition_tax_room", "", "Credit amount needed to bring federal tax to zero (line 13)",
            lambda cv: max(0, _c((cv("taxable_income") if cv("taxable_income") <= first_bracket_top
                                  else _c(cv("federal_tax_on_taxable_income") / rate))
                                 - cv("credits_before_student_loans")))),
        out("tuition_prior_claimed", "", "Unused tuition amount claimed for 2026 (line 14)",
            lambda cv: min(cv("tuition_unused_prior"), cv("tuition_tax_room"))),
        out("tuition_current_claimed", "", "2026 tuition amount claimed (line 16)",
            lambda cv: min(cv("tuition_current_year"), _c(cv("tuition_tax_room") - cv("tuition_prior_claimed")))),
        Cell("tuition_amount", "32300", "Your federal tuition amount",
             lambda cv: _c(cv("tuition_prior_claimed") + cv("tuition_current_claimed")), flags="o"),
        out("tuition_unused", "", "Total unused federal tuition amount (line 20)",
            lambda cv: _c(cv("tuition_available") - cv("tuition_amount"))),
        out("tuition_transferable", "", "Unused 2026 amount available to transfer to a parent, grandparent, spouse or common-law partner (line 23)",
            lambda cv: max(0, _c(min(cv("tuition_current_year"), d.TUITION_TRANSFER_MAX) - cv("tuition_current_claimed")))),
        inp("tuition_transferred_out", "32700", "Federal tuition amount you are transferring to a designated individual (up to line 23)", tui_other),
        out("tuition_carryforward", "", "Unused federal tuition amount to carry forward to a future year (line 25)",
            lambda cv: _c(cv("tuition_unused") - min(cv("tuition_transferred_out"), cv("tuition_transferable")))),
    ]
