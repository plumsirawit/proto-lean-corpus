import unittest
from lean_corpus.track_e.formalmath_admission import digest
from lean_corpus.track_e.formalmath_descendants import containment


class Containment(unittest.TestCase):
    def setUp(self):
        self.units, self.features, self.rows, self.refs = {}, {}, {}, {}
        self.handles = [digest(i) for i in range(6)]
        for i, handle in enumerate(self.handles):
            key = digest(["pair", i])
            self.units[handle] = dict(ids=[key], local_family=key, screen_family=key)
            self.features[handle] = dict(qualified=handle, normalized=key, structural=key)
            self.rows[key] = dict(pair_id=key, declaration=key, family=key,
                                  visible_group=key, goals=[str(i)])
            self.refs[handle] = []

    def run_check(self, *holds, edges=()):
        return containment(self.units, self.features, edges, self.rows,
                           self.refs, set(holds), lambda: None)[0]

    def test_direction_sibling_and_cycle(self):
        a, b, c, d, e, f = self.handles
        self.refs[b] = [a, digest("external")]
        self.refs[c] = [b, e]
        self.refs[e] = [d]
        self.refs[f] = [a]
        self.assertEqual(self.run_check(b, edges=[(c, d)]), {b, c, d, e})
        self.assertEqual(self.run_check(f), {f})
        self.assertFalse(self.run_check())

    def test_visible_suffix_and_alias_close_before_propagation(self):
        a, b, c, d, e, f = self.handles
        for i, row in enumerate(self.rows.values()):
            if i < 2:
                row["goals"] = [str(i) + "x" * 1200]
        self.features[d]["qualified"] = c
        self.refs[c] = [b]
        self.refs[e] = [c]
        self.assertEqual(self.run_check(a), {a, b, c, d, e})

    def test_incomplete_or_foreign_scope(self):
        a = self.handles[0]
        with self.assertRaises(ValueError):
            self.run_check(digest("foreign"))
        with self.assertRaises(ValueError):
            self.refs[a] = ["bad"]
            self.run_check(a)
        self.refs.pop(a)
        with self.assertRaises(ValueError):
            self.run_check(a)
