"""Synthetic family and descendant controls. No production inputs."""
import unittest

import test_formalmath_reference_audit as fixture
from lean_corpus.track_e.formalmath_admission import digest
from lean_corpus.track_e.formalmath_hold_proposal import prepare


class Holds(unittest.TestCase):
    def setUp(self):
        self.case = c = fixture.Pipeline()
        c.setUp()
        self.addCleanup(c.doCleanups)
        self.a, self.b, self.c = map(digest, ("family", "second", "third"))
        strata = c.families[self.a]["strata"]
        self.graph = dict(families={self.a: dict(members=sorted([c.a, c.b]), strata=strata),
                                    self.b: dict(members=[c.c], strata=strata)},
                          edges=[], statuses=dict.fromkeys(c.candidates, "active"),
                          preconditions=dict.fromkeys(c.candidates, True),
                          controls=[], suspicious=[], complete=True)
        for stream in c.outcomes.values():
            stream[c.c] = [False] * 3

    def freeze(self):
        c = self.case
        c.refresh()
        c.inputs["coverage"] = digest(self.graph)
        return prepare(c.inputs, self.graph, c.candidates, c.outcomes, c.reference,
                       guard=lambda: None)

    def test_library_only(self):
        for name in ("math_types", "math_surface"):
            self.case.outcomes[name][self.case.b] = [True] * 3
        self.assertTrue(all(f["passing"] for f in self.freeze()["families"].values()))

    def test_every_standing_channel_and_sibling(self):
        for name, stream in self.case.outcomes.items():
            if name in ("math_types", "math_surface"):
                continue
            for i in range(3):
                stream[self.case.b][i] = True
                frozen = self.freeze()
                self.assertEqual(frozen["suspicious"], [self.a])
                self.assertFalse(frozen["families"][self.a]["passing"])
                self.assertTrue(frozen["families"][self.b]["passing"])
                stream[self.case.b][i] = False

    def test_withdrawals_and_cycles(self):
        self.graph["edges"] = [[self.a, self.b], [self.b, self.a]]
        for value in ("pending", "revoked"):
            self.graph["statuses"][self.case.a] = value
            self.assertFalse(any(f["passing"] for f in self.freeze()["families"].values()))

    def test_directed_dependency(self):
        self.graph["edges"] = [[self.a, self.b]]
        self.graph["preconditions"][self.case.c] = False
        self.assertEqual(self.freeze()["suspicious"], [self.b])
        self.graph["controls"] = [self.a]
        self.assertEqual(self.freeze()["controls"], [self.a])
        self.assertFalse(self.freeze()["families"][self.a]["passing"])

    def test_unbound_graph_or_missing_evidence(self):
        self.graph["complete"] = False
        with self.assertRaises(ValueError):
            self.freeze()
        self.graph["complete"] = True
        self.graph["edges"] = [[self.a, self.c]]
        with self.assertRaises(ValueError):
            self.freeze()
        self.graph["edges"] = []
        del self.graph["statuses"][self.case.a]
        with self.assertRaises(ValueError):
            self.freeze()

    def test_propagation_into_independent_draw(self):
        c = self.case
        for stream in c.outcomes.values():
            stream[c.c] = [True] * 3
        self.graph["edges"] = [[self.b, self.a]]
        self.assertEqual(set(self.freeze()["suspicious"]), {self.a, self.b})
        self.graph["edges"] = []
        frozen = self.freeze()
        self.assertTrue(frozen["families"][self.a]["passing"])
        self.assertEqual(frozen["inputs"]["coverage"], digest(self.graph))
        c.args = [c.inputs, frozen["families"], c.candidates, c.outcomes, c.reference]
        c.options.update(suspicious=set(frozen["suspicious"]), controls=set(frozen["controls"]))
        c.expected = digest(frozen)
        result = c.check()
        self.assertEqual((result["uniform"], result["families"], result["members"]), (1, 2, 3))
