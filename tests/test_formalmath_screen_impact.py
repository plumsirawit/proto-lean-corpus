"""Synthetic post-screen dependency and predecessor checks."""
import unittest

from lean_corpus.track_e.formalmath_admission import digest
from lean_corpus.track_e.formalmath_screen_impact import screen_impact


class ImpactTests(unittest.TestCase):
    def setUp(self):
        self.a, self.b, self.c, self.d, self.e = (digest(i) for i in range(5))
        a, b, c, d, e = self.a, self.b, self.c, self.d, self.e
        self.graph = dict(groups=dict(zip("abcdef", (a, b, c, d, e, e))),
                          depth={}, links=[[d, a], [a, b], [b, e], [e, d]])
        self.old = dict(active=[a, b], stopped=[c], held=[], groups={"a": a, "b": b},
                        expires=20)
        self.new = {"d": d, "e": e, "f": e}
        self.results = {d: "continue", e: "continue"}

    def check(self, **kwargs):
        defaults = dict(paths_pin=digest(self.graph), boundary_pin=digest(self.old),
                        extra=[], mandatory=[], now=18, guard=lambda: None)
        return screen_impact(self.graph, self.old, self.new, self.results, **(defaults | kwargs))

    def test_cycle_and_late_restriction(self):
        self.assertEqual(self.check(), (set(), set()))
        expected = ({self.d, self.e}, {self.a, self.b})
        self.assertEqual(self.check(extra=[self.d]), expected)
        self.results[self.e] = "pending"
        self.assertEqual(self.check(mandatory=[self.e]), expected)

    def test_direction_and_stopped_ancestor(self):
        self.graph["links"] = [[self.a, self.d], [self.c, self.e]]
        self.assertEqual(self.check(extra=[self.d]), ({self.d, self.e}, set()))

    def test_missing_member_or_disposition(self):
        del self.new["f"]
        with self.assertRaisesRegex(ValueError, "member coverage"):
            self.check()
        self.new["f"] = self.e
        del self.results[self.d]
        with self.assertRaisesRegex(ValueError, "incomplete screening"):
            self.check()

    def test_unjustified_clearance(self):
        with self.assertRaisesRegex(ValueError, "missing restriction"):
            self.check(mandatory=[self.d])
        self.graph["depth"]["e"] = 2
        with self.assertRaisesRegex(ValueError, "missing restriction"):
            self.check()

    def test_stale_or_tampered(self):
        with self.assertRaisesRegex(ValueError, "expired"):
            self.check(now=20)
        with self.assertRaisesRegex(ValueError, "unbound"):
            self.check(boundary_pin=digest(None))
        self.graph["links"].append([self.a, self.b])
        with self.assertRaisesRegex(ValueError, "invalid dependency"):
            self.check()

    def test_changes_during_walk(self):
        calls = []

        def change():
            calls.append(1)
            if len(calls) == 1:
                return
            self.old["expires"] += 1

        with self.assertRaisesRegex(ValueError, "graph drift"):
            self.check(guard=change)
