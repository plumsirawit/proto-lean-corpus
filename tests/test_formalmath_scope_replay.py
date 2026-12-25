import unittest
from copy import deepcopy

from lean_corpus.track_e.formalmath_scope_replay import checked_sequence


class ScopeReplay(unittest.TestCase):
    def setUp(self):
        self.a = [[0, 1, ["a"], ["b", "c"], ["G"], ["X", "Y"]],
                  [2, 3, ["b", "c"], [], ["X", "Y"], []]]
        self.flat = [[l, r, u, v, "\n\n".join(g), "\n\n".join(h)]
                     for l, r, u, v, g, h in self.a]
        self.left = ["match", self.a, [], [0, [["sort", ["zero"]]]], [0, [["nat", 1]]]]
        self.right = deepcopy(self.left)
        for row in self.right[1]:
            row[0] += 1
            row[1] += 1
            row[2] = ["_" + x for x in row[2]]
            row[3] = ["_" + x for x in row[3]]

    def run_check(self, raw=b" a b"):
        return checked_sequence(b"a b", raw, self.left, self.right, self.flat)

    def test_shifted(self):
        self.assertEqual(self.run_check()[1]["goals"], ["X", "Y"])
        with self.assertRaises(ValueError):
            self.run_check(b" a c")
        self.right[1][1][:2] = [4, 5]
        with self.assertRaises(ValueError):
            self.run_check(b" a  b")

    def test_drift(self):
        for i, change in [(0, "open"), (2, ["u"]), (3, [0, [["nat", 1]]]),
                          (4, [0, [["nat", True]]])]:
            original = self.right[i]
            self.right[i] = change
            with self.assertRaises(ValueError):
                self.run_check()
            self.right[i] = original
        self.right[1][1][2].reverse()
        with self.assertRaises(ValueError):
            self.run_check()

    def test_incomplete(self):
        self.flat[1][4] = "Y\n\nX"
        with self.assertRaises(ValueError):
            self.run_check()
        self.flat[1][4] = "X\n\nY"
        self.left[1][1][3:] = [["d"], ["X", "Y"], ["Z"]]
        with self.assertRaises(ValueError):
            self.run_check()
