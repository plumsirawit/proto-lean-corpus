import unittest

from lean_corpus.track_e.formalmath_nested_replay import replay_blocks


class ReplayBlocksTest(unittest.TestCase):
    def test_separate_chains(self):
        a, b, c, d = (1, 2, "x"), (4, 5, "x"), (6, 7, "y"), (9, 12, "y")
        p, q = (3, 8, "p"), (8, 12, "q")
        self.assertEqual(replay_blocks(12, [a, b, c, d], [(q, [d]), (p, [b, c])]),
                         ((a, p, q), (b, c), (d,)))
        self.assertEqual(replay_blocks(12, [a, b], []), ((a, b),))

    def test_bad_binding(self):
        a, b, p = (2, 3, "a"), (5, 6, "b"), (1, 6, "p")
        for edges in ([(p, [])], [(p, [a])], [(p, [b, a])],
                      [(p, [a, (5, 6, "wrong")])], [(p, [a, b]), (p, [a, b])],
                      [((1, 5, "p"), [a, b])], [((2, 6, "p"), [a, b])],
                      [((1, 5, "p"), [a]), ((4, 6, "q"), [b])]):
            with self.subTest(edges=edges), self.assertRaises(ValueError):
                replay_blocks(6, [a, b], edges)

    def test_bad_spans(self):
        for rows in ([], [(0, 0, "a")], [(False, 1, "a")], [(0, 7, "a")],
                     [(1, 2, "a"), (1, 2, "b")], [(1, 2, "")]):
            with self.assertRaises(ValueError):
                replay_blocks(6, rows, [])
