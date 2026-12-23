"""Offline adapter for the public synthetic Programme A controls only.

Model the two True examples and a discarded alternative. This tests transport,
byte slicing, order, and holds against a Lean witness. It cannot verify Lean
proofs or process arbitrary declarations. Never feed its outputs to admission.
"""

from hashlib import sha256
import json

from .formalmath_reduction import Step, check_chain, literal_id, require

REFERENCE = "2965027203c6d20565d4db689468aa33296b205e09ac79fe0e0fdbe75e5f83aa"
SIMPLE = "example : True → True := by\n  intro h\n  exact h\nexample : True := by trivial\n"
GOAL = "h : True\n⊢ True"


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def branch(inner):
    return f"example (h : True) : True := by first | ({inner}; fail) | exact h\n"


def simulate(mode, source, queries):
    raw = source.encode()
    if mode == "batch":
        require(source == SIMPLE, "outside simple fixture")
        states = {}
        for tactic, step in [
            (b"intro h", Step((1,), (2,), "⊢ True → True", GOAL)),
            (b"exact h", Step((2,), (), GOAL, "")),
            (b"trivial", Step((3,), (), "⊢ True", "")),
        ]:
            pos = raw.index(tactic)
            states[pos, pos + len(tactic)] = [step]
        status = check_chain(source, queries, states)
        # Each nonempty closed path in this synthetic graph ends with a
        # witness of True (the introduced hypothesis or trivial).
        return "match" if status == "replay_pending" else status

    require(source in (branch("exact 0"), branch("exact h")), "outside branch fixture")
    (goal, (lo, hi)), = queries
    require(goal == GOAL, "unexpected branch goal")
    if mode == "inner":
        require(lo == raw.index(b"(", raw.index(b"first")) + 1 and hi == raw.index(b";"),
                "wrong inner interval")
        witness = raw[lo:hi].removeprefix(b"exact ")
    else:
        require(mode == "container" and lo == raw.index(b"first") and hi == len(raw) - 1,
                "wrong container interval")
        # The first alternative always ends in fail. Only the fallback survives.
        witness = raw[lo:hi].rsplit(b"| exact ", 1)[1]
    return "match" if witness == b"h" else "error"


def project(requests):
    require([r[0] for r in requests] == ["batch", "container", "inner", "container", "inner"],
            "request order")
    cases, bindings = [], []
    for j, (mode, (source, (filename, payload))) in enumerate(requests):
        require(filename == "Sample.lean", "filename")
        raw = source.encode()
        blocks = {"batch": payload, "inner": [[payload]], "container": [payload]}[mode]
        for i, queries in enumerate(blocks):
            result = simulate(mode, source, queries)
            pairs = []
            for k, (goal, (lo, hi)) in enumerate(queries):
                tactic = raw[lo:hi].decode()
                uid = literal_id(goal, tactic)
                pairs.append([goal, tactic, uid])
                cls = ("C" if tactic.startswith("intro ") else
                       "B" if tactic.startswith("exact ") else "A")
                bindings.append(dict(
                    case=[j, i], step=k, source=sha256(raw).hexdigest(), file=filename,
                    declaration=raw.count(b"example ", 0, lo) - 1, span=[lo, hi],
                    goal_key=sha256(canonical(goal)).hexdigest(), literal=uid,
                    rendered=literal_id(goal, tactic.strip()), requested_class=cls,
                    family=None, split=None))
            cases.append(dict(case=[j, i], mode=mode, pairs=pairs, result=result,
                              disposition=result if mode == "batch" else mode + "_hold",
                              split=None, grants=0))
    require(len(cases) == 9 and len(bindings) == 12, "incomplete controls")
    return dict(reference=REFERENCE, cases=cases, training=False, release=False), bindings


def compare(actual, bindings, expected, context):
    """Compare normalized occurrence bindings and complete ordered envelopes."""
    def indexed(rows):
        by_key = {(tuple(r["case"]), r["step"]): canonical(r) for r in rows}
        require(len(by_key) == len(rows), "duplicate binding")
        return by_key

    left, right = indexed(context["occurrences"]), indexed(bindings)
    require(context["goal_sep"] == "\n" and context["assignment"] == "diagnostic-only"
            and context["training"] is False and context["release"] is False
            and canonical(context["grants"]) == b"0", "context drift")
    return dict(missing=len(left.keys() - right.keys()), extra=len(right.keys() - left.keys()),
                changed=sum(left[k] != right[k] for k in left.keys() & right.keys()),
                same_ordered_bindings=canonical(context["occurrences"]) == canonical(bindings),
                same_ordered_outcomes=canonical(actual) == canonical(expected))
