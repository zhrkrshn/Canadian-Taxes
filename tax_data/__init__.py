"""Rates, brackets and amounts for each tax year, one module per year.

Every figure in these modules must come from an official source (Canada Revenue
Agency, the Department of Finance, or a provincial finance ministry), cited in a
comment next to the figure and listed in docs/SOURCES.md.
"""

import importlib


def load(year):
    try:
        return importlib.import_module("tax_data.y%d" % year)
    except ModuleNotFoundError:
        raise SystemExit("No tax data for %d yet. See tax_data/__init__.py." % year)


def load_province(year, province):
    """The module for a province or territory, e.g. tax_data.y2026_on."""
    try:
        return importlib.import_module("tax_data.y%d_%s" % (year, province.lower()))
    except ModuleNotFoundError:
        return None
