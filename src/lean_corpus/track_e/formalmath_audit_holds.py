"""Cross-check a custody-local proposal before committing any sampling seed.

The independent roster comes from verified family, withdrawal and ancestry
receipts. The caller authenticates and refreshes both pins. No members,
edge details, outcomes or selections leave custody.
"""
from .formalmath_admission import digest, pin, require
from .formalmath_audit_paths import trace
from .formalmath_reference_audit import CHANNELS, proposal

MEMBER = {"family", "status", "ready", "control", "suspicious"}


def verify(frozen, graph, roster, candidates, outcomes, reference, *,
           roster_pin, freeze_pin, guard):
    """Require exact agreement on every member, hold, edge and targeted set."""
    guard()
    require(digest(frozen) == freeze_pin and digest(roster) == roster_pin,
            "audit commitments")
    inputs = frozen["inputs"]
    require(set(roster) == {"request", "policy", "epoch", "members"}
            and all(roster[k] == inputs[k] for k in ("request", "policy", "epoch"))
            and graph["complete"] is True and digest(graph) == inputs["coverage"],
            "audit scope")
    index = roster["members"]
    require(index.keys() == candidates.keys() == graph["statuses"].keys()
            == graph["preconditions"].keys() and outcomes.keys() == CHANNELS.keys()
            and all(s.keys() == index.keys() for s in outcomes.values()), "audit membership")
    partition, seeds, controls, suspicious = {}, set(), set(), set()
    signals = set(CHANNELS) - {"math_surface", "math_types"}
    for i, (h, item) in enumerate(index.items()):
        if i % 128 == 0:
            guard()
        require(item.keys() == MEMBER and item["status"] in ("active", "pending", "revoked")
                and all(type(item[k]) is bool for k in ("ready", "control", "suspicious"))
                and item["status"] == graph["statuses"][h]
                and item["ready"] is graph["preconditions"][h], "member gate")
        g = partition[h] = item["family"]
        if item["control"]:
            controls.add(g)
        if item["suspicious"]:
            suspicious.add(g)
        if item["status"] != "active" or not item["ready"]:
            seeds.add(h)
    require(controls == set(graph["controls"]) and suspicious == set(graph["suspicious"]),
            "omitted control")
    for name in signals:
        guard()
        for h, flags in outcomes[name].items():
            if True in flags:
                suspicious.add(partition[h])
    seeds.update(h for h, g in partition.items() if g in controls or g in suspicious)
    links, depths = trace(candidates, partition, seeds, guard=guard)
    supplied = {tuple(edge) for edge in graph["edges"]}
    require(len(supplied) == len(graph["edges"]) and supplied == links, "dependency edges")
    held = {partition[h] for h in depths}
    require(set(partition.values()) == graph["families"].keys(), "family coverage")
    rebuilt = {}
    for g, item in graph["families"].items():
        require(set(item) == {"members", "strata"} and pin(g)
                and all(partition.get(h) == g for h in item["members"]), "family boundary")
        rebuilt[g] = dict(item, passing=g not in held)
    expected = proposal(inputs, rebuilt, candidates, outcomes, reference,
                        controls=controls, suspicious=suspicious | (held - controls), guard=guard)
    guard()
    require(digest(expected) == freeze_pin == digest(frozen) and digest(roster) == roster_pin
            and digest(graph) == inputs["coverage"], "containment disagreement")
    return dict(members=len(index), families=len(rebuilt), edges=len(links),
                held_members=len(depths), held_families=len(held),
                max_depth=max(depths.values(), default=0))
