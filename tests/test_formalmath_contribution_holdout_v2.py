"""Versioned disjoint holdout created after the V1 paired success.

V1 is imported unchanged. Do not edit either frozen file to accommodate an
implementation; later changes require another versioned holdout.
"""

from copy import deepcopy
import unittest

from test_formalmath_contribution_holdout import (
    DisjointContributionHoldout as FrozenContributionHoldoutV1,
    a, b, c, f, l, let, mark, receipt, root_with_marker, trace,
)
from lean_corpus.track_e.formalmath_contribution import (
    assess_contribution, compare_closed,
)

SOURCE = "example : True := by\n  exact lemma\n"
SPAN = [23, 34]


class VersionedContributionHoldoutV2(unittest.TestCase):
    def test_09_repeated_comparison_is_deterministic_and_input_preserving(self):
        left = l("a", let("b", c("value"), b(0)), annotation="implicit")
        right = l("x", let("y", c("value"), b(0)), annotation="implicit")
        left_snapshot, right_snapshot = deepcopy(left), deepcopy(right)
        first = compare_closed(left, right)
        second = compare_closed(left, right)
        self.assertEqual(first, second)
        self.assertEqual(first["classification"], "alpha_verified")
        self.assertEqual(left, left_snapshot)
        self.assertEqual(right, right_snapshot)
        exact = compare_closed(left, left)
        self.assertEqual(exact["classification"], "exact")
        self.assertNotEqual(exact["difference_sha256"], first["difference_sha256"])

    def test_10_repeated_trace_is_deterministic_and_result_not_aliased(self):
        original = root_with_marker()
        marked = root_with_marker("assignment")
        original_snapshot, marked_snapshot = deepcopy(original), deepcopy(marked)
        first = trace(original, marked, "assignment", SOURCE, SPAN)
        second = trace(original, marked, "assignment", SOURCE, SPAN)
        self.assertEqual(first, second)
        self.assertEqual(first["status"], "consumed")
        first["visible_markers"].append("forged")
        first["root_sha256"] = "0" * 64
        third = trace(original, marked, "assignment", SOURCE, SPAN)
        self.assertEqual(third, second)
        self.assertEqual(original, original_snapshot)
        self.assertEqual(marked, marked_snapshot)

    def test_11_repeated_assessment_preserves_receipts_and_holds(self):
        root = root_with_marker()
        traced = trace(root, root_with_marker("assignment"), "assignment", SOURCE, SPAN)
        original = receipt(root, root, SOURCE, SPAN)
        failed = receipt(None, root, SOURCE, SPAN, noop=True, continuation="failed")
        snapshot = deepcopy((original, failed, traced))
        first = assess_contribution(original, failed, traced)
        second = assess_contribution(original, failed, traced)
        self.assertEqual(first, second)
        self.assertEqual(first["status"], "candidate")
        self.assertEqual((original, failed, traced), snapshot)
        held = deepcopy(original)
        held["holds"] = ["rights-review"]
        result = assess_contribution(held, failed, traced)
        self.assertEqual(result["status"], "hold")
        self.assertEqual(result["reason"], "inherited_hold")

    def test_12_mutation_after_call_cannot_reuse_stale_credit(self):
        original = root_with_marker()
        marked = root_with_marker("assignment")
        first = trace(original, marked, "assignment", SOURCE, SPAN)
        self.assertEqual(first["status"], "consumed")
        marked[4] = c("changedProof")
        second = trace(original, marked, "assignment", SOURCE, SPAN)
        self.assertEqual(second["status"], "hold")
        self.assertEqual(second["reason"], "original_root_mismatch")

        root = root_with_marker()
        traced = trace(root, root_with_marker("assignment"), "assignment", SOURCE, SPAN)
        original_receipt = receipt(root, root, SOURCE, SPAN)
        failed = receipt(None, root, SOURCE, SPAN, noop=True, continuation="failed")
        self.assertEqual(assess_contribution(original_receipt, failed, traced)["status"],
                         "candidate")
        original_receipt["term"][4] = c("changedProof")
        with self.assertRaisesRegex(ValueError, "subset classification"):
            assess_contribution(original_receipt, failed, traced)

    def test_13_eviction_pressure_cannot_change_semantics(self):
        records = []
        for index in range(140):
            original = let(f"v{index}", c(f"proof{index}"), l("x", a(b(1), b(0))))
            marked = let(f"v{index}", mark(f"marker{index}", c(f"proof{index}")),
                         l("x", a(b(1), b(0))))
            marker = f"marker{index}"
            traced = trace(original, marked, marker, SOURCE, SPAN)
            self.assertEqual(traced["status"], "consumed")
            records.append((original, marked, marker, traced))
        for original, marked, marker, expected in (records[0], records[63], records[-1]):
            self.assertEqual(trace(original, marked, marker, SOURCE, SPAN), expected)

    def test_14_exact_and_alpha_remain_separate_under_repetition(self):
        reference = f("a", let("b", c("value"), b(0)), annotation="implicit")
        alpha = f("x", let("y", c("value"), b(0)), annotation="implicit")
        exact = [compare_closed(reference, reference) for _ in range(3)]
        renamed = [compare_closed(alpha, reference) for _ in range(3)]
        self.assertEqual({row["classification"] for row in exact}, {"exact"})
        self.assertEqual({row["classification"] for row in renamed}, {"alpha_verified"})
        self.assertEqual(len({row["difference_sha256"] for row in exact}), 1)
        self.assertEqual(len({row["difference_sha256"] for row in renamed}), 1)
        self.assertNotEqual(exact[0]["difference_sha256"], renamed[0]["difference_sha256"])
        original = receipt(alpha, reference, SOURCE, SPAN, subset="alpha_verified")
        wrong = receipt(alpha, reference, SOURCE, SPAN, subset="exact", noop=True)
        traced = trace(alpha, mark("assignment", alpha), "assignment", SOURCE, SPAN)
        with self.assertRaisesRegex(ValueError, "subset classification"):
            assess_contribution(original, wrong, traced)

    def test_15_failed_continuation_alone_never_becomes_candidate(self):
        original = let("unused", c("unusedProof"), l("x", b(0)))
        marked = let("unused", mark("assignment", c("unusedProof")), l("x", b(0)))
        traced = trace(original, marked, "assignment", SOURCE, SPAN)
        self.assertEqual(traced["status"], "unused")
        original_receipt = receipt(original, original, SOURCE, SPAN)
        failed = receipt(None, original, SOURCE, SPAN, noop=True, continuation="failed")
        for _ in range(3):
            result = assess_contribution(original_receipt, failed, traced)
            self.assertEqual(result["status"], "hold")
            self.assertEqual(result["reason"], "no_positive_assignment_use")

    def test_16_source_span_and_root_bindings_survive_reordering(self):
        root = root_with_marker()
        marked = root_with_marker("assignment")
        utf_source = "example : α → α := by\n  exact h\n"
        raw = utf_source.encode()
        lo = raw.index(b"exact")
        utf_span = [lo, lo + len(b"exact h")]
        ascii_trace = trace(root, marked, "assignment", SOURCE, SPAN)
        utf_trace = trace(root, marked, "assignment", utf_source, utf_span)
        self.assertNotEqual(ascii_trace["source_sha256"], utf_trace["source_sha256"])
        self.assertNotEqual(ascii_trace["span"], utf_trace["span"])
        original = receipt(root, root, SOURCE, SPAN)
        failed = receipt(None, root, SOURCE, SPAN, noop=True, continuation="failed")
        self.assertEqual(assess_contribution(original, failed, ascii_trace)["status"],
                         "candidate")
        self.assertEqual(assess_contribution(original, failed, utf_trace)["reason"],
                         "trace_binding")
        self.assertEqual(assess_contribution(original, failed, ascii_trace)["status"],
                         "candidate")


if __name__ == "__main__":
    unittest.main()
