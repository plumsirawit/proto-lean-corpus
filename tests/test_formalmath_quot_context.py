import unittest
from copy import deepcopy

from lean_corpus.track_e.formalmath_quot_context import context_differences


def name(*parts):
    n = []
    for p in parts:
        n = [n, p]
    return n


def fixture(module, idx):
    context = (module, idx, "_hygCtx")
    var = name("x", "_@", *context, "_hyg", 3)
    return ["match", [], [], [0, [["sort", ["zero"]]]],
            [1, [["nat", 1], ["lam", var, 0, 0, "default"]]], [name(*context)]]


class QuotContext(unittest.TestCase):
    def check(self, a, b):
        return context_differences(a, b, ("A",), ("B",))

    def test_bound(self):
        self.assertEqual(self.check(fixture("A", 1), fixture("B", 7)), 1)

    def test_reject(self):
        a = fixture("A", 1)
        for path, value in [
            ((4, 1, 1, 1), name("x", "_@", "B", 2, "_hygCtx", "_hyg", 3)),
            ((4, 1, 1, 1), name("x", "_@", "B", 7, "_hygCtx", "_hyg", 4)),
            ((4, 1, 1, 1), name("y", "_@", "B", 7, "_hygCtx", "_hyg", 3)),
            ((4, 1, 1, 4), "implicit"), ((4, 1, 0, 1), True),
            ((5,), []), ((2,), ["u"]), ((0,), "error"),
        ]:
            b = fixture("B", 7)
            obj = b
            for i in path[:-1]:
                obj = obj[i]
            obj[path[-1]] = value
            with self.assertRaises(ValueError):
                self.check(a, b)

    def test_noninjective(self):
        a, b = fixture("A", 1), fixture("B", 7)
        a[3] = fixture("A", 2)[4]
        a[5].append(name("A", 2, "_hygCtx"))
        b[3] = deepcopy(b[4])
        with self.assertRaises(ValueError):
            self.check(a, b)
