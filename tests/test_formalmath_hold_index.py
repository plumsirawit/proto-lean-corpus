"""Synthetic incremental holds, separate from any live split."""
import unittest
from itertools import permutations

from lean_corpus.track_e.formalmath_hold_index import HoldIndex


class HoldIndexTests(unittest.TestCase):
    def test_late_edges_alias_and_withdrawal(self):
        events = [("edge", "b", "c"), ("alias", "b", "a"),
                  ("edge", "c", "d"), ("hold", "a", None)]
        commits = set()
        for order in permutations(events):
            index = HoldIndex("abcde")
            changes = set()
            for event in order:
                change = index.extend([event], guard=lambda: None)
                self.assertFalse(changes & change)
                changes.update(change)
            self.assertEqual(changes, set("abcd"))
            self.assertFalse(index.extend(order, guard=lambda: None))
            commits.add(index.commitment())
        self.assertEqual(len(commits), 1)

    def test_no_reverse_propagation(self):
        index = HoldIndex("abc")
        self.assertEqual(index.extend([("edge", "a", "b"), ("hold", "b", None),
                                       ("edge", "a", "c")], guard=lambda: None), {"b"})

    def test_reject_unknown_before_mutation(self):
        index = HoldIndex("ab")
        pin = index.commitment()
        with self.assertRaises(ValueError):
            index.extend([("hold", "a", None), ("edge", "a", "x")], guard=lambda: None)
        self.assertEqual(pin, index.commitment())
