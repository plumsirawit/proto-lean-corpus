"""Synthetic controls for successful-action capture. No Lean execution."""

import unittest

from lean_corpus.track_e.formalmath_action_capture import plan, review
from lean_corpus.track_e.formalmath_reduction import Step


class ActionCaptureTest(unittest.TestCase):
    def setUp(self):
        self.source = "example : True ∧ True := by\n  constructor\n  first | (trivial; fail) | trivial\n  trivial\n"
        raw = self.source.encode()
        start = raw.index(b"constructor")
        control = raw.index(b"first")
        inner = raw.index(b"trivial")
        end = raw.rindex(b"trivial")
        self.body = start, end + 7
        self.spans = [(start, start + 11), (control, end - 3), (end, end + 7)]
        self.inner = inner, inner + 7
        self.steps = [(a, b, i == 1) for i, (a, b) in enumerate(self.spans)]
        self.trace = [(a, b, raw[a:b].decode()) for a, b in self.spans + [self.inner]]
        self.nodes = dict(zip(self.spans, [
            [Step((0,), (1, 2), "both", "left\n\nright")],
            [Step((1, 2), (2,), "left\n\nright", "right")],
            [Step((2,), (), "right", "")],
        ]))

        self.goals = {s: self.nodes[s][0].pre for s in self.spans}

    def test_trace_drift(self):
        c = plan(self.source, self.body, self.steps, self.trace)
        self.goals[self.spans[1]] = "wrong"
        self.assertEqual(review(self.source, c, self.nodes, self.goals), "trace")
        del self.goals[self.spans[1]]
        self.assertEqual(review(self.source, c, self.nodes, self.goals), "trace_coverage")

    def test_discarded_inner_never_substitutes_for_control(self):
        c = plan(self.source, self.body, self.steps, self.trace)
        self.assertEqual(c.reasons, ("sibling", "control", "sibling", "inner_held"))
        self.nodes[self.inner] = self.nodes.pop(self.spans[1])
        self.assertEqual(review(self.source, c, self.nodes, self.goals), "missing_node")
        self.nodes[self.spans[1]] = self.nodes[self.inner]
        self.assertEqual(review(self.source, c, self.nodes, self.goals), "replay_pending")

    def test_missing_trace_span_requires_original_node(self):
        c = plan(self.source, self.body, self.steps, self.trace[:1] + self.trace[2:])
        del self.goals[self.spans[1]]
        self.assertEqual(c.missing, (self.spans[1],))
        self.assertEqual(len(c.reasons), 3)
        self.assertEqual(review(self.source, c, self.nodes, self.goals), "replay_pending")
        self.nodes[self.spans[1]] *= 2
        self.assertEqual(review(self.source, c, self.nodes, self.goals), "ambiguous_node")

    def test_multigoal_order_matters_even_when_rendering_matches(self):
        c = plan(self.source, self.body, self.steps, self.trace)
        self.nodes[self.spans[0]] = [Step((0,), (2, 1), "both", "left\n\nright")]
        self.assertEqual(review(self.source, c, self.nodes, self.goals), "continuation")

    def test_bad_spans(self):
        trace = self.trace + self.trace[:1]
        c = plan(self.source, self.body, self.steps, trace)
        self.assertEqual(c.reasons.count("duplicate_span"), 2)
        self.assertEqual(review(self.source, c, self.nodes, self.goals), "ambiguous_trace")
        with self.assertRaises(ValueError):
            plan(self.source, self.body, self.steps[::-1], self.trace)
        with self.assertRaises(ValueError):
            plan(self.source, self.body, self.steps, [(*self.spans[0], "skip")])
        self.assertEqual(plan(self.source, self.body, [], trace).reasons,
                         ("no_sequence",) * len(trace))
