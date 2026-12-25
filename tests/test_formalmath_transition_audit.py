import unittest
from copy import deepcopy
from lean_corpus.track_e.formalmath_transition_audit import audit_transitions


class TransitionAudit(unittest.TestCase):
    def setUp(self):
        self.a = [[0, 1, ["a"], ["b"], ["G"], ["X"]],
                  [2, 3, ["b"], [], ["X"], []]]
        self.b = [[1, 2, ["u"], ["v"], ["G"], ["X"]],
                  [3, 4, ["v"], [], ["X"], []]]
        self.flat = [[l, r, u, v, "\n\n".join(g), "\n\n".join(h)]
                     for l, r, u, v, g, h in self.a]

    def test_control(self):
        audit_transitions(b"x y", b" x y", self.a, self.b, self.flat)

    def test_reject(self):
        for index, column, value in [(1, 2, ["z"]), (1, 4, ["D"]), (0, 0, 0),
                                     (0, 4, ["H"]), (0, 2, ["v"])]:
            other = deepcopy(self.b)
            other[index][column] = value
            with self.assertRaises(ValueError):
                audit_transitions(b"x y", b" x y", self.a, other, self.flat)
        for raw, original in [(b" x z", self.flat), (b" x y", [])]:
            with self.assertRaises(ValueError):
                audit_transitions(b"x y", raw, self.a, self.b, original)

    def test_internally_consistent_but_different_trace(self):
        other = deepcopy(self.b)
        other[0][5] = ["unexpected"]
        other[1][4] = ["unexpected"]
        with self.assertRaisesRegex(ValueError, "transition drift"):
            audit_transitions(b"x y", b" x y", self.a, other, self.flat)

    def test_nonuniform_byte_offsets(self):
        other = deepcopy(self.b)
        other[1][:2] = [4, 5]
        with self.assertRaisesRegex(ValueError, "remap"):
            audit_transitions(b"x y", b" x  y", self.a, other, self.flat)

    def test_duplicate_display_does_not_hide_swapped_goals(self):
        left = deepcopy(self.a)
        right = deepcopy(self.b)
        for trace in [left, right]:
            trace[0][3] = ["a1", "a2"]
            trace[0][5] = trace[1][4] = ["G", "G"]
            trace[1][2] = ["a1", "a2"]
        right[1][2] = ["a2", "a1"]
        with self.assertRaisesRegex(ValueError, "continuation"):
            audit_transitions(b"x y", b" x y", left, right, self.flat)
