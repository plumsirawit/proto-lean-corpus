"""Synthetic archived Lean receipt tests."""
from hashlib import sha256
import unittest

from lean_corpus.track_e.formalmath_supplement import view


class SupplementTests(unittest.TestCase):
    def setUp(self):
        self.raw = "lemma α : True := by trivial".encode()
        self.lo = self.raw.index(b"trivial")
        self.end = len(self.raw)
        self.seq = [[self.lo, self.end, False]]
        self.by = self.raw.index(b"by")
        self.info = [0, self.end, None, [[self.by, self.end, self.seq]]]
        self.steps = [[self.lo, self.end, [1], [], ["True"], []]]

    def read(self, records):
        obj = dict(source=sha256(self.raw).hexdigest(), results=records)
        return view(obj, "Fixture.lean", self.raw)

    def test_formats_and_failed_siblings(self):
        one = self.read([dict(status="failed"), dict(status="match", steps=self.steps,
                                                      native=self.info)])
        two = self.read([[3, "match", self.steps, self.info], [4, "failed", [], None]])
        self.assertEqual(one, two)
        self.assertEqual(one["parents"], [[0, self.end, self.by, self.seq]])
        self.assertEqual(one["results"], [["match", self.steps]])

    def test_ambiguous_is_only_in_ledger(self):
        self.info[3] *= 2
        doc = self.read([[1, "match", self.steps, self.info]])
        self.assertEqual(len(doc["all"]), 1)
        self.assertFalse(doc["parents"] or doc["results"])

    def test_changed_span_is_not_selected(self):
        self.seq[0][0] += 1
        self.assertFalse(self.read([[1, "match", self.steps, self.info]])["parents"])

    def test_source_and_parser_integrity(self):
        with self.assertRaises(ValueError):
            view(dict(source="bad", results=[]), "Fixture.lean", self.raw)
        self.seq[0][2] = 0
        with self.assertRaises(ValueError):
            self.read([[1, "match", self.steps, self.info]])
        self.steps[0][1] -= 1
        with self.assertRaises(ValueError):
            self.read([[1, "match", self.steps, self.info]])
