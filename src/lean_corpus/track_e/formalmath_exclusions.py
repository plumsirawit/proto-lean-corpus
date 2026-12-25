"""Diagnostic hold attribution only. Never issues a split or a clearance."""

from collections import defaultdict, deque

from .formalmath_partitions import independent_members


def explain(groups, links, roster, reasons, *, guard):
    """Reproduce family closure and retain one shortest witness per reason.

    roster assigns a processing label or None (unavailable) to every handle.
    Substantive restrictions, including scientific split conflicts, belong
    in reasons and remain fixed when changing processing labels.
    """
    guard()
    if not groups or groups.keys() != roster.keys():
        raise ValueError("incomplete roster")
    labels = defaultdict(set)
    owners = defaultdict(set)
    for handle, family in groups.items():
        labels[family].add(roster[handle])
    if not reasons.keys() <= labels.keys():
        raise ValueError("unknown restriction")
    roots = defaultdict(set)
    for family, tags in reasons.items():
        for tag in tags:
            if not isinstance(tag, str) or not tag or tag in {"unavailable", "boundary"}:
                raise ValueError("invalid restriction")
            roots[tag].add(family)
    for family, values in labels.items():
        if None in values:
            roots["unavailable"].add(family)
        elif len(values) > 1:
            roots["boundary"].add(family)
    children = defaultdict(set)
    edges = list(links)
    for parent, child in edges:
        if parent not in labels or child not in labels:
            raise ValueError("unknown endpoint")
        children[parent].add(child)
        if (None not in labels[parent] and None not in labels[child]
                and labels[parent].isdisjoint(labels[child])):
            roots["boundary"].add(child)
    # Independent oracle masks the explicit restrictions before partitioning.
    for handle, label in roster.items():
        if label is not None:
            owners[label]
            if not reasons.get(groups[handle]):
                owners[label].add(handle)
    oracle = independent_members(groups, edges, owners, guard=guard)
    paths = {}
    for reason, seeds in roots.items():
        guard()
        parents = dict.fromkeys(sorted(seeds))
        pending = deque(parents)
        while pending:
            node = pending.popleft()
            for child in sorted(children[node]):
                if child not in parents:
                    parents[child] = node
                    pending.append(child)
        paths[reason] = parents
    blocked = set().union(*paths.values())
    free = {h for h, f in groups.items() if f not in blocked}
    if free != set().union(*oracle.values()):
        raise ValueError("partition disagreement")
    guard()
    return free, paths


def compare(groups, links, roster, reasons, *, guard):
    """Only processing labels change. Return diagnostic sets and private paths."""
    edges = list(links)
    separate, paths = explain(groups, edges, roster, reasons, guard=guard)
    merged = {h: None if v is None else "joint" for h, v in roster.items()}
    joint, _ = explain(groups, edges, merged, reasons, guard=guard)
    if not separate <= joint:
        raise ValueError("lost member")
    boundary = set(paths.get("boundary", {}))
    for reason, witnesses in paths.items():
        if reason != "boundary":
            boundary.difference_update(witnesses)
    if joint - separate != {h for h, f in groups.items() if f in boundary}:
        raise ValueError("unexplained change")
    return separate, joint, paths
