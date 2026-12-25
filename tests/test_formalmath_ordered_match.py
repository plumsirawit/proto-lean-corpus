from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from formalmath_ordered_match import ORDER, matched_sequence


class OrderedMatch(unittest.TestCase):
    def setUp(self):
        self.source = "α b".encode()
        self.rows = [[0, 2, ["root"], ["x", "y"], ["first"], ["a\n\nb", "c"]],
                     [3, 4, ["x", "y"], [], ["a\n\nb", "c"], []]]

    def check(self, drift=False):
        flat = [[a, b, u, v, "\n\n".join(g), "\n\n".join(h)]
                for a, b, u, v, g, h in self.rows]
        arms = {k: deepcopy(self.rows) for k in ORDER}
        if drift:
            arms["AB2"][0][-1] = ["a", "b\n\nc"]
        return matched_sequence(self.source, flat, arms)

    def test_collision_and_drift(self):
        result = self.check()
        self.rows[0][-1] = self.rows[1][-2] = ["a", "b\n\nc"]
        self.assertNotEqual(result[1][0], self.check()[1][0])
        self.assertEqual(result[1][1], self.check()[1][1])
        self.rows[0][-1] = self.rows[1][-2] = ["a\n\nb", "c"]
        with self.assertRaises(ValueError):
            self.check(drift=True)

    def test_holds(self):
        original = deepcopy(self.rows)
        for i, field, value in [(0, 0, False), (0, 1, 1), (1, 0, 0),
                                (0, 3, ["x", "x"]), (1, 2, ["y", "x"]),
                                (1, 4, ["a", "b\n\nc"]), (1, 4, ["a", "\x00"])]:
            self.rows = deepcopy(original)
            self.rows[i][field] = value
            with self.assertRaises(ValueError):
                self.check()
        self.rows = original[:1]
        with self.assertRaises(ValueError):
            self.check()
