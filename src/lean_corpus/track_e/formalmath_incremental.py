"""Check a candidate graph extension against the last verified family boundary.

The producer supplies authenticated original inventories and an unexpired
decision record. This check can only identify restrictions. It issues no
screening decisions and does not change the predecessor.
"""

from .formalmath_admission import digest, pin, require
from .formalmath_audit_lineage import audit_families
from .formalmath_audit_paths import trace
from .formalmath_descendants import containment


def extend_history(previous, decision, units, features, rows, provenance, references,
                   incoming, *, pending, expected, now, guard):
    """Preserve all historical holds, including paths through the new cohort."""
    guard()
    require(pin(expected) and digest(decision) == expected
            and decision["history"] == digest(previous), "unbound history")
    require(type(now) is int and type(decision["expires"]) is int
            and now < decision["expires"], "expired boundary")
    groups = previous["groups"]
    incoming = set(incoming)
    require(incoming and groups.keys().isdisjoint(incoming)
            and units.keys() == groups.keys() | incoming
            and set(pending) <= incoming, "increment coverage")
    active, held, stopped = (set(decision[k]) for k in ("active", "held", "stopped"))
    require(all(decision[k] == sorted(set(decision[k])) for k in ("active", "held", "stopped"))
            and active.isdisjoint(held | stopped) and held.isdisjoint(stopped)
            and active | held | stopped == set(groups.values()), "incomplete disposition")
    require(decision["groups"] == {h: g for h, g in groups.items() if g not in stopped}
            and previous["depth"].keys() <= groups.keys()
            and all(groups[h] not in active for h in previous["depth"]),
            "predecessor restriction")
    seeds = {h for h, g in groups.items() if g not in active} | set(pending)
    edges = list(provenance)
    affected, partition = audit_families(units, features, edges, rows, references,
                                         seeds, guard=guard)
    require((affected, partition) == containment(units, features, edges, rows, references,
                                                seeds, guard), "independent closure")
    require(all(partition[h] == g for h, g in groups.items()), "family drift")
    terms = {h: dict(name_hash=features[h]["qualified"], dependencies=refs)
             for h, refs in references.items()}
    links, depth = trace(terms, partition, seeds, guard=guard)
    require(depth.keys() == affected, "directed closure")
    old = set(groups.values())
    retained = {edge for edge in links if edge[0] in old and edge[1] in old}
    require(previous["links"] == sorted(map(list, retained))
            and all(x in active or y not in active for x, y in retained),
            "predecessor links")
    prior_impact = {h for h in affected - incoming if groups[h] in active}
    guard()
    require(digest(decision) == expected and digest(previous) == decision["history"],
            "history changed")
    return dict(groups=partition, links=sorted(map(list, links)), depth=depth), prior_impact
