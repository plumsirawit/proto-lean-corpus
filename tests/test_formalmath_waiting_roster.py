"""Synthetic controls for joined waiting rosters and custody-only audit strata."""
from hashlib import sha256
import unittest

from lean_corpus.track_e import formalmath_distance as gaps
from lean_corpus.track_e import formalmath_waiting_roster as roster
from lean_corpus.track_e.formalmath_audit_compare import _seal, triggered
from lean_corpus.track_e.formalmath_queue import digest, wire


class Waiting(unittest.TestCase):
    def setUp(self):
        a, b, c, d = self.handles = [digest(i) for i in range(4)]
        part = {h: digest([h]) for h in self.handles}
        ids = [digest(["action", h]) for h in self.handles]
        self.args = dict(
            units={h: dict(ids=[k]) for h, k in zip(self.handles, ids)},
            features={h: dict(name_hash=h, dependencies=deps)
                      for h, deps in zip(self.handles, [[], [a], [], []])},
            partition=part, states=dict.fromkeys(ids, "active"),
            strata={h: {k: [digest(k)] for k in ("source", "topic", "length", "derivation")}
                    for h in part})
        other = digest("external")
        self.history = dict(groups={**part, digest(5): other}, depth={c: 1},
                            links=[[other, part[a]], [part[a], part[b]], [part[d], other]])

    def assemble(self, **changes):
        return roster.assemble(**(self.args | changes), history=self.history,
                               expected=digest(self.history), guard=lambda: None)

    def test_external_parent_and_direction(self):
        plan = self.assemble()
        self.assertEqual([plan["members"][h]["ready"] for h in self.handles],
                         [False, False, False, True])
        self.assertEqual(len(plan["boundary"]), 1)
        self.assertEqual(len(plan["inherited"]), 1)

    def test_unknown_state(self):
        with self.assertRaises(ValueError):
            self.assemble(states={})
        s = self.args["states"].copy()
        s[list(s)[-1]] = "pending"
        self.assertEqual(len(self.assemble(states=s)["held"]), 4)

    def test_partial_family_or_missing_edge(self):
        self.history["links"].pop(1)
        with self.assertRaisesRegex(ValueError, "dependency projection"):
            self.assemble()
        self.history["groups"][digest(5)] = self.args["partition"][self.handles[0]]
        with self.assertRaisesRegex(ValueError, "incomplete family"):
            self.assemble()


class Bands(unittest.TestCase):
    def test_inclusive_edges(self):
        for shared, band in [(75, 0), (74, 1), (70, 5), (60, 15), (59, 100)]:
            self.assertEqual(gaps._bucket("type", shared, 100, 103), band)
        self.assertEqual(gaps._bucket("surface", 89, 100, 200), 1)
        self.assertEqual(gaps._bucket("surface", 90, 100, 200), 0)
        self.assertEqual(gaps._bucket("surface", 70, 85, 85), 0)

    def test_exact_equivalence(self):
        for channel in ("type", "surface"):
            for a in range(1, 22):
                for b in range(1, 22):
                    for common in range(1, min(a, b) + 1):
                        self.assertEqual(gaps._bucket(channel, common, a, b) == 0,
                                         triggered(channel, list(range(a)),
                                                   list(range(a-common, a-common+b))))

    def test_reference_and_result_drift(self):
        key, h, other = b"s" * 32, digest("h"), digest("other")
        term = _seal(key, h)
        line = wire([term, [term, [term]]]) + b"\n"
        options = dict(channel="type", key=key, count=1, file_pin=sha256(line).hexdigest(),
                       guard=lambda: None)
        candidates = {k: dict(subtrees=[k]) for k in (h, other)}
        flags = {k: [False, False, k == h] for k in candidates}
        self.assertEqual(gaps.distances(candidates, flags, [line], **options),
                         {h: 0, other: 101})
        with self.assertRaises(ValueError):
            gaps.distances(candidates, flags, [], **options)
        flags[h][2] = False
        with self.assertRaisesRegex(ValueError, "threshold disagreement"):
            gaps.distances(candidates, flags, [line], **options)
