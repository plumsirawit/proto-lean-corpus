"""Synthetic successor readbacks only."""
import unittest

from lean_corpus.track_e.formalmath_admission import digest
from lean_corpus.track_e.formalmath_readbacks import check_readbacks


class ReadbackTests(unittest.TestCase):
    def setUp(self):
        self.ids = [digest(i) for i in range(4)]
        a, b, c, d = self.ids
        groups = {a: a, b: b, c: c, d: c}
        self.graphs = {
            "first": dict(groups=groups, links=[[a, b]], depth={c: 0, d: 0}),
            "next": dict(groups=groups, links=[[a, b]], depth={a: 0, b: 1}),
        }
        self.readers = {}
        for key, family in [("first", a), ("next", c)]:
            row = digest([key])
            result = dict(loaded=True, count=1, occurrences=1, rows=[row],
                          families={family: "continue"}, classes={"A": 1, "C": 0})
            evidence = [{"family": family, "class": "A", "pair_id": row,
                         "origins": [{"occurrence": digest([family])}]}]
            self.readers[key] = result, evidence

    def check(self, expected=None):
        pins = {k: digest(g) for k, g in self.graphs.items()}
        return check_readbacks(self.graphs, expected or pins, self.readers, guard=lambda: None)

    def test_counts(self):
        self.assertEqual(self.check(), dict(rows=2, occurrences=2, families=2, classes={"A": 2}))

    def test_occurrence_reuse(self):
        self.readers["next"][1][0]["origins"] = self.readers["first"][1][0]["origins"]
        with self.assertRaisesRegex(ValueError, "occurrence identity"):
            self.check()

    def test_row_reuse(self):
        reader, items = self.readers["next"]
        reader["rows"][0] = items[0]["pair_id"] = self.readers["first"][0]["rows"][0]
        with self.assertRaisesRegex(ValueError, "row identity"):
            self.check()

    def test_missing_parent(self):
        a, b, _, _ = self.ids
        self.readers["first"][0]["families"] = {b: "continue"}
        self.readers["first"][1][0]["family"] = b
        with self.assertRaisesRegex(ValueError, "restricted family"):
            self.check()

    def test_partial_family(self):
        self.graphs["first"]["depth"].pop(self.ids[2])
        with self.assertRaisesRegex(ValueError, "unsafe partition"):
            self.check()

    def test_pin_and_membership(self):
        with self.assertRaisesRegex(ValueError, "graph drift"):
            self.check(dict(first=digest(None), next=digest(None)))
        self.readers.pop("first")
        with self.assertRaisesRegex(ValueError, "coverage"):
            self.check()
