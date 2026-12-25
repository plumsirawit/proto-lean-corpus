"""Synthetic controls for the isolated processing-boundary diagnostic."""
import unittest

from lean_corpus.track_e.formalmath_exclusions import compare


class ExclusionTests(unittest.TestCase):
    def run_graph(self, owners, edges, holds, groups=None):
        groups = groups or {k: k for k in owners}
        return compare(groups, edges, owners, holds, guard=lambda: None)

    def test_shared_prerequisite_and_reentry(self):
        owners = dict(parent=0, sibling=0, middle=1, leaf=0)
        edges = [("parent", "sibling"), ("parent", "middle"), ("middle", "leaf")]
        before, after, paths = self.run_graph(owners, edges, {})
        self.assertEqual(before, {"parent", "sibling"})
        self.assertEqual(after, set(owners))
        self.assertEqual(paths["boundary"], {"middle": None, "leaf": None})
        for reason in ("direct", "withdrawn", "duplicate", "evaluation_split"):
            before, after, paths = self.run_graph(owners, edges, {"parent": [reason]})
            self.assertEqual(before | after, set())
            self.assertEqual(paths[reason]["leaf"], "middle")

    def test_cycle_external_and_overlapping_holds(self):
        owners = dict(a=None, b=0, c=1, d=0)
        edges = [("a", "b"), ("b", "c"), ("c", "b")]
        before, after, paths = self.run_graph(owners, edges, {"c": ["direct"]})
        self.assertEqual(before, {"d"})
        self.assertEqual(after, before)
        self.assertEqual(paths["unavailable"]["c"], "b")
        self.assertEqual(paths["direct"]["b"], "c")

    def test_aliases_and_high_fanout(self):
        owners = {str(i): i % 2 for i in range(1000)}
        owners.update(a=0, b=1)
        groups = {k: "root" if k in ("a", "b") else k for k in owners}
        edges = [("root", str(i)) for i in range(1000)]
        before, after, _ = self.run_graph(owners, edges, {}, groups)
        self.assertFalse(before)
        self.assertEqual(after, set(owners))
        self.assertFalse(self.run_graph(owners, edges, {"root": ["duplicate"]}, groups)[1])

    def test_malformed(self):
        for edges in [[("x", "y")], [("x", "x")], [("x", "z")] * 2]:
            with self.assertRaises(ValueError):
                self.run_graph({"x": 0, "z": 1}, edges, {})
