import unittest

from lean_corpus.track_e.formalmath_reference_scope import reference_scope


class ReferenceScopeTest(unittest.TestCase):
    def setUp(self):
        self.parent = [[], 'Parent']
        self.g = [1, [['const', [self.parent, 'result'], []], ['app', 0, 0]]]

    def test_shared_proof_node(self):
        refs = {'Parent.result', 'Unrelated'}
        for count, status in [(1, 'single_action'), (2, 'sequence_only')]:
            self.assertEqual(reference_scope(self.g, self.g, count, refs),
                             {'Parent.result': status, 'Unrelated': 'unresolved'})

    def test_metadata_and_ambiguous_names(self):
        for name in [[[], 'Parent.result'], [self.parent, 1], [self.parent, '1']]:
            g = [2, [['const', name, []], ['proj', self.parent, 0, 0],
                     ['mdata', [self.parent], 1]]]
            refs = {'Parent.result', 'Parent', 'Parent.1'}
            self.assertEqual(reference_scope(g, g, 1, refs), dict.fromkeys(refs, 'unresolved'))

    def test_stale_or_unreachable(self):
        for g in [[0, [['nat', 1]]], [1, [self.g[1][0], ['nat', 1]]],
                  [0, [['app', 0, 0]]], [0, [['mvar', 1]]], [False, [['nat', 1]]]]:
            with self.assertRaises(ValueError):
                reference_scope(self.g, g, 1, {'Parent.result'})

    def test_invalid_action_count(self):
        for steps in (0, True, -1):
            with self.assertRaises(ValueError):
                reference_scope(self.g, self.g, steps, set())


class MultiStepControl(unittest.TestCase):
    def test_clean_and_planted_cross_batch_derivation(self):
        from lean_corpus.track_e.formalmath_exclusions import compare

        # The same reference can be a clean prerequisite or a held ancestor.
        # Requiring single-action credit before propagating misses both children.
        graph = [0, [['const', [[], 'Parent'], []]]]
        scope = reference_scope(graph, graph, 2, {'Parent'})
        links = [('Parent', 'Child'), ('Child', 'Leaf')]
        labels = {'Parent': 0, 'Child': 1, 'Copy': 1, 'Leaf': 0}
        groups = dict(Parent='Parent', Child='Child', Copy='Child', Leaf='Leaf')

        def joint(edges, reasons):
            return compare(groups, edges, labels, reasons, guard=lambda: None)[1]

        self.assertEqual(joint(links, {}), set(labels))
        self.assertEqual(scope['Parent'], 'sequence_only')
        for kind in ('direct', 'duplicate', 'withdrawn'):
            holds = {'Parent': [kind]}
            self.assertFalse(joint(links, holds))
            self.assertEqual(joint(links[1:], holds), {'Child', 'Copy', 'Leaf'})
