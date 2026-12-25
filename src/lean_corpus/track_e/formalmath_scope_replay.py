"""Independently check closed declaration receipts and ordered replay continuity.

Inputs come from separately isolated source and named-statement executions.
No eligibility, family assignment, verification grant or withdrawal decision.
"""
from .formalmath_admission import canon, require, wire
from .formalmath_reduction import literal_id
from .formalmath_reference_scope import _constants


def checked_sequence(source, named, left, right, original):
    """Return occurrence rows only when both proof graphs and traces agree."""
    require(all(type(x) is bytes for x in (source, named)), "source bytes")
    require(all(type(x) is list and len(x) == 5 and x[0] == "match"
                for x in (left, right)), "missing Lean replay")
    require(canon(left[2:]) == canon(right[2:]), "declaration drift")
    for graph in left[3:]:
        _constants(graph)
        require(all(row[0] != "fvar" for row in graph[1]), "open expression")
    require(original and len(left[1]) == len(right[1]) == len(original), "action coverage")

    def walk(raw, chain):
        previous, end = None, 0
        for lo, hi, pre, post, goals, after in chain:
            require(type(lo) is type(hi) is int and end <= lo < hi <= len(raw), "span")
            for ids, views in ((pre, goals), (post, after)):
                require(type(ids) is type(views) is list and len(ids) == len(views)
                        and all(type(v) is str and v and "\x00" not in v for v in ids + views)
                        and len(set(ids)) == len(ids), "invalid goal frame")
            require(pre and (len(pre) == 1 if previous is None else previous == (pre, goals)),
                    "continuation")
            previous, end = (post, after), hi
            yield goals, after, raw[lo:hi].decode("utf-8")
        require(previous == ([], []), "unfinished proof")

    a, b = list(walk(source, left[1])), list(walk(named, right[1]))
    require(a == b, "action drift")
    shifts = {(r[0] - l[0], r[1] - l[1]) for l, r in zip(left[1], right[1])}
    require(len(shifts) == 1 and all(i == j for i, j in shifts), "nonuniform remap")
    flat = [[lo, hi, u, v, "\n\n".join(g), "\n\n".join(h)]
            for lo, hi, u, v, g, h in left[1]]
    require(canon(flat) == canon(original), "original oracle drift")
    return [wire(dict(goals=g, tactic=t, pair_id=literal_id(g, t))) for g, _, t in a]
