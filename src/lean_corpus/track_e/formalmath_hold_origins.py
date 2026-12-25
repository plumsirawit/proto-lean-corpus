"""Attribute producer restrictions on an already authenticated family graph.

This diagnostic reconstructs the graph available at each arrival. It never
interprets a downstream hold as a benchmark finding or issues a split.
"""
from collections import defaultdict, deque

from .formalmath_partitions import independent_members


def witnesses(universe, links, seeds, *, guard):
    """Trace the shortest directed path to each reached family."""
    guard()
    if not universe or not seeds <= universe:
        raise ValueError("invalid restriction universe")
    children = defaultdict(set)
    for parent, child in links:
        if parent not in universe or child not in universe or parent == child:
            raise ValueError("invalid family link")
        children[parent].add(child)
    path = dict.fromkeys(sorted(seeds))
    todo = deque(path)
    visits = 0
    while todo:
        if visits % 512 == 0:
            guard()
        parent = todo.popleft()
        visits += 1
        for child in sorted(children[parent]):
            if child not in path:
                path[child] = parent
                todo.append(child)
    guard()
    return path


def trace_input(universe, links, cohort, graph, *, guard):
    """Verify one complete producer mask, including external parents.

    The caller supplies only families known at this stage. Inside the
    cohort we distinguish a boundary with no other explanation from a
    prior restriction, an inactive status, and overlapping causes.
    """
    guard()
    outside = universe - cohort
    if not cohort or not cohort <= universe or set(graph["families"]) != cohort:
        raise ValueError("cohort mismatch")
    links = list(links)
    local, boundary = set(), set()
    for parent, child in links:
        if parent not in universe or child not in universe or parent == child:
            raise ValueError("out of scope")
        if child in cohort:
            if parent in outside:
                boundary.add(child)
            else:
                local.add((parent, child))
    if (sorted(boundary) != graph["boundary"]
            or sorted(map(list, local)) != graph["edges"]):
        raise ValueError("changed producer dependencies")
    inherited = set(graph["inherited"])
    inactive = {m["family"] for m in graph["members"].values()
                if m["status"] != "active"}
    seeds = dict(external=boundary, inherited=inherited, inactive=inactive)
    paths = {k: witnesses(cohort, local, v, guard=guard) for k, v in seeds.items()}
    held = set().union(*paths.values())
    direct = set().union(*seeds.values())
    if sorted(held) != graph["held"]:
        raise ValueError("producer holds differ")
    expected = set()
    for family, data in graph["families"].items():
        if not data["members"]:
            raise ValueError("empty family")
        for handle in data["members"]:
            m = graph["members"][handle]
            if (handle in expected or m["family"] != family
                    or m["ready"] is not (family not in held)
                    or m["control"] is not (family in direct)):
                raise ValueError("member state mismatch")
            expected.add(handle)
    if expected != graph["members"].keys():
        raise ValueError("incomplete family coverage")
    ids = {f: f for f in universe}
    eligible = independent_members(ids, links, {"input": cohort - inherited - inactive},
                                   guard=guard)["input"]
    if eligible != cohort - held:
        raise ValueError("independent closure mismatch")
    guard()
    return paths
