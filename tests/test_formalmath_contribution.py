"""Public synthetic controls for closed-term and tactic-contribution checks."""

from copy import deepcopy
import unittest

from lean_corpus.track_e.formalmath_admission import digest
from lean_corpus.track_e.formalmath_contribution import (
    assess_contribution, compare_closed, marked_use,
)


def const(name):
    return ["const", name]


def bvar(index):
    return ["bvar", index]


def app(function, argument):
    return ["app", function, argument]


def lam(name, body, *, domain=None, annotation="default"):
    return ["lam", name, annotation, domain or const("True"), body]


def forall(name, body, *, domain=None, annotation="default"):
    return ["forall", name, annotation, domain or const("True"), body]


def let(name, value, body, *, domain=None, annotation="default"):
    return ["let", name, annotation, domain or const("True"), value, body]


def mark(marker, value):
    return ["mark", marker, value]


def mdata(metadata, value):
    return ["mdata", metadata, value]


def consumed_root(marker=None):
    value = const("lemmaProof")
    if marker is not None:
        value = mark(marker, value)
    # Inside the lambda, bvar 1 is the outer let binding and bvar 0 is x.
    return let("lemma", value, lam("x", app(bvar(1), bvar(0))))


def unused_root(marker=None):
    value = const("unusedProof")
    if marker is not None:
        value = mark(marker, value)
    return let("unused", value, lam("x", bvar(0)))


def delayed_root(marker=None):
    value = lam("inner", bvar(1))
    if marker is not None:
        value = mark(marker, value)
    # The marked assignment is under outer and inner binders. The let body
    # consumes the let-bound result, while the value refers to outer by index.
    return lam("outer", let("lemma", value, app(bvar(0), const("argument"))))


def nested_unused_root(marker=None):
    value = const("outerProof")
    if marker is not None:
        value = mark(marker, value)
    # The inner value mentions outer, but the inner binding is never consumed.
    inner = let("inner", bvar(0), const("finished"))
    return let("outer", value, inner)


def type_only_root(marker=None):
    value = const("typeOnlyProof")
    if marker is not None:
        value = mark(marker, value)
    # The outer binding occurs only in the lambda domain, not its proof body.
    return let("typeOnly", value, lam("x", bvar(0), domain=bvar(0)))


SOURCE = "example : True := by\n  exact lemma\n"
RAW = SOURCE.encode()
LO = RAW.index(b"exact")
HI = LO + len(b"exact lemma")
SPAN = [LO, HI]
PREFIX = RAW[:LO].decode()


def receipt(term, reference, subset="exact", *, noop=False, continuation="complete",
            goals=None, holds=None, source=SOURCE, span=SPAN):
    return {
        "source": source,
        "span": list(span),
        "tactic": "skip" if noop else RAW[span[0]:span[1]].decode(),
        "prefix": source.encode()[:span[0]].decode(),
        "goals": deepcopy(goals if goals is not None else [["goal", "⊢ True"]]),
        "term": deepcopy(term),
        "reference": deepcopy(reference),
        "subset": subset,
        "continuation": continuation,
        "holds": list(holds or []),
    }


def trace(root, marker="assignment", *, marked=None, source=SOURCE, span=SPAN):
    return marked_use(marked if marked is not None else mark(marker, root),
                      root, marker, source=source, span=span)


class ClosedComparison(unittest.TestCase):
    def test_exact_then_nested_alpha(self):
        left = lam("outer", let("inner", const("lemma"), app(bvar(0), bvar(1))),
                   annotation="implicit")
        right = lam("renamedOuter", let("renamedInner", const("lemma"),
                                       app(bvar(0), bvar(1))), annotation="implicit")
        exact = compare_closed(left, left)
        self.assertEqual(exact["classification"], "exact")
        self.assertEqual(exact["renamings"], [])
        alpha = compare_closed(left, right)
        self.assertEqual(alpha["classification"], "alpha_verified")
        self.assertEqual(len(alpha["renamings"]), 2)
        self.assertEqual(compare_closed(left, right)["difference_sha256"],
                         alpha["difference_sha256"])

    def test_forall_and_let_names_are_the_only_permitted_difference(self):
        left = forall("a", let("b", const("value"), bvar(0)), annotation="implicit")
        right = forall("x", let("y", const("value"), bvar(0)), annotation="implicit")
        self.assertEqual(compare_closed(left, right)["classification"], "alpha_verified")
        for mutate in (
            lambda term: term.__setitem__(2, "default"),
            lambda term: term[3].__setitem__(1, "False"),
            lambda term: term[4].__setitem__(2, "implicit"),
            lambda term: term[4].__setitem__(4, const("other")),
        ):
            changed = deepcopy(right)
            mutate(changed)
            self.assertEqual(compare_closed(left, changed)["classification"], "hold")

    def test_capture_constants_metadata_projections_and_open_terms_hold(self):
        left = lam("h1", lam("h2", app(bvar(0), bvar(1))))
        swapped = lam("h1", lam("h2", app(bvar(1), bvar(0))))
        self.assertEqual(compare_closed(left, swapped)["classification"], "hold")
        changed_constant = lam("h1", lam("h2", app(bvar(0), const("other"))))
        self.assertEqual(compare_closed(left, changed_constant)["classification"], "hold")
        self.assertEqual(compare_closed(mdata({"x": 1}, left),
                                        mdata({"x": 2}, left))["classification"], "hold")
        self.assertEqual(compare_closed(["proj", "S", 0, left],
                                        ["proj", "S", 1, left])["classification"], "hold")
        for open_term in (["fvar", "h"], ["bvar", 0], ["mvar", 0],
                          ["sort", ["mvar", 0]]):
            self.assertEqual(compare_closed(open_term, open_term)["classification"], "hold")

    def test_deterministic_difference_record(self):
        left = lam("a", bvar(0))
        right = lam("b", bvar(0))
        first = compare_closed(left, right)
        second = compare_closed(deepcopy(left), deepcopy(right))
        self.assertEqual(first, second)
        self.assertEqual(first["left_sha256"], digest(left))
        self.assertEqual(first["right_sha256"], digest(right))


class MarkedAssignmentUse(unittest.TestCase):
    def test_consumed_and_unused_let_values(self):
        consumed = consumed_root()
        result = trace(consumed, marked=consumed_root("assignment"))
        self.assertEqual(result["status"], "consumed")
        self.assertEqual(result["visible_markers"], ["assignment"])
        self.assertEqual(result["root_sha256"], digest(consumed))
        unused = unused_root()
        result = trace(unused, marked=unused_root("assignment"))
        self.assertEqual(result["status"], "unused")
        self.assertEqual(result["visible_markers"], [])

    def test_delayed_assignment_under_binders_and_shadowing(self):
        delayed = delayed_root()
        result = trace(delayed, marker="delayed", marked=delayed_root("delayed"))
        self.assertEqual(result["status"], "consumed")
        shadowed = let("h", const("outerProof"), lam("h", app(bvar(1), bvar(0))))
        shadowed_marked = let("h", mark("outer", const("outerProof")),
                              lam("h", app(bvar(1), bvar(0))))
        result = trace(shadowed, marker="outer", marked=shadowed_marked)
        self.assertEqual(result["status"], "consumed")

    def test_unused_nested_value_and_type_only_use_do_not_count(self):
        nested = nested_unused_root()
        result = trace(nested, marker="outer", marked=nested_unused_root("outer"))
        self.assertEqual(result["status"], "unused")
        type_only = type_only_root()
        result = trace(type_only, marker="type", marked=type_only_root("type"))
        self.assertEqual(result["status"], "unused")

    def test_root_marker_and_closed_term_controls(self):
        root = consumed_root()
        changed = consumed_root("assignment")
        changed[4] = const("different")
        self.assertEqual(trace(root, marked=changed)["status"], "hold")
        repeated = mark("assignment", mark("assignment", const("lemmaProof")))
        self.assertEqual(trace(root, marked=repeated)["status"], "hold")
        self.assertEqual(trace(root, marked=mark("other", root))["status"], "hold")
        self.assertEqual(trace(["fvar", "h"], marked=mark("assignment", ["fvar", "h"]))
                         ["status"], "hold")


class ContributionAssessment(unittest.TestCase):
    def setUp(self):
        self.root = consumed_root()
        self.traced = trace(self.root, marked=consumed_root("assignment"))
        self.original = receipt(self.root, self.root)
        self.failed = receipt(None, self.root, noop=True, continuation="failed")

    def test_positive_use_plus_failed_continuation_is_only_synthetic_candidate(self):
        result = assess_contribution(self.original, self.failed, self.traced)
        self.assertEqual(result["status"], "candidate")
        self.assertEqual(result["admission"], "not_granted")
        self.assertEqual(result["reason"], "positive_use_with_failed_continuation")
        without_use = unused_root()
        unused_trace = trace(without_use, marked=unused_root("assignment"))
        original = receipt(without_use, without_use)
        failed = receipt(None, without_use, noop=True, continuation="failed")
        result = assess_contribution(original, failed, unused_trace)
        self.assertEqual(result["status"], "hold")
        self.assertEqual(result["reason"], "no_positive_assignment_use")

    def test_redundant_state_only_and_changed_proof_noops_hold(self):
        complete = receipt(self.root, self.root, noop=True)
        # A complete no-op receipt uses the synthetic skip marker but retains
        # the authenticated term and reference for comparison.
        complete["tactic"] = "skip"
        result = assess_contribution(self.original, complete, self.traced)
        self.assertEqual(result["reason"], "redundant_noop")
        swapped = receipt(self.root, self.root, noop=True,
                          goals=[["h2", "same"], ["h1", "same"]])
        result = assess_contribution(self.original, swapped, self.traced)
        self.assertEqual(result["reason"], "state_only_change")
        changed = consumed_root()
        changed[4] = const("changedProof")
        changed_receipt = receipt(changed, changed, noop=True)
        result = assess_contribution(self.original, changed_receipt, self.traced)
        self.assertEqual(result["reason"], "reference_drift")

    def test_subset_reference_source_and_hold_bindings(self):
        alpha_reference = lam("x", bvar(0))
        alpha_term = lam("renamed", bvar(0))
        alpha_trace = trace(alpha_term, marked=mark("assignment", alpha_term))
        alpha_original = receipt(alpha_term, alpha_reference, "alpha_verified")
        alpha_failed = receipt(None, alpha_reference, "alpha_verified",
                               noop=True, continuation="failed")
        result = assess_contribution(alpha_original, alpha_failed, alpha_trace)
        self.assertEqual(result["status"], "candidate")
        wrong_subset = receipt(None, alpha_reference, "exact",
                               noop=True, continuation="failed")
        self.assertEqual(assess_contribution(alpha_original, wrong_subset, alpha_trace)
                         ["reason"], "subset_drift")
        wrong_reference = receipt(None, self.root, "alpha_verified",
                                  noop=True, continuation="failed")
        self.assertEqual(assess_contribution(alpha_original, wrong_reference, alpha_trace)
                         ["reason"], "reference_drift")
        other_span = [LO, HI - 1]
        other_trace = trace(self.root, marked=consumed_root("assignment"), span=other_span)
        self.assertEqual(assess_contribution(self.original, self.failed, other_trace)
                         ["reason"], "trace_binding")
        held = receipt(self.root, self.root, holds=["ancestry"])
        result = assess_contribution(held, self.failed, self.traced)
        self.assertEqual(result["reason"], "inherited_hold")
        self.assertIn("ancestry", result["holds"])

    def test_failed_continuation_alone_and_forged_root_never_earn_credit(self):
        unused = unused_root()
        original = receipt(unused, unused)
        failed = receipt(None, unused, noop=True, continuation="failed")
        forged = dict(self.traced)
        result = assess_contribution(original, failed, forged)
        self.assertEqual(result["status"], "hold")
        self.assertEqual(result["reason"], "trace_root_binding")
        forged = dict(self.traced, root_sha256=digest(self.root), status="consumed")
        changed_original = receipt(unused, unused)
        result = assess_contribution(changed_original, failed, forged)
        self.assertEqual(result["reason"], "trace_root_binding")


if __name__ == "__main__":
    unittest.main()
