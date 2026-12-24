import unittest

from lean_corpus.track_e.formalmath_reconciliation import reconcile


class Reconciliation(unittest.TestCase):
    def check(self, **changes):
        args = dict(units={"a": ("x", [1]), "b": ("x", [2]), "c": ("y", [3, 4])},
                    graph_holds={"a"}, manifests=[["b"], ["c"]],
                    batches=[(["y"], [4, 3])], pending_count=1)
        return reconcile(**dict(args, **changes))

    def test_exact_identity_and_missing_sibling(self):
        self.assertEqual(self.check(), {"x"})
        self.assertEqual(self.check(pending=["x"]), {"x"})
        for changes in (dict(pending=["y"]), dict(pending_count=True),
                        dict(pending=["x", "x"]), dict(manifests=[["c"]]),
                        dict(manifests=[["a", "c"]]), dict(manifests=[["b", "c"], ["b"]]),
                        dict(manifests=[["b", "c", "unknown"]])):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.check(**changes)

    def test_whole_disjoint_families(self):
        for batches in ([([], [])], [(["x"], [1, 2])], [(["y"], [3])], [(["y"], [3, 3])],
                        [(["y"], [3, 4]), (["y"], [3, 4])], [(["other"], [3, 4])]):
            with self.subTest(batches=batches), self.assertRaises(ValueError):
                self.check(batches=batches)

    def test_multiple_holds_one_family(self):
        self.assertEqual(self.check(graph_holds={"a", "b"}, manifests=[["c"]]), {"x"})
        self.assertEqual(self.check(graph_holds=set(), manifests=[["a", "b", "c"]],
                                    pending_count=0, pending=[]), set())
