import unittest

from lean_corpus.track_e.formalmath_support import compiled_context, digest, support_receipt


class CompiledSupport(unittest.TestCase):
    def setUp(self):
        self.graph = {"Root": ["A", "B"], "A": ["C"], "B": ["C"], "C": [], "Other": []}
        self.pins = {name: digest(name) for name in self.graph}

    def context(self):
        return compiled_context("Root", self.graph, self.pins, lambda: None)

    def test_diamond_and_changed_context(self):
        modules, old = self.context()
        self.assertEqual(modules, {"Root", "A", "B", "C"})
        self.pins["C"] = digest("revised")
        self.assertNotEqual(old, self.context()[1])

    def test_missing_origin_and_cycle(self):
        del self.pins["B"]
        with self.assertRaises(ValueError):
            self.context()
        self.pins["B"] = digest("B")
        self.graph["C"] = ["Root"]
        with self.assertRaises(ValueError):
            self.context()

    def test_roles_are_independent(self):
        uses = {("A", "proof"): digest("p")}
        args = ("decl", "Root", self.context(), ["A"], ["A"], uses, digest("locals"))
        original = support_receipt(*args)
        self.assertEqual(original["holds"], [["type", "A"]])
        uses["A", "type"] = digest("t")
        self.assertEqual(support_receipt(*args)["holds"], [])
        self.assertNotEqual(original["evidence"], support_receipt(*args)["evidence"])

    def test_other_root_is_not_support(self):
        with self.assertRaises(ValueError):
            support_receipt("decl", "Root", self.context(), ["Other"], [], {}, digest("local"))

    def test_interruption(self):
        def stop():
            raise InterruptedError
        with self.assertRaises(InterruptedError):
            compiled_context("Root", self.graph, self.pins, stop)
