import unittest

from lean_corpus.track_e.formalmath_grouped import check_partition


class FrozenGroups(unittest.TestCase):
    def setUp(self):
        self.data = dict(frozen={"ab": ["a", "b"], "cd": ["c", "d"]},
                         components=dict(a=1, b=1, c=2, d=2, old=3),
                         actions=dict(a=[1, 2], b=[3], c=[4], d=[5]),
                         holds={"d"}, tickets=[(1, ["b", "a"], [3, 2, 1])],
                         blocked={2}, digest="".join)

    def test_atomic_and_all_held(self):
        self.assertEqual(check_partition(**self.data), {1, 2, 3})
        self.assertFalse(check_partition(**dict(self.data, tickets=[], blocked={1, 2})))

    def test_merge_requires_both_groups(self):
        self.data.update(components=dict.fromkeys("abcd", 1), blocked=set(), holds=set())
        with self.assertRaises(ValueError):
            check_partition(**self.data)
        self.data["tickets"] = [(1, list("abcd"), list(range(1, 6)))]
        self.assertEqual(check_partition(**self.data), set(range(1, 6)))

    def test_reject_drift_and_omissions(self):
        for patch in [
            dict(components=dict(self.data["components"], b=2)),
            dict(components=dict(self.data["components"], old=1)),
            dict(frozen={"ab": ["a", "b"], "bc": ["b", "c"], "d": ["d"]}),
            dict(frozen={"ab": ["b", "a"], "cd": ["c", "d"]}),
            dict(actions=dict(self.data["actions"], d=[1])),
            dict(actions=dict(self.data["actions"], d=[])),
            dict(holds={"a"}), dict(holds={"old"}), dict(blocked=set()),
            dict(blocked={1, 2}), dict(tickets=self.data["tickets"] * 2),
            dict(tickets=[(1, ["a"], [1, 2])]),
            dict(tickets=[(1, ["a", "b"], [1, 2, 4])]),
            dict(tickets=[(1, ["a", "b"], [1, 2, 3, 3])]),
        ]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                check_partition(**dict(self.data, **patch))
