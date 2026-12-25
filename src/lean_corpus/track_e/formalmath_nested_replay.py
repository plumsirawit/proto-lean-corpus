"""Partition a single source declaration into independent replay queries.

The caller authenticates lineage, source and declaration before grouping.
An outer trace alone never establishes a child transition. This planner
does not perform verification or confer admission.
"""


def _chain(rows, size):
    end = 0
    items = []
    for lo, hi, key in rows:
        if not (type(lo) is type(hi) is int and end <= lo < hi <= size
                and isinstance(key, str) and key):
            raise ValueError("invalid or overlapping occurrence")
        end = hi
        items.append((lo, hi, key))
    if not items:
        raise ValueError("empty replay chain")
    return tuple(items)


def replay_blocks(size, leaves, edges):
    """Return the outer query followed by each complete nested block.

    Each edge is (outer occurrence, ordered child occurrences), where each
    occurrence is (byte start, byte end, ordered identity). Only one level
    is supported. Keys may recur at different spans.
    """
    if type(size) is not int or size <= 0:
        raise ValueError("invalid source length")
    available = set(_chain(leaves, size))
    nested = []
    for parent, children in edges:
        outer, = _chain([parent], size)
        inner = _chain(children, size)
        if not outer[0] < inner[0][0] or inner[-1][1] > outer[1]:
            raise ValueError("children outside parent")
        if not available.issuperset(inner):
            raise ValueError("partial, repeated or misbound children")
        available.difference_update(inner)
        nested.append((outer, inner))
    nested.sort()
    outer = _chain(sorted([p for p, _ in nested] + list(available)), size)
    return (outer, *(inner for _, inner in nested))
