"""Canadian personal income tax calculator.

Run this script three times:

1. It copies interview_template.py to interview.py. Answer the questions there.
2. It writes inform.py, listing the amounts your situation needs (from your
   T4, T5 and other slips and receipts). Fill them in.
3. It calculates your return and prints it line by line.
"""

import pathlib
import runpy
import shutil
import sys

import forms
import tax_data
from cells import CellSet

HERE = pathlib.Path(__file__).resolve().parent
INTERVIEW = HERE / "interview.py"
INFORM = HERE / "inform.py"
PROVINCES = {"AB", "BC", "MB", "NB", "NL", "NS", "NT", "NU", "ON", "PE",
             "QC", "SK", "YT"}


def read_interview():
    if not INTERVIEW.exists():
        shutil.copyfile(HERE / "interview_template.py", INTERVIEW)
        print("Have generated interview.py. Please fill it in and rerun this script.")
        sys.exit(0)
    answers = runpy.run_path(str(INTERVIEW))
    if answers.get("province") not in PROVINCES:
        sys.exit("Please set `province` in interview.py and rerun this script.")
    if not answers.get("birth_year"):
        sys.exit("Please set `birth_year` in interview.py and rerun this script.")
    return {k: v for k, v in answers.items() if not k.startswith("__")}


def build(situation):
    data = tax_data.load(situation["tax_year"])
    cs = CellSet()
    cs.situation = situation
    active = [f for f in forms.load_forms() if f.applies(situation)]
    for f in active:
        cs.add_form(f.FORM_ID, f.cells(data, situation))
    return cs, sorted(active, key=lambda f: f.ORDER)


def write_inform(cs):
    with open(INFORM, "w") as out:
        out.write("# Amounts for your return. Fill in each one and rerun taxes.py.\n")
        for c in cs.input_cells():
            if not c.situation(cs.situation):
                continue
            label = "Line %s: %s" % (c.line, c.text) if c.line else c.text
            out.write("\n# %s\n%s = 0\n" % (label, c.name))


def read_inform(cs):
    values = runpy.run_path(str(INFORM))
    cs.inputs = {c.name: values.get(c.name, 0) for c in cs.input_cells()}


def print_form(cs, form, show_optional_zeros):
    rows = []
    for c in cs.form_cells(form.FORM_ID):
        if not c.situation(cs.situation) or c.name not in cs.values:
            continue
        v = cs.values[c.name]
        if v == 0 and c.is_optional and not show_optional_zeros:
            continue
        rows.append((c.line, c.text, v))
    if not rows:
        return
    print(">>>>>>>>>> %s <<<<<<<<<<" % form.TITLE)
    width = max(len(r[1]) for r in rows)
    for line, text, v in rows:
        print("%6s | %-*s | %12.2f" % (line, width, text, v))
    print()


def main():
    situation = read_interview()
    cs, active = build(situation)
    if not active:
        sys.exit("No forms are implemented yet.")
    if not INFORM.exists():
        write_inform(cs)
        print("Have generated inform.py. Please fill it in and rerun this script.")
        sys.exit(0)
    read_inform(cs)

    results = [r for f in active for r in f.RESULTS]
    cs.compute(*results)
    for f in active:
        print_form(cs, f, situation.get("show_optional_zeros", False))

    if results:
        with open(HERE / "graph.dot", "w") as g:
            g.write(cs.to_graphviz(results[-1]))


if __name__ == "__main__":
    main()
