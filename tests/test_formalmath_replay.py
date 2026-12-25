"""Artificial historical targets only."""
import unittest

from lean_corpus.track_e.formalmath_replay import CHANNELS, compare, digest


class Replay(unittest.TestCase):
    def setUp(self):
        self.a, self.b, self.c = sorted(map(digest, range(3)))
        self.x, self.y = sorted(map(digest, (4, 5)))
        self.bindings = {h: [digest(h), self.x if h != self.c else self.y]
                         for h in (self.a, self.b, self.c)}
        self.status = dict.fromkeys(self.bindings, "active")
        self.outcomes = {k: {h: [False] * 3 for h in self.bindings} for k in CHANNELS}
        self.outcomes["mini_native"][self.b][2] = True
        self.outcomes["math_surface"][self.c][1] = True
        self.lines = [dict(family=k, withdrawal="active", disposition=disp,
                           members=[dict(handle=h, family=k, binding=digest(h)) for h in members])
                      for k, disp, members in ((self.x, "pending", [self.a, self.b]),
                                               (self.y, "continue", [self.c]))]

    def check(self):
        return compare(self.bindings, self.status, self.outcomes, expected=digest(self.lines),
                       subset=digest([self.c]), guard=lambda: None)

    def test_strict_family(self):
        self.assertEqual(self.check(), dict(families=2, members=3, decisions_match=True,
                                            subset_match=True))

    def test_missed_trigger(self):
        self.outcomes["mini_native"][self.b][2] = False
        self.assertFalse(self.check()["decisions_match"])
        self.assertFalse(self.check()["subset_match"])

    def test_wrong_binding_even_when_same_subset(self):
        self.bindings[self.a][0] = digest(100)
        self.assertTrue(self.check()["subset_match"])
        self.assertFalse(self.check()["decisions_match"])

    def test_withdrawal(self):
        self.status[self.a] = "revoked"
        self.assertFalse(self.check()["decisions_match"])
        self.lines[0]["withdrawal"] = "revoked"
        self.assertTrue(self.check()["decisions_match"])

    def test_bad_coverage(self):
        self.outcomes["fallback"].pop(self.b)
        with self.assertRaises(ValueError):
            self.check()
