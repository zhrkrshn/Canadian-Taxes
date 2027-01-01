import unittest

from cells import Cell, CellSet, CycleError, MissingCell


def toy_set():
    cs = CellSet()
    cs.add_form("toy", [
        Cell("a", "1", "Input A", flags="u"),
        Cell("b", "2", "Input B", flags="u"),
        Cell("total", "3", "A plus B", lambda cv: cv("a") + cv("b")),
        Cell("half", "4", "Half of total", lambda cv: cv("total") / 2),
    ])
    cs.inputs = {"a": 10, "b": 30}
    return cs


class CellSetTest(unittest.TestCase):
    def test_computes_through_dependencies(self):
        cs = toy_set()
        self.assertEqual(cs.value("half"), 20)
        self.assertEqual(cs.deps["half"], {"total"})
        self.assertEqual(cs.deps["total"], {"a", "b"})

    def test_missing_input_is_zero(self):
        cs = toy_set()
        cs.inputs = {"a": 5}
        self.assertEqual(cs.value("total"), 5)

    def test_unknown_cell(self):
        cs = toy_set()
        cs.add_form("bad", [Cell("oops", "", "", lambda cv: cv("nope"))])
        with self.assertRaises(MissingCell):
            cs.value("oops")

    def test_cycle(self):
        cs = CellSet()
        cs.add_form("loop", [
            Cell("x", "", "", lambda cv: cv("y")),
            Cell("y", "", "", lambda cv: cv("x")),
        ])
        with self.assertRaises(CycleError):
            cs.value("x")

    def test_duplicate_name(self):
        cs = toy_set()
        with self.assertRaises(ValueError):
            cs.add_form("dup", [Cell("a", "", "")])

    def test_graphviz(self):
        cs = toy_set()
        cs.compute("half")
        dot = cs.to_graphviz("half")
        self.assertIn('"total" -> "half";', dot)
        self.assertIn('"a" -> "total";', dot)


if __name__ == "__main__":
    unittest.main()
