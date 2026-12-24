"""Disjoint trace accounting for one authenticated declaration body.

A parsed step is an outermost action in the declaration's top-level sequence.
Never feed the children of speculative branches as top-level actions.
Candidates require a separate elaboration and replay on the target.
"""

from collections import Counter
from dataclasses import dataclass

from .formalmath_reduction import check_chain, require


@dataclass(frozen=True)
class CapturePlan:
    reasons: tuple
    outer: tuple
    missing: tuple


def plan(source, body, parsed, trace):
    """Assign each trace occurrence exactly once. Count missing parser spans separately.

    parsed contains (start, stop, flagged) in parser order. trace contains
    (start, stop, tactic) in original observation order. Offsets are UTF-8 bytes.
    A gap in the trace can still have an original elaboration node.
    """
    raw = source.encode()
    lo, hi = body
    require(0 <= lo < hi <= len(raw), "parent bounds")
    raw[:lo].decode()
    raw[:hi].decode()
    previous = lo
    steps = {}
    for a, b, flag in parsed:
        require(previous <= a < b <= hi and type(flag) is bool, "parser spans")
        require(raw[a:b].decode().strip(), "empty step")
        steps[a, b] = flag
        previous = b
    spans = []
    for a, b, tactic in trace:
        require(lo <= a < b <= hi and raw[a:b].decode() == tactic, "source mismatch")
        spans.append((a, b))
    if not steps:
        return CapturePlan(("no_sequence",) * len(spans), (), ())
    counts = Counter(spans)
    flagged = any(steps.values())
    result = []
    for span in spans:
        a, b = span
        if counts[span] > 1:
            reason = "duplicate_span"
        elif span in steps:
            reason = "control" if steps[span] else "sibling" if flagged else "ordinary"
        elif any(x <= a and b <= y for x, y in steps):
            reason = "inner_held"
        else:
            reason = "unaligned"
        result.append(reason)
    # A missing action never permits skipping ahead to a later sibling.
    missing = tuple(s for s in steps if s not in counts)
    return CapturePlan(tuple(result), tuple(steps), missing)


def review(source, capture, observations, trace_goals):
    """Require one original node per outer step and the full ordered continuation.

    Only authenticated InfoTree observations keyed by exact source interval
    are in scope. Inner nodes receive no credit, even with identical goals.
    """
    if not capture.outer:
        return "no_sequence"
    if {"unaligned", "duplicate_span"}.intersection(capture.reasons):
        return "ambiguous_trace"
    if set(trace_goals) != set(capture.outer) - set(capture.missing):
        return "trace_coverage"
    queries = []
    for span in capture.outer:
        hits = observations.get(span, ())
        if len(hits) != 1:
            return "missing_node" if not hits else "ambiguous_node"
        step = hits[0]
        if (not step.pre.strip() or bool(step.post.strip()) != bool(step.after)
                or len(set(step.before)) != len(step.before)
                or len(set(step.after)) != len(step.after)):
            return "invalid_state"
        queries.append((trace_goals.get(span, step.pre), span))
    return check_chain(source, queries, observations)
