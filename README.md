# Canadian-Taxes

A calculator for one Canadian personal income tax return (the T1 Income Tax and
Benefit Return), in the style of [py1040](https://github.com/b-k/py1040). It targets
the 2026 tax year.

> **Status:** a complete 2026 return for Ontario residents, for the common
> situations listed below. Other provinces and territories get the federal
> return only: enter their provincial tax (line 42800) and credits (line 47900)
> by hand, or the refund will be too high. The 2026 CRA forms are not yet
> published, so each form follows the 2025 layout with 2026 figures from
> official sources; every figure is cited in [docs/SOURCES.md](docs/SOURCES.md),
> and those that still need a 2026 source are marked to re-check there.

### What is calculated

| Part of the return | Forms | Module |
| --- | --- | --- |
| Total, net and taxable income (Steps 2 to 4) | T1, Schedule 3 (capital gains) | `forms/t1.py`, `forms/schedule_3.py` |
| Federal tax (Step 5) | T1, Federal Worksheet, Schedule 5 (spouse and dependants), Schedule 8 and Form T2204 (CPP and EI), Schedule 9 (donations), Schedule 11 (tuition) | `forms/t1_federal_tax.py`, `forms/t1_federal_ws.py`, `forms/schedule_5.py`, `forms/schedule_8.py`, `forms/schedule_9.py`, `forms/schedule_11.py` |
| Refund or balance owing (Step 6) | T1, Schedule 6 (Canada workers benefit) | `forms/t1_refund.py`, `forms/schedule_6.py` |
| Ontario tax | Form ON428, Worksheet ON428, Schedule ON428-A (LIFT) | `forms/on428.py`, `forms/on428_ws.py`, `forms/on428a.py` |
| Ontario credits | Form ON479, Worksheet ON479, Schedule ON479-A (CARE) | `forms/on479.py` |

### What you still enter by hand

These come from forms this program does not calculate. `inform.py` asks for
each one, with the form to use:

- Amounts from slips and other forms that are themselves the source: income
  slips, RRSP and FHSA deductions, child care expenses (Form T778), moving
  expenses, union dues, instalments, tax deducted.
- Amounts transferred from a spouse or common-law partner (Schedule 2 and
  Schedule ON(S2)) and tuition transferred from a child (line 32400): these
  need the other person's return.
- Pension income splitting (Form T1032): also needs both returns.
- Minimum tax (Form T691), tax on split income (Form T1206), foreign tax
  credits (Forms T2209 and T2036), and unused Ontario tuition from before 2017
  (Schedule ON(S11)).
- The federal Top-Up Tax Credit (line 34990): its 2026 calculation is not yet
  published.
- Net capital losses of other years (line 25300) and other carryforwards from
  your notice of assessment.

## How it works

You run `taxes.py` three times:

1. `python3 taxes.py` creates `interview.py`. Open it and answer the questions
   about your situation: province of residence, year of birth, spouse,
   dependants, kinds of income, and so on.
2. `python3 taxes.py` again creates `inform.py`, which lists only the amounts your
   situation needs, each labelled with its CRA line number. Fill them in from your
   T4, T5 and other slips and receipts.
3. `python3 taxes.py` once more calculates your return and prints it line by line,
   following the CRA forms. It also writes `graph.dot`, a dependency graph of the
   lines (`make graph.png` draws it with Graphviz).

`interview.py`, `inform.py` and `graph.dot` hold your own information and are
ignored by git.

## Layout

| Path | What it holds |
| --- | --- |
| `taxes.py` | The driver: interview, input form, calculation, printing |
| `cells.py` | The cell engine: each form line is a cell that is entered or calculated from other cells |
| `interview_template.py` | The questions copied to `interview.py` |
| `forms/` | One module per CRA form or schedule, transcribed line by line |
| `tax_data/` | One module per tax year: brackets, rates and credit amounts |
| `tests/` | Unit tests (`make test`) |
| `docs/SOURCES.md` | The official source for every form and figure |

## Adding a form

Each form module lists its lines as cells:

```python
Cell("net_income", "23600", "Net income",
     lambda cv: max(0, cv("total_income") - cv("total_deductions")))
```

A cell has a name, the CRA line number, the text from the form, and either a
calculation (a function that reads other cells through `cv`) or the flag `u` for an
amount the user enters. See `forms/__init__.py` for what a module must define.

## Caveats

This program is not a tax advisor, and it is not affiliated with or endorsed by the
Canada Revenue Agency. It is a calculator that can help you check a return prepared
another way. Check every result against the official forms before you file.
