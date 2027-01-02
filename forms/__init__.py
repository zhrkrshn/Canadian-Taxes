"""Tax forms, one module per form or schedule.

Each module defines:

    FORM_ID   short id used to group cells, e.g. "t1"
    TITLE     heading printed above the form, e.g. "T1 Income Tax and Benefit Return"
    ORDER     sort key for printing (lower prints first)
    RESULTS   names of the cells that are the form's final answers (may be empty)
    def applies(situation): whether this form is needed, given the interview answers
    def cells(data): a list of cells.Cell; `data` is the tax_data module for the year

Forms are added one at a time, each transcribed line by line from the CRA form
and cited in docs/SOURCES.md. Add a new module's name to FORM_MODULES below.
"""

import importlib

FORM_MODULES = [
    "t1",            # T1 Income Tax and Benefit Return (5000-R), Steps 2 to 4
    # "schedule_1",  # Federal Tax (5000-S1)
]


def load_forms():
    return [importlib.import_module("forms." + m) for m in FORM_MODULES]
