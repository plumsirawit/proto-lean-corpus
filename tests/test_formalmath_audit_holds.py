"""Synthetic multi-request proofs, aliases, obligations and held families."""
import unittest

from lean_corpus.track_e.formalmath_admission import digest
from lean_corpus.track_e.formalmath_audit_draw import AXES, REQUIRED
from lean_corpus.track_e.formalmath_audit_holds import verify
from lean_corpus.track_e.formalmath_audit_paths import trace
from lean_corpus.track_e.formalmath_hold_proposal import prepare
from lean_corpus.track_e.formalmath_reference_audit import CHANNELS, TYPES


class AuditHolds(unittest.TestCase):
    def setUp(self):
        self.handles = [digest(i) for i in range(7)]
        a, b, c, d, e, f, g = self.handles
        groups = [[a, b], [c], [d], [e], [f], [g]]
        self.families = [digest(sorted(row)) for row in groups]
        ab, cc, dd, ee, ff, gg = self.families
        self.partition = {h: family for family, row in zip(self.families, groups) for h in row}
        # Simulate two requests, linked by b -> c, then a c/d cycle and a tail.
        # f is an upstream dependency of a. g depends only on an external name.
        self.features = {h: dict(name_hash=h, dependencies=refs) for h, refs in zip(
            self.handles, [[f], [], [b, d], [c], [d], [], [digest("external")]])}
        self.outcomes = {name: {h: [False] * 3 for h in self.handles} for name in CHANNELS}
        self.reference = {name: dict(rows=dict(TYPES, math_types=268881, math_surface=94072)
                                     .get(name, 1), sha256=digest(name)) for name in CHANNELS}
        self.graph = dict(
            families={k: dict(members=sorted(row), strata={v: [digest(v)] for v in AXES})
                      for k, row in zip(self.families, groups)},
            edges=[[ff, ab], [ab, cc], [cc, dd], [dd, cc], [dd, ee]],
            statuses=dict.fromkeys(self.handles, "active"),
            preconditions=dict.fromkeys(self.handles, True),
            controls=[], suspicious=[], complete=True)
        self.roster = dict(request=digest("request"), policy=digest("policy"), epoch=digest("epoch"),
                           members={h: dict(family=k, status="active", ready=True, control=False,
                                            suspicious=False) for h, k in self.partition.items()})

    def check(self, change=None):
        inputs = {k: digest(k) for k in REQUIRED}
        inputs.update(coverage=digest(self.graph), evidence=digest(self.features),
                      decisions=digest(self.outcomes), reference=digest(self.reference))
        args = self.features, self.outcomes, self.reference
        freeze = prepare(inputs, self.graph, *args, guard=lambda: None)
        if change:
            change(freeze)
        return verify(freeze, self.graph, self.roster, *args, roster_pin=digest(self.roster),
                      freeze_pin=digest(freeze), guard=lambda: None)

    def test_cross_request_cycle_and_multi_hop(self):
        self.outcomes["mini_common"][self.handles[0]][2] = True
        self.assertEqual(self.check(), dict(members=7, families=6, edges=5, held_members=5,
                                           held_families=4, max_depth=3))

    def test_unseeded_cycle_and_library(self):
        self.outcomes["math_types"][self.handles[1]][0] = True
        self.assertEqual(self.check()["held_members"], 0)

    def test_missing_reversed_and_duplicate_edges_even_without_triggers(self):
        edges = self.graph["edges"][:]
        for invalid in (edges[1:], [edges[0][::-1], *edges[1:]], edges + edges[:1]):
            self.graph["edges"] = invalid
            with self.assertRaisesRegex(ValueError, "dependency edges"):
                self.check()

    def test_omitted_status_or_precondition(self):
        h = self.handles[0]
        self.roster["members"][h]["status"] = "revoked"
        with self.assertRaisesRegex(ValueError, "member gate"):
            self.check()
        self.graph["statuses"][h] = "revoked"
        self.assertEqual(self.check()["held_members"], 5)
        self.graph["preconditions"][h] = False
        with self.assertRaisesRegex(ValueError, "member gate"):
            self.check()

    def test_targeted_control_preserved(self):
        self.roster["members"][self.handles[-1]]["control"] = True
        with self.assertRaisesRegex(ValueError, "omitted control"):
            self.check()
        self.graph["controls"] = self.families[-1:]
        self.assertEqual(self.check()["held_members"], 1)
        with self.assertRaisesRegex(ValueError, "disagreement"):
            self.check(lambda f: f.update(controls=[]))

    def test_forged_pass_and_extra_hold(self):
        g = self.families[0]
        def flip(frozen):
            entry = frozen["families"][g]
            entry["passing"] = not entry["passing"]
        for value in (False, True):
            self.outcomes["fallback"][self.handles[0]][1] = value
            with self.assertRaisesRegex(ValueError, "disagreement"):
                self.check(flip)

    def test_alias_cannot_split_families(self):
        self.features[self.handles[2]]["name_hash"] = self.handles[0]
        with self.assertRaisesRegex(ValueError, "split name"):
            self.check()

    def test_stale_epoch(self):
        self.roster["epoch"] = digest("prior")
        with self.assertRaisesRegex(ValueError, "scope"):
            self.check()

    def test_stop_during_propagation(self):
        calls = iter(range(20))
        def guard():
            if next(calls) == 4:
                raise InterruptedError
        with self.assertRaises(InterruptedError):
            trace(self.features, self.partition, self.handles[:1], guard=guard)
