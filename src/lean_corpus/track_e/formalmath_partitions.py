"""Check all independent cohorts on one authenticated family graph."""

from collections import defaultdict, deque


def independent_members(groups, edges, cohorts, *, guard):
    """Return handles surviving external holds in each proposed cohort.

    Callers supply an independently reconstructed graph and disjoint sets of
    candidate handles after historical restrictions. Unassigned handles stay
    held. A family spanning cohorts cannot belong to any one of them. This
    computes membership only. It does not issue or refresh decisions.
    """
    guard()
    if not groups or not cohorts:
        raise ValueError("empty partition")
    owner = {}
    for label, handles in cohorts.items():
        if label is None:
            raise ValueError("reserved label")
        for h in handles:
            if h not in groups or h in owner:
                raise ValueError("unknown or repeated handle")
            owner[h] = label

    labels = {}
    blocked = set()
    for i, (h, family) in enumerate(groups.items()):
        if i % 512 == 0:
            guard()
        label = owner.get(h)
        if labels.setdefault(family, label) != label or label is None:
            blocked.add(family)

    # For a child to survive, every parent must survive in the same cohort.
    children = defaultdict(set)
    for i, (parent, child) in enumerate(edges):
        if i % 512 == 0:
            guard()
        if (parent not in labels or child not in labels or parent == child
                or child in children[parent]):
            raise ValueError("invalid dependency")
        children[parent].add(child)
        if labels[parent] != labels[child]:
            blocked.add(child)

    todo = deque(blocked)
    visits = 0
    while todo:
        if visits % 512 == 0:
            guard()
        visits += 1
        for child in children[todo.popleft()]:
            if child not in blocked:
                blocked.add(child)
                todo.append(child)

    result = {k: set() for k in cohorts}
    for h, family in groups.items():
        if family not in blocked:
            result[owner[h]].add(h)
    guard()
    return result
