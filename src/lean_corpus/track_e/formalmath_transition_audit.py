"""Independent replay comparison for diagnostics. No action or graph approval."""
from .formalmath_reduction import require


def _walk(raw, steps):
    require(type(raw) is bytes and type(steps) is list and steps, "missing chain")
    last = None
    end = 0
    for step in steps:
        require(type(step) is list and len(step) == 6, "step shape")
        lo, hi, before, after, goals, pending = step
        require(type(lo) is type(hi) is int and end <= lo < hi <= len(raw), "span")
        for ids, views in ((before, goals), (after, pending)):
            require(type(ids) is type(views) is list and len(ids) == len(views)
                    and all(type(x) is str and x and "\0" not in x for x in ids + views)
                    and len(set(ids)) == len(ids), "frame")
        require(before and (len(before) == 1 if last is None else last == (before, goals)),
                "continuation")
        raw[lo:hi].decode("utf8")
        yield raw[lo:hi], goals, pending
        last, end = (after, pending), hi
    require(last == ([], []), "open")


def audit_transitions(source, named, left, right, original):
    """Check ordered displays, local goal continuity, cross-run aliasing and bytes."""
    require(list(_walk(source, left)) == list(_walk(named, right)), "transition drift")
    delta = right[0][0] - left[0][0]
    forward, reverse = {}, {}
    for a, b in zip(left, right, strict=True):
        require(b[0] - a[0] == b[1] - a[1] == delta, "remap")
        for x, y in zip(a[2] + a[3], b[2] + b[3], strict=True):
            require(forward.setdefault(x, y) == y and reverse.setdefault(y, x) == x,
                    "goal alias")
    flat = [[lo, hi, pre, post, "\n\n".join(g), "\n\n".join(h)]
            for lo, hi, pre, post, g, h in left]
    require(flat == original, "original trace")
