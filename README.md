# Canadian-Taxes

A calculator for one Canadian personal income tax return (the T1 Income Tax and
Benefit Return), in the style of [py1040](https://github.com/b-k/py1040). It targets
the 2026 tax year.

> **Status:** early setup. The calculation engine and the interview work, and the
> 2026 federal tax brackets and non-refundable credit amounts are in
> `tax_data/y2026.py`. The T1 return calculates total, net and taxable income
> (Steps 2 to 4, `forms/t1.py`, with capital gains from Schedule 3,
> `forms/schedule_3.py`) and net federal tax (Step 5,
> `forms/t1_federal_tax.py`, with the Federal Worksheet, `forms/t1_federal_ws.py`, Schedule 5,
> `forms/schedule_5.py`, Schedule 8 with Form T2204, `forms/schedule_8.py`, Schedule 9,
> `forms/schedule_9.py`, and Schedule 11, `forms/schedule_11.py`). Step 6 (`forms/t1_refund.py`, with the
> Canada workers benefit from Schedule 6, `forms/schedule_6.py`) works out the
> refund or balance owing. Ontario tax is calculated (Form ON428,
> `forms/on428.py`, with Worksheet ON428, `forms/on428_ws.py`, and the LIFT credit from Schedule
> ON428-A, `forms/on428a.py`), and so are the Ontario refundable credits
> (Form ON479, `forms/on479.py`); for the other provinces and territories, provincial tax
> (line 42800) is not calculated yet: enter it by hand, or the refund will be
> too high. Rates and form lines are added form by form, each taken from official Canada
> Revenue Agency (CRA) and provincial sources and cited in
> [docs/SOURCES.md](docs/SOURCES.md).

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
