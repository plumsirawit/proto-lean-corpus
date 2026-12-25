import unittest

from lean_corpus.track_e.formalmath_family_readback import global_view


class FamilyReadbackTest(unittest.TestCase):
    def setUp(self):
        self.graph = dict(signedfamily=dict(a="f", b="f", c="g"),
                          groups=dict(a="A", b="A", c="B", d="C"),
                          frames=dict(a=[1], b=[2], c=[3], d=[4]),
                          cohort=dict(a="historical", b="historical", c="historical", d="live"))
        self.reader = dict(loaded=True, count=2, rows=[1, 2], families={"f": "continue"})
        self.evidence = [dict(pair_id=k, family="f") for k in [1, 2]]

    def check(self):
        return global_view(self.graph, self.reader, self.evidence, guard=lambda: None)

    def test_labels_only(self):
        v, data = self.check()
        self.assertEqual(v["families"], {"A": "continue"})
        self.assertEqual([e["family"] for e in data], ["A", "A"])
        self.assertEqual(self.evidence[0]["family"], "f")
        self.assertIn("f", self.reader["families"])

    def test_reject_collisions_even_in_held_rows(self):
        for k, v in (("c", "A"), ("d", "B"), ("b", "Z")):
            self.setUp()
            self.graph["groups"][k] = v
            with self.assertRaises(ValueError):
                self.check()

    def test_identity_overlap(self):
        self.graph["frames"]["d"] = [3]
        with self.assertRaises(ValueError):
            self.check()

    def test_reject_partial(self):
        self.reader.update(rows=[1], count=1)
        self.evidence.pop()
        with self.assertRaises(ValueError):
            self.check()

    def test_reject_substitution(self):
        self.evidence[0]["family"] = "g"
        with self.assertRaises(ValueError):
            self.check()
