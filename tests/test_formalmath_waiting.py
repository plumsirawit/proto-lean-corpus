import unittest
from lean_corpus.common import digest
from lean_corpus.track_e.formalmath_waiting import extend, check_sequence


class Waiting(unittest.TestCase):
    def setUp(self):
        self.a, self.b = digest("first"), digest("second")
        self.history = {self.a: dict(local_family=self.a, screen_family=self.a,
                                     ids=[digest(1)])}
        self.features = {self.a: dict(structural=self.a, normalized=self.a,
                                      qualified=self.a, surface=self.b)}
        self.obs = dict(structural=self.b, normalized=self.b, qualified=self.b, surface=self.b)
        self.record = dict(handle=self.b, role="proof_supervision", family=self.b,
                           ids=[digest(2)], candidate=dict(structural=self.b,
                                                          name_hash=self.b, surface=self.b))
        self.unit = dict(ids=self.record["ids"], request=digest(self.record),
                         local_family=self.b, screen_family=self.b)
        self.queue = dict(units={self.b: self.unit}, uses=[])
        self.entries = [(self.b, self.record, self.obs)]

    def merge(self):
        return extend(self.history, self.features, [], self.queue, self.entries, guard=lambda: None)

    def test_append_does_not_mutate(self):
        combined, _, groups = self.merge()
        self.assertEqual(len(combined), 2)
        self.assertEqual(len(set(groups.values())), 2)
        self.assertEqual(set(self.history), {self.a})

    def test_cross_link(self):
        self.obs["normalized"] = self.a
        with self.assertRaisesRegex(ValueError, "cross-queue"):
            self.merge()

    def test_repeated_action(self):
        self.history[self.a]["ids"] = self.record["ids"]
        with self.assertRaisesRegex(ValueError, "repeated action"):
            self.merge()

    def test_missing_duplicate_substituted(self):
        for entries in [[], self.entries * 2, [(self.b, dict(self.record, family=self.a), self.obs)]]:
            with self.assertRaises(ValueError):
                extend(self.history, self.features, [], self.queue, entries, guard=lambda: None)

    def test_flags(self):
        ids = [self.a, self.b]
        block = dict(identities=ids, flags=[False, True], decl=self.a)
        rows = {k: dict(pair_id=k, declaration=self.a, step=i, flagged=bool(i))
                for i, k in enumerate(ids)}
        check_sequence(block, rows)
        for change in [dict(flagged=1), dict(flagged=False), dict(step=0)]:
            with self.assertRaises(ValueError):
                check_sequence(block, rows | {self.b: rows[self.b] | change})
