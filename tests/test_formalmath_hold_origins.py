"""Synthetic producer masks. No corpus or protected input."""
import unittest

from lean_corpus.track_e.formalmath_hold_origins import trace_input, witnesses


def guard():
    pass


class InputTests(unittest.TestCase):
    def setUp(self):
        self.links = [("x", "a"), ("a", "b"), ("b", "a"), ("d", "b"),
                      ("c", "x"), ("c", "e")]
        self.graph = dict(
            families={k: dict(members=[k]) for k in "abcde"},
            members={k: dict(family=k, status="pending" if k == "d" else "active",
                             ready=k in "ce", control=k in "abd") for k in "abcde"},
            boundary=["a"], held=list("abd"), inherited=["b"],
            edges=[["a", "b"], ["b", "a"], ["c", "e"], ["d", "b"]])

    def trace(self):
        return trace_input(set("abcdex"), iter(self.links), set("abcde"),
                           self.graph, guard=guard)

    def test_overlapping_paths_and_clean_ancestor(self):
        paths = self.trace()
        self.assertEqual(paths["external"], {"a": None, "b": "a"})
        self.assertEqual(paths["inherited"], {"b": None, "a": "b"})
        self.assertEqual(paths["inactive"], {"d": None, "b": "d", "a": "b"})

    def test_missing_boundary_and_unexplained_hold(self):
        self.graph["boundary"] = []
        with self.assertRaises(ValueError):
            self.trace()
        self.graph["boundary"] = ["a"]
        self.graph["held"].append("e")
        with self.assertRaises(ValueError):
            self.trace()

    def test_extra_member_and_missing_family(self):
        self.graph["members"]["orphan"] = self.graph["members"]["e"]
        with self.assertRaises(ValueError):
            self.trace()
        del self.graph["families"]["a"]
        with self.assertRaises(ValueError):
            self.trace()

    def test_unknown_seed_and_reentry(self):
        with self.assertRaises(ValueError):
            witnesses(set("ab"), [], {"u"}, guard=guard)
        self.assertEqual(witnesses(set("abcdex"), self.links, {"c"}, guard=guard),
                         {"c": None, "e": "c", "x": "c", "a": "x", "b": "a"})
