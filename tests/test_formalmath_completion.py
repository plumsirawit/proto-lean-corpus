import unittest

from lean_corpus.track_e.formalmath_completion import inventory


class Completion(unittest.TestCase):
    def setUp(self):
        self.units = {"a": ("shared", [1, 2]), "b": ("shared", [3]), "c": ("other", [4])}

    def test_hold_affects_family_but_does_not_excuse_a_missing_sibling(self):
        plan = inventory(self.units, {"a"})
        self.assertEqual(plan.held_actions, {1, 2, 3})
        self.assertFalse(plan.complete({"c"}, 1, {"other"}))
        self.assertFalse(plan.complete({"b", "c"}, 2, set()))
        self.assertTrue(plan.complete({"b", "c"}, 1, {"other"}))

    def test_no_silent_waiver(self):
        plan = inventory(self.units, {"a", "b"})
        self.assertTrue(plan.complete({"c"}, 1, {"other"}))
        for args in [({"b", "c"}, 1, set()), ({"c"}, 1, {"shared"}), ({"c"}, 0, set())]:
            with self.assertRaises(ValueError):
                plan.complete(*args)

    def test_exact_coverage(self):
        self.assertFalse(inventory(self.units, set()).complete({"a", "b"}, 0, set()))
        with self.assertRaises(ValueError):
            inventory(self.units, {"unlisted"})
        for bad in [("new", [3]), ("new", []), ("new", [5, 5]), ("", [5])]:
            with self.assertRaises(ValueError):
                inventory(dict(self.units, d=bad), set())
