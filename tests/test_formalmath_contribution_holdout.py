"""Frozen disjoint public holdout for synthetic tactic contribution.

After the first successful paired run, changes require a new versioned file;
this holdout must not be edited to accommodate an implementation.
"""

from copy import deepcopy
import unittest

from lean_corpus.track_e.formalmath_contribution import (
    assess_contribution, compare_closed, marked_use,
)


def c(name):
    return ["const", name]


def b(index):
    return ["bvar", index]


def a(function, argument):
    return ["app", function, argument]


def l(name, body, *, domain=None, annotation="default"):
    return ["lam", name, annotation, domain or c("True"), body]


def f(name, body, *, domain=None, annotation="default"):
    return ["forall", name, annotation, domain or c("True"), body]


def let(name, value, body, *, domain=None, annotation="default"):
    return ["let", name, annotation, domain or c("True"), value, body]


def mark(marker, value):
    return ["mark", marker, value]


def metadata(value, body):
    return ["mdata", value, body]


def root_with_marker(marker=None):
    value = c("lemmaProof")
    if marker:
        value = mark(marker, value)
    return let("lemma", value, l("x", a(b(1), b(0))))


def receipt(term, reference, source, span, *, subset="exact", noop=False,
            continuation="complete", goals=None, holds=None):
    raw = source.encode()
    return {"source": source, "span": list(span),
            "tactic": "skip" if noop else raw[span[0]:span[1]].decode(),
            "prefix": raw[:span[0]].decode(),
            "goals": deepcopy(goals if goals is not None else [["g", "⊢ True"]]),
            "term": deepcopy(term), "reference": deepcopy(reference),
            "subset": subset, "continuation": continuation,
            "holds": list(holds or [])}


def trace(original, marked, marker, source, span):
    return marked_use(marked, original, marker, source=source, span=span)


class DisjointContributionHoldout(unittest.TestCase):
    def test_01_utf8_byte_spans_bind_the_original_action(self):
        source = "example : α → α := by\n  exact h\n"
        raw = source.encode()
        character_lo = source.index("exact")
        lo = raw.index(b"exact")
        hi = lo + len(b"exact h")
        self.assertNotEqual(character_lo, lo)
        root = l("h", b(0))
        marked = mark("assignment", root)
        traced = trace(root, marked, "assignment", source, [lo, hi])
        original = receipt(root, root, source, [lo, hi])
        failed = receipt(None, root, source, [lo, hi], noop=True,
                         continuation="failed")
        result = assess_contribution(original, failed, traced)
        self.assertEqual(result["status"], "candidate")
        wrong = trace(root, marked, "assignment", source, [lo, hi - 1])
        self.assertEqual(assess_contribution(original, failed, wrong)["reason"],
                         "trace_binding")

    def test_02_universe_and_metadata_changes_are_not_alpha(self):
        left = l("a", ["sort", ["succ", "zero"]])
        renamed = l("b", ["sort", ["succ", "zero"]])
        self.assertEqual(compare_closed(left, renamed)["classification"],
                         "alpha_verified")
        universe = l("b", ["sort", ["max", "zero", "zero"]])
        self.assertEqual(compare_closed(left, universe)["classification"], "hold")
        self.assertEqual(compare_closed(metadata({"tag": 1}, left),
                                        metadata({"tag": 1}, renamed))["classification"],
                         "alpha_verified")
        self.assertEqual(compare_closed(metadata({"tag": 1}, left),
                                        metadata({"tag": 2}, renamed))["classification"],
                         "hold")

    def test_03_nested_consumption_does_not_consume_outer_value(self):
        inner_original = let("inner", c("innerProof"), a(b(0), c("argument")))
        inner_marked = let("inner", mark("inner", c("innerProof")),
                           a(b(0), c("argument")))
        original = let("outer", c("outerProof"), inner_original)
        marked = let("outer", mark("outer", c("outerProof")), inner_marked)
        source = "example : True := by\n  exact lemma\n"
        span = [23, 34]
        outer = trace(original, marked, "outer", source, span)
        inner = trace(original, marked, "inner", source, span)
        self.assertEqual(outer["status"], "unused")
        self.assertEqual(inner["status"], "consumed")
        self.assertEqual(inner["visible_markers"], ["inner"])

    def test_04_malformed_hidden_unused_values_still_hold(self):
        original = let("unused", c("ok"), c("finished"))
        source = "example : True := by\n  exact lemma\n"
        span = [23, 34]
        for hidden in (["mvar", 0], ["fvar", "hidden"], ["bvar", 99]):
            with self.subTest(hidden=hidden):
                marked = let("unused", mark("hidden", hidden), c("finished"))
                self.assertEqual(trace(original, marked, "hidden", source, span)["status"],
                                 "hold")

    def test_05_delayed_shadowing_and_capture_remain_distinct(self):
        original = l("outer", let("h", l("inner", b(1)), a(b(0), c("argument"))))
        marked = l("outer", let("h", mark("delayed", l("inner", b(1))),
                                a(b(0), c("argument"))))
        source = "example : True := by\n  exact lemma\n"
        span = [23, 34]
        self.assertEqual(trace(original, marked, "delayed", source, span)["status"],
                         "consumed")
        captured = l("outer", let("h", l("inner", b(0)), a(b(0), c("argument"))))
        self.assertEqual(compare_closed(original, captured)["classification"], "hold")
        changed_marked = l("outer", let("h", mark("delayed", l("inner", b(0))),
                                        a(b(0), c("argument"))))
        self.assertEqual(trace(original, changed_marked, "delayed", source, span)["status"],
                         "hold")

    def test_06_swapped_same_type_goal_identities_are_not_redundant(self):
        root = root_with_marker()
        marked = root_with_marker("assignment")
        source = "example : True := by\n  exact lemma\n"
        span = [23, 34]
        traced = trace(root, marked, "assignment", source, span)
        goals = [["h1", "same display"], ["h2", "same display"]]
        original = receipt(root, root, source, span, goals=goals)
        swapped = receipt(root, root, source, span, noop=True,
                          goals=list(reversed(goals)))
        result = assess_contribution(original, swapped, traced)
        self.assertEqual(result["status"], "hold")
        self.assertEqual(result["reason"], "state_only_change")
        self.assertFalse(result["same_ordered_state"])

    def test_07_exact_and_alpha_classifications_do_not_merge(self):
        reference = f("a", let("b", c("value"), b(0)), annotation="implicit")
        alpha = f("x", let("y", c("value"), b(0)), annotation="implicit")
        exact_result = compare_closed(reference, reference)
        alpha_result = compare_closed(alpha, reference)
        self.assertEqual(exact_result["classification"], "exact")
        self.assertEqual(alpha_result["classification"], "alpha_verified")
        self.assertNotEqual(exact_result["difference_sha256"],
                            alpha_result["difference_sha256"])
        source = "example : True := by\n  exact lemma\n"
        span = [23, 34]
        traced = trace(alpha, mark("assignment", alpha), "assignment", source, span)
        original = receipt(alpha, reference, source, span, subset="alpha_verified")
        redundant = receipt(alpha, reference, source, span, subset="alpha_verified",
                            noop=True)
        self.assertEqual(assess_contribution(original, redundant, traced)["reason"],
                         "redundant_noop")
        wrong_subset = receipt(alpha, reference, source, span, subset="exact", noop=True)
        with self.assertRaisesRegex(ValueError, "subset classification"):
            assess_contribution(original, wrong_subset, traced)

    def test_08_alpha_candidate_preserves_inherited_holds(self):
        reference = l("a", b(0))
        alpha = l("renamed", b(0))
        source = "example : True := by\n  exact lemma\n"
        span = [23, 34]
        traced = trace(alpha, mark("assignment", alpha), "assignment", source, span)
        original = receipt(alpha, reference, source, span, subset="alpha_verified",
                           holds=["rights-review"])
        failed = receipt(None, reference, source, span, subset="alpha_verified",
                         noop=True, continuation="failed")
        result = assess_contribution(original, failed, traced)
        self.assertEqual(result["status"], "hold")
        self.assertEqual(result["reason"], "inherited_hold")
        self.assertEqual(result["holds"], ["rights-review"])
        original["holds"] = []
        self.assertEqual(assess_contribution(original, failed, traced)["status"],
                         "candidate")


if __name__ == "__main__":
    unittest.main()
