"""Builds a CellSet from the registered forms, for tests."""

from cells import CellSet
from forms import FORM_MODULES, load_forms
from tax_data import load

Y = load(2026)


def build(situation, inputs, provincial=True):
    """All registered forms (federal only if provincial is False), with inputs
    checked: each must be a cell that is entered, not calculated."""
    cs = CellSet()
    cs.situation = situation
    for name, f in zip(FORM_MODULES, load_forms()):
        if provincial or not name.startswith("on"):
            cs.add_form(f.FORM_ID, f.cells(Y, situation))
    unknown = set(inputs) - set(cs.cells)
    assert not unknown, unknown
    not_inputs = [n for n in inputs if not cs.cells[n].is_input]
    assert not not_inputs, "calculated, not entered: %s" % not_inputs
    cs.inputs = inputs
    return cs
