"""Propagate authenticated screening restrictions before any reader opens.

The caller verifies the response signature, audit, and prior boundary. A
nonempty impact requires stopping prior use before any further admission.
No new eligibility, permissions or reader versions are issued here.
"""
from collections import defaultdict, deque

from .formalmath_admission import digest, pin, require


def screen_impact(history, boundary, partition, dispositions, *, mandatory, extra,
                  paths_pin, boundary_pin, now, guard):
    """Recheck a complete family return against the expanded dependency graph."""
    guard()
    require(pin(paths_pin) and digest(history) == paths_pin
            and pin(boundary_pin) and digest(boundary) == boundary_pin, "unbound graph")
    require(type(now) is int and type(boundary["expires"]) is int
            and now < boundary["expires"], "expired predecessor")
    groups = history["groups"]
    active, held, stopped = (set(boundary[k]) for k in ("active", "held", "stopped"))
    incoming = set(partition.values())
    previous = active | held | stopped
    require(incoming and incoming.isdisjoint(previous) and active.isdisjoint(held | stopped)
            and held.isdisjoint(stopped) and all(map(pin, incoming | previous))
            and set(groups.values()) == previous | incoming, "family partition")
    require({h: f for h, f in groups.items() if f in incoming} == partition
            and {h: f for h, f in groups.items() if f in active | held} == boundary["groups"]
            and history["depth"].keys() <= groups.keys(), "member coverage")
    require(dispositions.keys() == incoming
            and set(dispositions.values()) <= {"continue", "pending"}, "incomplete screening")
    pending = {f for f, state in dispositions.items() if state == "pending"}
    known = {groups[h] for h in history["depth"]}
    extra = set(extra)
    require(extra <= incoming and (set(mandatory) | (known & incoming)) <= pending,
            "missing restriction")

    universe = incoming | previous
    children = defaultdict(set)
    for i, (parent, child) in enumerate(history["links"]):
        if i % 512 == 0:
            guard()
        require(parent != child and parent in universe and child in universe
                and child not in children[parent], "invalid dependency")
        children[parent].add(child)
    blocked = stopped | held | known | pending | extra
    queue = deque(blocked)
    while queue:
        for child in children[queue.popleft()] - blocked:
            blocked.add(child)
            queue.append(child)
    require(all(x not in blocked or y in blocked for x, y in history["links"]),
            "incomplete propagation")
    guard()
    require(digest(history) == paths_pin and digest(boundary) == boundary_pin, "graph drift")
    return blocked & incoming, blocked & active
