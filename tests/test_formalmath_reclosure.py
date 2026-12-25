import unittest

from lean_corpus.track_e.formalmath_reclosure import reclose


class ReclosureTests(unittest.TestCase):
    def setUp(self):
        self.members = dict(a="A", b="B", bb="B", c="C", d="D")
        self.old = dict(groups=self.members, links=[["A", "B"], ["B", "A"]])
        self.new = dict(groups=dict(self.members, x="X"),
                        links=self.old["links"] + [["X", "A"], ["C", "X"]])

    def check_graph(self, graph, held=frozenset({"D"})):
        return reclose(self.old, graph, self.members, held, guard=lambda: None)

    def test_external_parent_cycle_and_outgoing_only(self):
        added, paths = self.check_graph(self.new)
        self.assertEqual(added, {"A", "B"})
        self.assertEqual(paths, {"D": None, "X": None, "A": "X", "B": "A"})

    def test_external_sibling(self):
        added, _ = self.check_graph(dict(groups=dict(self.members, x="B"), links=self.old["links"]))
        self.assertEqual(added, {"A", "B"})

    def test_no_reinstatement(self):
        self.assertEqual(self.check_graph(self.old, {"A", "B", "D"})[0], set())

    def test_invalid_extension(self):
        for change in [dict(groups=dict(self.members, a="Z")), dict(links=[]),
                       dict(links=self.new["links"] * 2)]:
            with self.assertRaises(ValueError):
                self.check_graph(dict(self.new, **change))
        with self.assertRaises(ValueError):
            self.check_graph(self.new, {"X"})

    def test_stop(self):
        def stop():
            raise RuntimeError
        with self.assertRaises(RuntimeError):
            reclose(self.old, self.new, self.members, set(), guard=stop)
