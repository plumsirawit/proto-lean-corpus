"""Invented vectors for the independent ordered-goal reader comparison."""

from itertools import product
import unittest

from lean_corpus.track_e.formalmath_goal_projection import measure, project


class GoalProjectionTest(unittest.TestCase):
    def test_shared_suffix_and_literal_tactics(self):
        end = "α" * 1200
        records = [(["A", end], "t"), (["B", end], "t"),
                   ([end], "t "), (["A", end], "t")]
        result = measure(records)
        self.assertEqual(result, measure(reversed(records)))
        self.assertEqual(result["observations"], 4)
        self.assertEqual(result["full_arrays"], 3)
        self.assertEqual(result["visible_arrays"], 1)
        self.assertEqual(result["collision_groups"], 1)
        self.assertEqual(result["pairs"], 3)
        self.assertEqual(result["visible_pairs"], 2)
        self.assertEqual(result["main_lost"], 2)

    def test_exact_boundary(self):
        self.assertEqual(project(["x", "β" * 1198]).removed, 0)
        p = project(["x", "β" * 1199])
        self.assertIsNone(p.suffix[0])
        self.assertEqual(p.lost_goals, 1)
        self.assertFalse(p.partial_goal)
        self.assertNotEqual(project(["GSEP", "a"]), project(["GSEP\na"]))

    def test_partial_main_and_later_goal(self):
        rows = [(["abc", "z"], "t"), (["a", "b", "12345"], "t")]
        result = measure(rows, limit=4)
        self.assertEqual(result["truncated"], 2)
        self.assertEqual(result["multi_main_partial"], 1)
        self.assertEqual(result["whole_goals_lost"], 2)
        self.assertEqual(result["main_lost"], 1)
        self.assertEqual(result["later_partial"], 1)

    def test_match_explicit_token_slices(self):
        for goals in product(["a", "e\u0301", "🙂", "a\n\nb"], repeat=3):
            tokens = [*goals[0], None, *goals[1], None, *goals[2]]
            for limit in range(1, len(tokens) + 2):
                p = project(goals, limit)
                self.assertEqual(p.suffix, tuple(tokens[-limit:]))
                self.assertEqual(p.removed, len(tokens) - len(p.suffix))

    def test_invalid_input(self):
        for goals in ("flat", [], [""], ["\0"], ["\ud800"], [True]):
            with self.assertRaises(ValueError):
                project(goals)
        for limit in (True, 0, -1, 1.5):
            with self.assertRaises(ValueError):
                project(["g"], limit)
