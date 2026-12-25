import itertools
import unittest

from lean_corpus.track_e.formalmath_graph_replay import replay


class GraphReplay(unittest.TestCase):
    groups = dict(a=1, b=1, c=2, d=3, e=1)
    edges = [('a', 'b'), ('b', 'a'), ('c', 'a'), ('b', 'd')]

    def run_case(self, order, size):
        return replay(self.groups, self.edges, {'c'}, order, size, guard=lambda: None)

    def test_all_orders_and_shards(self):
        commitments = set()
        for order in itertools.permutations([1, 2, 3]):
            for size in (1, 2, 50):
                index, history = self.run_case(order, size)
                commitments.add(index.commitment())
                self.assertEqual(index.held, set('abcd'))
                lost = set().union(*(row[1] for row in history))
                self.assertEqual('a' in lost, order.index(1) < order.index(2))
                self.assertEqual('b' in lost, 'a' in lost)
                self.assertEqual('d' in lost, order.index(3) < order.index(1))
        self.assertEqual(len(commitments), 1)

    def test_unseen_parent_and_empty_batch(self):
        _, history = self.run_case([1, 3, 2], 2)
        self.assertEqual([v[1] for v in history], [set(), set(), {'a', 'b'}])

    def test_missing_or_duplicate_evidence(self):
        for order, size in [([1, 2], 1), ([1, 2, 3, 2], 1), ([1, 2, 3], 0)]:
            with self.assertRaises(ValueError):
                self.run_case(order, size)
        for extra in [('e', 'z'), ('a', 'b'), ('e', 'e')]:
            with self.assertRaises(ValueError):
                replay(self.groups, self.edges + [extra], set(), [1, 2, 3], 1,
                       guard=lambda: None)

    def test_interrupt(self):
        def stop():
            raise RuntimeError
        with self.assertRaises(RuntimeError):
            replay(self.groups, self.edges, set(), [1, 2, 3], 1, guard=stop)

    def test_reentry_and_clean_sibling(self):
        labels = dict(root=1, left=1, right=1, other=2, end=1)
        links = [('root', 'left'), ('root', 'right'), ('left', 'other'),
                 ('other', 'end')]
        result, history = replay(labels, links, set(), [1, 2], 1, guard=lambda: None)
        self.assertEqual(result.held, {'other', 'end'})
        self.assertEqual(history[-1][1], {'end'})

    def test_fanout_with_standing_restriction(self):
        labels = {str(i): 1 for i in range(51)}
        labels['external'] = 2
        links = [('external', '0')] + [('0', str(i)) for i in range(1, 51)]
        result, history = replay(labels, links, {'1'}, [1, 2], 7, guard=lambda: None)
        self.assertEqual(result.held, set(labels) - {'external'})
        self.assertEqual(history[-1][1], result.held - {'1'})

    def test_late_duplicate_never_releases_a_held_family(self):
        labels = dict(a=1, b=1, c=1, d=1)
        index, _ = replay(labels, [('b', 'c')], {'a'}, [1], 16, guard=lambda: None)
        change = index.extend([('alias', 'b', 'a')], guard=lambda: None)
        self.assertEqual(change, {'b', 'c'})
        self.assertEqual(index.held, {'a', 'b', 'c'})
