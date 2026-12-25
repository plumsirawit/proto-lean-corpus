"""Read-only loss simulation on an authenticated, frozen family graph.

A reader is indivisible. Family survival estimates describe a potential
rebuild from originals only. They never authorize a row or extend expiry.
"""
from collections import defaultdict, deque
from itertools import combinations

from .formalmath_partitions import independent_members


def failure_sets(groups, edges, sources, cohorts, blocked, *, guard):
    """Propagate each missing source separately and cross-check every combination."""
    guard()
    if not sources or len(sources) > 8 or not cohorts or None in cohorts:
        raise ValueError("bounded diagnostic scope")
    families = set(groups.values())
    if not set(blocked) <= families:
        raise ValueError("unknown hold")
    assigned = {}
    for source, members in sources.items():
        if not source or not members:
            raise ValueError("empty source")
        for h in members:
            if h not in groups or h in assigned:
                raise ValueError("invalid source coverage")
            assigned[h] = source
    owner = {}
    bindings = {}
    for label, members in cohorts.items():
        if not members:
            raise ValueError("empty cohort")
        for h in members:
            if h in owner or h not in assigned:
                raise ValueError("invalid cohort coverage")
            owner[h] = label
        bindings[label] = {assigned[h] for h in members}
    if owner.keys() != assigned.keys():
        raise ValueError("incomplete cohort coverage")
    links = list(edges)
    children = defaultdict(set)
    for a, b in links:
        children[a].add(b)

    def rebuild(missing):
        permitted = {k: {h for h in members if groups[h] not in blocked
                         and assigned[h] not in missing} for k, members in cohorts.items()}
        return independent_members(groups, links, permitted, guard=guard)

    base = rebuild(set())
    labels = {groups[h]: key for key, members in base.items() for h in members}
    direct = defaultdict(set)
    for h, f in groups.items():
        if f in labels:
            if h not in base[labels[f]]:
                raise ValueError("partial family")
            direct[f].add(assigned[h])
    required = {f: set(direct[f]) for f in labels}
    pending = deque(required)
    visits = 0
    while pending:
        if visits % 512 == 0:
            guard()
        visits += 1
        parent = pending.popleft()
        for child in children[parent]:
            if child in required and not required[parent] <= required[child]:
                required[child].update(required[parent])
                pending.append(child)
    outcomes = {}
    for n in range(len(sources) + 1):
        for subset in combinations(sources, n):
            guard()
            missing = frozenset(subset)
            actual = base if not missing else rebuild(missing)
            suspended = {label for label, requests in bindings.items() if requests & missing}
            for label in cohorts:
                expected = {h for h in base[label] if required[groups[h]].isdisjoint(missing)}
                if expected != actual[label]:
                    raise ValueError("dependency disagreement")
                if expected != base[label] and label not in suspended:
                    raise ValueError("uncontained loss")
            outcomes[missing] = suspended
    guard()
    return dict(direct=dict(direct), required=required, suspended=outcomes)
