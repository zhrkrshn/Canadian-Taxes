"""The cell engine.

Each line of a tax form is a Cell. A cell either holds a value the user enters
(flag ``u``) or a calculation over other cells. Cells are kept in a
``CellSet``, which evaluates them on demand, remembers which cells each one
read (so the dependency graph can be drawn), and reports cycles or missing
cells by name.

A calculation is a Python function that takes one argument, ``cv``, and
calls ``cv("cell_name")`` to read the value of another cell. For example::

    Cell("total_income", "15000", "Total income",
         lambda cv: cv("employment_income") + cv("other_income"))
"""

from dataclasses import dataclass, field
from typing import Callable, Optional


@dataclass
class Cell:
    name: str
    line: str                    # CRA line number, e.g. "10100"; "" if none
    text: str                    # Description as printed on the form
    calc: Optional[Callable] = None
    flags: str = ""              # "u": user input; "o": optional, hide when zero
    form: str = ""               # Set by the form module that defines the cell
    situation: Callable = field(default=lambda s: True)  # Show on this return?

    @property
    def is_input(self):
        return "u" in self.flags

    @property
    def is_optional(self):
        return "o" in self.flags


class MissingCell(KeyError):
    pass


class CycleError(RuntimeError):
    pass


class CellSet:
    def __init__(self):
        self.cells = {}
        self.inputs = {}         # name -> value supplied by the user
        self.situation = {}      # interview answers
        self.values = {}
        self.deps = {}           # name -> set of cell names it read
        self._stack = []

    def add_form(self, form_name, cells):
        for c in cells:
            if c.name in self.cells:
                raise ValueError("Duplicate cell name: " + c.name)
            c.form = form_name
            self.cells[c.name] = c

    def reset(self):
        self.values.clear()
        self.deps.clear()

    def value(self, name):
        if name not in self.cells:
            raise MissingCell(name)
        if self._stack:
            self.deps.setdefault(self._stack[-1], set()).add(name)
        if name in self.values:
            return self.values[name]
        if name in self._stack:
            raise CycleError(" -> ".join(self._stack + [name]))

        cell = self.cells[name]
        self._stack.append(name)
        try:
            if cell.is_input or cell.calc is None:
                result = self.inputs.get(name, 0)
            else:
                result = cell.calc(self.value)
        finally:
            self._stack.pop()
        self.values[name] = result
        return result

    def compute(self, *names):
        for n in names:
            self.value(n)

    def form_cells(self, form_name):
        return [c for c in self.cells.values() if c.form == form_name]

    def input_cells(self):
        return [c for c in self.cells.values() if c.is_input]

    def to_graphviz(self, root):
        lines = ["digraph {", '  rankdir="LR";']
        seen = set()

        def walk(n):
            if n in seen:
                return
            seen.add(n)
            for parent in sorted(self.deps.get(n, ())):
                lines.append('  "%s" -> "%s";' % (parent, n))
                walk(parent)

        walk(root)
        lines.append("}")
        return "\n".join(lines) + "\n"
