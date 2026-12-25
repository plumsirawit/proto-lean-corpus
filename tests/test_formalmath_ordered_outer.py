"""Generated ordered goals only."""
import unittest

import test_formalmath_outer as fixtures
from lean_corpus.track_e.formalmath_ordered_outer import outer_chain


class Ordered(unittest.TestCase):
    def setUp(self):
        f = self.case = fixtures.Outer()
        f.setUp()
        self.change(["⊢ True", "⊢ False"])

    def change(self, goals):
        f = self.case
        old = f.keys[-1]
        row = f.rows.pop(old)
        d = f.ds.pop(old)
        new = fixtures.a.literal_id(goals, row["tactic"])
        row.update(goals=goals, pair_id=new)
        d["row"] = fixtures.a.digest(row)
        f.rows[new], f.ds[new], f.keys[-1] = row, d, new
        f.steps[0].update(ids_after=[2, 3], after=goals[:])
        f.steps[1].update(ids_before=[2, 3], before=goals[:], pair_id=new)

    def evaluate(self):
        f = self.case
        return outer_chain(f.binding, f.keys, f.rows, f.ds, f.pin)

    def test_ordered_chain(self):
        self.assertEqual([s["label"] for s in self.evaluate().values()], ["C", "A"])
        with self.assertRaises(ValueError):
            self.case.project()

    def test_reordered_goals_or_identifiers(self):
        for field in ("after", "ids_after"):
            self.case.steps[0][field].reverse()
            with self.assertRaises(ValueError):
                self.evaluate()
            self.case.steps[0][field].reverse()

    def test_identical_goals_still_require_ordered_ids(self):
        self.change(["⊢ True", "⊢ True"])
        self.case.steps[1]["ids_before"].reverse()
        with self.assertRaises(ValueError):
            self.evaluate()

    def test_unmatched_count(self):
        self.case.steps[1]["ids_before"].pop()
        with self.assertRaises(ValueError):
            self.evaluate()

    def test_lossy_input(self):
        self.change(["⊢ True", "x" * 1200])
        with self.assertRaises(ValueError):
            self.evaluate()

    def test_unclosed(self):
        self.case.steps[1].update(ids_after=[5], after=["⊢ True"])
        with self.assertRaises(ValueError):
            self.evaluate()
