"""Invented families, sources and reader bindings."""
import unittest

from lean_corpus.track_e.formalmath_source_loss import failure_sets


class SourceLoss(unittest.TestCase):
    def run_case(self, **changes):
        args = dict(groups={1: "a", 2: "b", 3: "c", 4: "c", 5: "d", 6: "held"},
                    edges=[("a", "b"), ("b", "c"), ("c", "b")],
                    sources={"x": {1}, "y": {2, 3}, "z": {4}, "w": {5}},
                    cohorts={"one": {1, 2, 3, 4}, "two": {5}},
                    blocked={"held"}, guard=lambda: None)
        return failure_sets(**(args | changes))

    def test_alias_cycle_and_independent_reader(self):
        report = self.run_case()
        self.assertEqual(report["direct"]["c"], {"y", "z"})
        self.assertEqual(report["required"], {"a": {"x"}, "b": {"x", "y", "z"},
                                              "c": {"x", "y", "z"}, "d": {"w"}})
        self.assertEqual(len(report["suspended"]), 16)
        self.assertEqual(report["suspended"][frozenset("z")], {"one"})
        self.assertEqual(report["suspended"][frozenset("xw")], {"one", "two"})

    def test_whole_reader_even_if_source_rows_already_held(self):
        report = self.run_case(blocked={"a"})
        self.assertEqual(report["required"], {"d": {"w"}})
        self.assertEqual(report["suspended"][frozenset("x")], {"one"})

    def test_external_parent_and_cross_split_remain_held(self):
        for parent in ("held", "d"):
            report = self.run_case(edges=[(parent, "a"), ("a", "b")])
            self.assertTrue({"a", "b"}.isdisjoint(report["required"]))

    def test_invalid_scope(self):
        for change in [dict(sources={"x": {1}, "y": {1, 2, 3, 4, 5}}),
                       dict(cohorts={"one": {1, 2, 3}}), dict(blocked={"unknown"}),
                       dict(edges=[("a", "missing")]), dict(sources={})]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.run_case(**change)

    def test_stop(self):
        with self.assertRaises(InterruptedError):
            self.run_case(guard=lambda: (_ for _ in ()).throw(InterruptedError()))
