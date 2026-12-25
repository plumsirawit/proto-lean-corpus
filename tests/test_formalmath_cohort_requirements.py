import random
import unittest

from lean_corpus.track_e.formalmath_cohort_requirements import requirements
from lean_corpus.track_e.formalmath_hold_origins import witnesses


def guard():
    pass


class RequirementsTest(unittest.TestCase):
    def test_cycle_multiple_parents_and_hold(self):
        masks = dict(a=1, b=2, c=0, d=0, e=None, f=0, g=4)
        links = [('a', 'c'), ('b', 'd'), ('c', 'd'), ('d', 'c'),
                 ('d', 'f'), ('e', 'f'), ('c', 'g')]
        self.assertEqual(requirements(set(masks), links, masks, guard=guard),
                         dict(a=1, b=2, c=3, d=3, e=None, f=None, g=7))
        self.assertEqual(masks['c'], 0)

    def test_against_enumeration(self):
        rng = random.Random(25)
        nodes = set(range(24))
        for _ in range(20):
            seeds = {f: rng.choice([0, 0, 1, 2, 4, 8, None]) for f in nodes}
            edges = [(p, q) for p in nodes for q in nodes if p != q and rng.random() < .06]
            masks = requirements(nodes, edges, seeds, guard=guard)
            for available in range(16):
                held = {f for f, v in seeds.items() if v is None or v & ~available}
                self.assertEqual(set(witnesses(nodes, edges, held, guard=guard)),
                                 {f for f, v in masks.items() if v is None or v & ~available})
            self.assertEqual(masks, requirements(nodes, edges[::-1], seeds, guard=guard))

    def test_no_default_status_or_unbound_links(self):
        for data in ({'a': 0}, {'a': 0, 'b': False}, {'a': -1, 'b': 2}):
            with self.assertRaises(ValueError):
                requirements({'a', 'b'}, [], data, guard=guard)
        for edges in [[('a', 'x')], [('a', 'a')], [('a', 'b')] * 2]:
            with self.assertRaises(ValueError):
                requirements({'a', 'b'}, edges, dict(a=1, b=2), guard=guard)

    def test_stop(self):
        def stop():
            raise RuntimeError
        with self.assertRaises(RuntimeError):
            requirements({'a'}, [], dict(a=0), guard=stop)
