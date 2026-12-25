import unittest
from lean_corpus.track_e.formalmath_premise_audit import direct_support, compare_support


class PremiseAudit(unittest.TestCase):
    def setUp(self):
        self.name = [[[], "A"], 3]
        self.const = ["const", self.name, []]
        self.graph = [0, [self.const]]
        self.ref = [self.name, "Example", True]

    def test_preserves_numeric_and_escaped_names(self):
        other = [[], "A.3"]
        graph = [2, [self.const, ["const", other, []], ["app", 0, 1]]]
        self.assertEqual(direct_support(graph, [self.ref, [other, None, True]]),
                         ({("A", 3): "Example", ("A.3",): None}, set()))

    def test_missing_extra_unknown_and_ambiguous(self):
        for rows in ([], [self.ref, self.ref], [[self.name, "A", 1]],
                     [self.ref, [[[], "B"], None, True]], [[self.name, None, False]]):
            with self.assertRaises(ValueError):
                direct_support(self.graph, rows)

    def test_projection_and_local_reference(self):
        graph = [1, [["bvar", 0], ["proj", self.name, 0, 0]]]
        self.assertEqual(direct_support(graph, []), ({}, {("A", 3)}))
        self.assertEqual(compare_support([(graph, []), (self.graph, [self.ref])]),
                         ({("A", 3): "Example"}, {("A", 3)}))

    def test_module_disagreement(self):
        with self.assertRaises(ValueError):
            compare_support([(self.graph, [self.ref]), (self.graph, [[self.name, None, True]])])

    def test_hidden_data(self):
        with self.assertRaises(ValueError):
            direct_support([1, [self.const, ["bvar", 0]]], [])
