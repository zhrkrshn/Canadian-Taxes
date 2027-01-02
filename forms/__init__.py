"""Tax forms, one module per form or schedule.

Each module defines:

    FORM_ID   short id used to group cells, e.g. "t1"
    TITLE     heading printed above the form, e.g. "T1 Income Tax and Benefit Return"
    ORDER     sort key for printing (lower prints first)
    RESULTS   names of the cells that are the form's final answers (may be empty)
    def applies(situation): whether this form is needed, given the interview answers
    def cells(data, situation): a list of cells.Cell; `data` is the tax_data module
                for the year, `situation` the interview answers

Forms are added one at a time, each transcribed line by line from the CRA form
and cited in docs/SOURCES.md. Add a new module's name to FORM_MODULES below.
"""

import importlib

FORM_MODULES = [
    "t1",              # T1 Income Tax and Benefit Return (5000-R), Steps 2 to 4
    "schedule_3",      # Schedule 3, capital gains
    "schedule_5",      # Schedule 5, spouse and dependant amounts
    "schedule_8",      # Schedule 8 (CPP) and Form T2204 (EI overpayment)
    "schedule_9",      # Schedule 9, donations and gifts
    "schedule_11",     # Schedule 11, tuition and the Canada training credit
    "t1_federal_ws",   # Federal Worksheet
    "t1_federal_tax",  # T1 Step 5: Federal tax
    "schedule_6",      # Schedule 6, Canada workers benefit
    "t1_refund",       # T1 Step 6: Refund or balance owing
    "on428_ws",        # Worksheet ON428
    "on428a",          # Schedule ON428-A, LIFT credit
    "on428",           # Form ON428, Ontario tax
    "on479",           # Form ON479, Ontario credits
]


def load_forms():
    return [importlib.import_module("forms." + m) for m in FORM_MODULES]
