"""Synthetic request boundaries and directed dependencies only."""
import unittest

from lean_corpus.track_e.formalmath_admission import digest
from lean_corpus.track_e.formalmath_incremental import extend_history


class IncrementTests(unittest.TestCase):
    def setUp(self):
        self.h = [digest(i) for i in range(6)]
        a, b, c, d, e, f = self.h
        groups = {h: digest([h]) for h in self.h[:4]}
        self.old = dict(groups=groups, links=[[groups[b], groups[c]]], depth={})
        self.boundary = dict(history=digest(self.old), expires=20,
                             stopped=[groups[a]], active=sorted([groups[b], groups[c]]),
                             held=[groups[d]], groups={h: groups[h] for h in [b, c, d]})
        self.units = {h: dict(ids=[h], screen_family=h, local_family=h) for h in self.h}
        self.features = {h: dict(qualified=h, structural=h, normalized=h) for h in self.h}
        self.rows = {h: dict(pair_id=h, declaration=h, family=h, visible_group=h, goals=[h])
                     for h in self.h}
        self.refs = {a: [], b: [f], c: [b], d: [], e: [a], f: [e]}

    def run_check(self, pending=(), **changes):
        options = dict(expected=digest(self.boundary), now=10, guard=lambda: None)
        return extend_history(self.old, self.boundary, self.units, self.features,
                              self.rows, [], self.refs, self.h[4:], pending=pending,
                              **(options | changes))

    def test_new_downstream_path_reenters_history(self):
        graph, prior = self.run_check()
        self.assertEqual(prior, set(self.h[1:3]))
        self.assertEqual(graph["depth"][self.h[2]], 4)

    def test_preserve_signed_hold_and_direction(self):
        self.refs[self.h[4]] = [self.h[3]]
        self.assertEqual(len(self.run_check()[1]), 2)
        self.refs[self.h[4]] = []
        self.assertFalse(self.run_check()[1])
        self.assertEqual(len(self.run_check([self.h[5]])[1]), 2)

    def test_missing_status_and_expiry(self):
        with self.assertRaisesRegex(ValueError, "expired"):
            self.run_check(now=20)
        self.boundary["held"] = []
        with self.assertRaisesRegex(ValueError, "incomplete disposition"):
            self.run_check()

    def test_changed_old_edge_and_family(self):
        self.refs[self.h[2]] = []
        with self.assertRaisesRegex(ValueError, "predecessor links"):
            self.run_check()
        self.features[self.h[5]]["normalized"] = self.h[0]
        with self.assertRaisesRegex(ValueError, "family drift"):
            self.run_check()

    def test_inconsistent_or_unbound_inputs(self):
        with self.assertRaisesRegex(ValueError, "increment coverage"):
            self.run_check([self.h[2]])
        with self.assertRaisesRegex(ValueError, "unbound"):
            self.run_check(expected=digest("different"))
        self.boundary["groups"].pop(self.h[1])
        with self.assertRaisesRegex(ValueError, "predecessor restriction"):
            self.run_check()
