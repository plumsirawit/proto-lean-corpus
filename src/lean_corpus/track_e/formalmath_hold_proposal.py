"""Custody-only conservative audit proposal. No disposition or grant of use.

The caller independently verifies complete channel coverage, chronology,
development exposure, source lineage and closure across requests. Pass
the resulting pinned family graph and per-member preconditions here.
Only the uniform audit population and targeted controls are determined.
"""
from collections import defaultdict, deque

from .formalmath_admission import digest, pin, require
from .formalmath_reference_audit import CHANNELS, proposal
from .formalmath_withdrawals import RANK


def prepare(inputs, graph, candidates, outcomes, reference, *, guard):
    """Propagate holds along parent -> child edges before freezing a draw.

    Precondition False includes unresolved links outside this request.
    Historical library signals alone do not impose an exclusion.
    """
    guard()
    require(set(graph) == {"families", "edges", "statuses", "preconditions", "controls",
                           "suspicious", "complete"} and graph["complete"] is True
            and digest(graph) == inputs["coverage"], "coverage commitment")
    families = graph["families"]
    states, ready = graph["statuses"], graph["preconditions"]
    require(states.keys() == ready.keys() == candidates.keys()
            and all(s in RANK for s in states.values())
            and all(type(value) is bool for value in ready.values()), "member evidence")
    require(outcomes.keys() == CHANNELS.keys() and all(
        stream.keys() == candidates.keys() for stream in outcomes.values()), "channel scope")
    controls, suspicious = set(graph["controls"]), set(graph["suspicious"])
    require((controls | suspicious) <= families.keys(), "unknown target")
    held = controls | suspicious
    children = defaultdict(set)
    for parent, child in graph["edges"]:
        require(parent in families and child in families, "unknown family edge")
        children[parent].add(child)
    population = {}
    for i, (family, entry) in enumerate(families.items()):
        if i % 128 == 0:
            guard()
        require(pin(family) and set(entry) == {"members", "strata"}, "family entry")
        for h in entry["members"]:
            require(h in candidates, "unknown member")
            if states[h] != "active" or not ready[h]:
                held.add(family)
            if any(any(outcomes[n][h]) for n in CHANNELS if n not in ("math_types", "math_surface")):
                held.add(family)
                suspicious.add(family)
        population[family] = dict(entry, passing=False)
    queue = deque(held)
    while queue:
        for child in children[queue.popleft()]:
            if child not in held:
                held.add(child)
                queue.append(child)
    for family in population:
        population[family]["passing"] = family not in held
    frozen = proposal(inputs, population, candidates, outcomes, reference,
                      controls=controls, suspicious=suspicious | (held - controls), guard=guard)
    guard()
    require(digest(graph) == inputs["coverage"], "graph drift")
    return frozen
