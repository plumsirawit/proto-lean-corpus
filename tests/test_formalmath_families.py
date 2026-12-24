import unittest

from lean_corpus.track_e.formalmath_families import closure, digest, verify_closed


class Families(unittest.TestCase):
    def setUp(self):
        self.h = [digest(i) for i in range(5)]
        self.f = {h: dict(normalized=digest([h, 1]), qualified=digest([h, 2]),
                          structural=digest([h, 3]), surface=digest("same syntax")) for h in self.h}
        self.c = dict(selection=digest("snapshot"), units={
            h: dict(ids=[digest([h])], local_family=h, screen_family=h) for h in self.h})
        a, b, c, d, _ = self.h
        self.f[b]["normalized"] = self.f[a]["normalized"]
        self.f[c]["qualified"] = self.f[b]["qualified"]
        self.edges = [(c, d)]

    def groups(self):
        return closure(self.c, self.f, self.edges, lambda: None)

    def test_transitive_and_order_invariant(self):
        g = self.groups()
        self.assertEqual(len(set(g.values())), 2)
        self.assertEqual(len({g[h] for h in self.h[:4]}), 1)
        self.c["units"] = dict(reversed(list(self.c["units"].items())))
        self.assertEqual(self.groups(), g)

    def test_require_complete_provenance_and_features(self):
        self.edges.append((self.h[0], digest("missing")))
        with self.assertRaises(ValueError):
            self.groups()
        self.edges.pop()
        del self.f[self.h[0]]["qualified"]
        with self.assertRaises(ValueError):
            self.groups()

    def test_custodian_can_merge_but_not_split(self):
        g = self.groups()
        def check(values):
            ds = {digest([h]): dict(closed_family=v, checks=dict(blind=dict(family=v)))
                  for h, v in values.items()}
            l = dict(snapshot=self.c["selection"], decisions=ds)
            return verify_closed(self.c, g, l, lambda: None)
        self.assertEqual(check(g), 2)
        self.assertEqual(check(dict.fromkeys(g, digest("merged"))), 1)
        with self.assertRaisesRegex(ValueError, "split linked"):
            check(dict(g, **{self.h[0]: digest("other")}))


class SignedFamilies(unittest.TestCase):
    def test_independent_review_and_signed_merge(self):
        from test_formalmath_custody import Custody
        from lean_corpus.track_e.formalmath_families import ingest_closed
        Custody.setUpClass()
        self.addCleanup(Custody.doClassCleanups)
        t = Custody()
        t.setUp()
        p = t.assemble()
        features = {h: dict(normalized=digest("equal"), qualified=h, structural=h)
                    for h in t.coverage["units"]}
        review = dict(ledger=p["ledger_pin"], coverage=p["coverage_pin"], holds=[],
                      features=features, provenance=[], evidence=digest("type review"))
        def join():
            return ingest_closed(t.rows, t.ledger, t.coverage, review=review,
                                 review_pin=digest(review), **p)
        out = join()
        self.assertNotEqual(out["recipe"], t.run_join(**p)["recipe"])
        review["holds"].append("missing mapping")
        with self.assertRaisesRegex(ValueError, "family review"):
            join()
        review["holds"].clear()
        review["coverage"] = digest("other request")
        with self.assertRaisesRegex(ValueError, "family review"):
            join()
