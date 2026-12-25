"""Producer-side closure of verified cohorts before private screening.

Only the launcher may authenticate inputs. Keep the complete historical
graph private. No status, authority or screening result is issued here.
"""
from collections import defaultdict, deque

from .formalmath_admission import digest, pin, require
from .formalmath_audit_paths import trace
from .formalmath_withdrawals import RANK


def assemble(units, features, partition, history, states, strata, *, expected, guard):
    """Rebuild the waiting graph. Treat every stopped external parent as unresolved.

    Anchor the waiting partition to the independently checked larger graph.
    Hold the whole downstream cone even for paths that leave and reenter
    these cohorts. This is a temporary restriction, not a match label.
    """
    guard()
    require(pin(expected) and digest(history) == expected, "unbound global graph")
    groups = history["groups"]
    require(units and units.keys() == features.keys() == partition.keys() == strata.keys()
            and history["depth"].keys() <= groups.keys()
            and all(groups.get(h) == g for h, g in partition.items()), "partition mismatch")
    waiting = set(partition.values())
    external = {g for h, g in groups.items() if h not in units}
    require(external.isdisjoint(waiting) and all(map(pin, external)), "incomplete family")
    local, boundary = set(), set()
    for i, edge in enumerate(history["links"]):
        if i % 512 == 0:
            guard()
        parent, child = edge
        require(parent != child and all(g in external or g in waiting for g in edge),
                "invalid global edge")
        if child in waiting:
            if parent in external:
                boundary.add(child)
            else:
                local.add((parent, child))
    require(len(set(map(tuple, history["links"]))) == len(history["links"]), "repeated edge")
    levels, seen, members = {}, set(), defaultdict(list)
    axes = {"source", "topic", "length", "derivation"}
    for h, unit in units.items():
        keys = unit["ids"]
        require(keys and len(keys) == len(set(keys)) and seen.isdisjoint(keys)
                and all(k in states and states[k] in RANK for k in keys), "unknown action")
        seen.update(keys)
        levels[h] = max((states[k] for k in keys), key=RANK.get)
        members[partition[h]].append(h)
        require(strata[h].keys() == axes and all(labels and labels == sorted(set(labels))
                and all(map(pin, labels)) for labels in strata[h].values()), "stratum input")
    require(seen == states.keys(), "unassigned actions")
    known = {partition[h] for h in history["depth"] if h in units}
    seeds = boundary | known | {partition[h] for h, level in levels.items() if level != "active"}
    links, depths = trace(features, partition, {h for h, g in partition.items() if g in seeds},
                          guard=guard)
    require(links == local, "changed dependency projection")
    children = defaultdict(set)
    for parent, child in local:
        children[parent].add(child)
    held = set(seeds)
    queue = deque(seeds)
    while queue:
        for child in children[queue.popleft()] - held:
            held.add(child)
            queue.append(child)
    require(depths.keys() == {h for h, g in partition.items() if g in held}, "hold disagreement")
    families = {}
    for g, handles in members.items():
        labels = {k: sorted({v for h in handles for v in strata[h][k]}) for k in axes}
        families[g] = dict(members=sorted(handles), strata=labels)
    roster = {h: dict(family=g, status=levels[h], ready=g not in held,
                      control=g in seeds, suspicious=False) for h, g in partition.items()}
    guard()
    require(digest(history) == expected, "global graph drift")
    return dict(families=families, members=roster, edges=sorted(map(list, links)),
                boundary=sorted(boundary), inherited=sorted(known), held=sorted(held))
