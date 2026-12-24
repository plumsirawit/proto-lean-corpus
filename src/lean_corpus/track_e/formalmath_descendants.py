"""Conservative producer quarantine across frozen requests on one target.

Only candidate names and reviewed proof/type references are used here.
This cannot decide benchmark membership, replace withdrawal checks or
authorize a row. Recompute on every change of scope or signed disposition.
"""
from collections import defaultdict, deque

from .formalmath_admission import digest, pin, require
from .formalmath_families import closure
from .formalmath_goal_projection import project


def containment(units, features, provenance, rows, references, holds, guard):
    """Return held handles and identity components, never an eligible subset.

    Callers authenticate all inputs and supply *every* known held handle.
    references maps handles to the qualified-name digests of direct type
    and proof dependencies. References outside this inventory are still
    subject to the source and ancestry registries. An ordinary downstream
    use triggers a precautionary hold for review, not a leakage finding.
    """
    guard()
    require(set(units) == set(features) == set(references), "reference coverage")
    require(set(holds) <= units.keys(), "unknown hold")
    edges = list(provenance)
    owners, names = {}, {}
    actions = set()
    for i, (handle, unit) in enumerate(units.items()):
        if i % 256 == 0:
            guard()
        name = features[handle]["qualified"]
        names[name] = handle
        refs = references[handle]
        require(type(refs) is list and all(map(pin, refs))
                and len(set(refs)) == len(refs), "invalid references")
        for key in unit["ids"]:
            require(key in rows and key not in actions, "missing or duplicate row")
            actions.add(key)
            row = rows[key]
            require(row["pair_id"] == key, "row identity")
            for kind, value in (("declaration", row["declaration"]), ("family", row["family"]),
                                ("visible", row["visible_group"]),
                                ("context", digest(project(row["goals"]).suffix))):
                require(pin(value), "missing identity")
                other = owners.setdefault((kind, value), handle)
                if other != handle:
                    edges.append((other, handle))
    require(actions == rows.keys(), "extra rows")
    # Duplicate qualified names already join in closure. All their outgoing
    # references must still contribute, even when one alias has no children.
    groups = closure(dict(units=units), features, edges, guard)
    children = defaultdict(set)
    for handle, refs in references.items():
        for ref in refs:
            if ref in names:
                children[groups[names[ref]]].add(groups[handle])
    held = {groups[h] for h in holds}
    todo = deque(held)
    visits = 0
    while todo:
        if visits % 256 == 0:
            guard()
        visits += 1
        for child in children[todo.popleft()]:
            if child not in held:
                held.add(child)
                todo.append(child)
    guard()
    return {h for h, group in groups.items() if group in held}, groups
