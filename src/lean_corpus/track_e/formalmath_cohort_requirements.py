"""Diagnostic cohort sensitivity on a complete, frozen dependency graph."""

from collections import defaultdict, deque


def requirements(families, edges, initial, *, guard):
    """Compute required cohort bits under conjunctive parent dependencies.

    Each caller-supplied family must have an explicit assignment. None means
    unavailable in every scenario. Zero means no initial cohort requirement.
    A nonnegative mask specifies all cohorts needed before considering parents.
    Results describe structural reachability only and never confer eligibility.
    """
    guard()
    if not families or initial.keys() != set(families):
        raise ValueError("missing or unknown family")
    masks = dict(initial)
    for mask in masks.values():
        if mask is not None and (type(mask) is not int or mask < 0):
            raise ValueError("invalid mask")
    children = defaultdict(set)
    for i, (p, q) in enumerate(edges):
        if i % 512 == 0:
            guard()
        if p not in masks or q not in masks or p == q or q in children[p]:
            raise ValueError("invalid dependency")
        children[p].add(q)

    # Every update adds a required bit or makes the family unavailable.
    # Cycles converge without a topological sort.
    queue = deque(f for f, mask in masks.items() if mask != 0)
    pending = set(queue)
    steps = 0
    while queue:
        if steps % 512 == 0:
            guard()
        steps += 1
        parent = queue.popleft()
        pending.remove(parent)
        inherited = masks[parent]
        for child in children[parent]:
            current = masks[child]
            if current is None:
                continue
            updated = None if inherited is None else current | inherited
            if updated != current:
                masks[child] = updated
                if child not in pending:
                    queue.append(child)
                    pending.add(child)
    guard()
    return masks
