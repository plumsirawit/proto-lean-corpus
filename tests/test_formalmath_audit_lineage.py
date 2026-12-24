import unittest

from lean_corpus.track_e.formalmath_admission import digest
from lean_corpus.track_e.formalmath_audit_lineage import ancestry, audit_families
from lean_corpus.track_e.formalmath_descendants import containment


class Ancestry(unittest.TestCase):
    def setUp(self):
        a, b, c, d = map(digest, range(4))
        self.action = d
        self.nodes = {n: dict(parents=parents, identities=[n], reviewed=True,
                              evidence=digest("evidence"), state="active")
                      for n, parents in [(a, []), (b, [a]), (c, [a]), (d, [b, c])]}
        self.registry = dict(nodes=self.nodes, actions={d: d}, withdrawn=[], holds=[], objections=[])

    def result(self, withdrawn=(), held=()):
        return ancestry(self.registry, withdrawn=withdrawn, held=held,
                        guard=lambda: None)[self.action]

    def test_shared_ancestor_priority(self):
        self.assertEqual(self.result(), "active")
        self.assertEqual(self.result(held=[digest(1)]), "pending")
        self.registry["objections"] = [digest(0)]
        self.assertEqual(self.result(held=[digest(1)]), "revoked")

    def test_missing_review_and_missing_parent(self):
        self.nodes[digest(2)]["reviewed"] = False
        self.assertEqual(self.result(), "pending")
        del self.nodes[digest(2)]
        self.assertEqual(self.result(), "pending")
        self.assertEqual(self.result(withdrawn=[digest(2)]), "revoked")

    def test_cycle(self):
        self.nodes[digest(0)]["parents"] = [digest(3)]
        with self.assertRaisesRegex(ValueError, "cycle"):
            self.result()

    def test_wrong_root(self):
        self.registry["actions"][self.action] = digest(1)
        with self.assertRaisesRegex(ValueError, "binding"):
            self.result()


class Families(unittest.TestCase):
    def test_alias_and_descendants(self):
        handles = [digest(i) for i in range(7)]
        a, b, c, d, e, f, g = handles
        units, features, rows = {}, {}, {}
        for i, h in enumerate(handles):
            key = digest([i])
            units[h] = dict(ids=[key], screen_family=key, local_family=key)
            features[h] = dict(qualified=h, normalized=key, structural=key)
            rows[key] = dict(pair_id=key, goals=[str(i)], declaration=key,
                             family=key, visible_group=key)
        features[b]["qualified"] = a
        refs = {a: [], b: [g], c: [a], d: [c], e: [], f: [e], g: []}
        args = (units, features, [(d, e)], rows, refs, {b})
        result = audit_families(*args, guard=lambda: None)
        self.assertEqual(result[0], {a, b, c, d, e, f})
        self.assertEqual(result, containment(*args, lambda: None))
        refs.pop(f)
        with self.assertRaisesRegex(ValueError, "inventory"):
            audit_families(*args, guard=lambda: None)
