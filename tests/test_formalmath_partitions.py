import itertools
import unittest

from lean_corpus.track_e.formalmath_partitions import independent_members


class Partitions(unittest.TestCase):
    def test_exhaustive_three_family_graphs(self):
        groups = dict(enumerate("abc"))
        possible = list(itertools.permutations("abc", 2))
        for mask in range(64):
            edges = [e for i, e in enumerate(possible) if mask & (1 << i)]
            for labels in itertools.product(range(4), repeat=3):
                cohorts = {k: {i for i, label in enumerate(labels) if k == label}
                           for k in range(3)}
                result = independent_members(groups, edges, cohorts, guard=lambda: None)
                for k, handles in cohorts.items():
                    blocked = {g for h, g in groups.items() if h not in handles}
                    while True:
                        more = {y for x, y in edges if x in blocked} - blocked
                        if not more:
                            break
                        blocked.update(more)
                    self.assertEqual(result[k], {h for h in handles if groups[h] not in blocked})

    def test_partial_or_shared_family_holds_descendants(self):
        groups = {1: "a", 2: "a", 3: "b", 4: "c"}
        for other in [[2, 4], [4]]:
            self.assertEqual(independent_members(groups, [("a", "b")],
                                                 {"left": [1, 3], "right": other},
                                                 guard=lambda: None),
                             {"left": set(), "right": {4}})

    def test_invalid_evidence(self):
        for edges, cohorts in [([], {0: [1, 1]}), ([], {0: [1], 1: [1]}),
                               ([], {0: [3]}), ([("x", "a")], {0: [1]}),
                               ([("a", "b")] * 2, {0: [1]})]:
            with self.assertRaises(ValueError):
                independent_members({1: "a", 2: "b"}, edges, cohorts, guard=lambda: None)
