"""Check the partition from frozen declaration groups through local tickets."""

from collections import defaultdict


def check_partition(frozen, components, actions, holds, tickets, blocked, *, digest):
    """Return ticketed actions only after accounting for every frozen member.

    The caller authenticates the inputs and checks each native proof. Closure
    may merge frozen groups. Any link outside this wave blocks the component.
    Tickets contain (component, declarations, actions) triples.
    """
    members = defaultdict(set)
    seen = set()
    for key, group in frozen.items():
        if (not group or group != sorted(set(group)) or key != digest(group)
                or seen.intersection(group) or not set(group) <= components.keys()):
            raise ValueError("invalid frozen partition")
        labels = {components[d] for d in group}
        if len(labels) != 1:
            raise ValueError("split frozen group")
        members[labels.pop()].update(group)
        seen.update(group)
    if not seen or seen != actions.keys() or not set(holds) <= seen:
        raise ValueError("declaration coverage")

    prohibited = {components[d] for d in holds}
    prohibited.update(label for d, label in components.items() if d not in seen)
    inventory = set()
    for ids in actions.values():
        if not ids or len(ids) != len(set(ids)) or inventory.intersection(ids):
            raise ValueError("action coverage")
        inventory.update(ids)

    released, ready = set(), set()
    for label, declarations, ids in tickets:
        if label in released or label in prohibited or label not in members:
            raise ValueError("duplicate, held or foreign family")
        if set(declarations) != members[label] or len(declarations) != len(members[label]):
            raise ValueError("partial family")
        expected = {k for d in members[label] for k in actions[d]}
        if len(ids) != len(expected) or set(ids) != expected:
            raise ValueError("partial or substituted actions")
        released.add(label)
        ready.update(expected)
    if released.intersection(blocked) or released.union(blocked) != members.keys():
        raise ValueError("terminal coverage")
    return frozenset(ready)
