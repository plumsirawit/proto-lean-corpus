"""Diagnostic attribution of incoming family links to enclosing declarations.

The caller authenticates the projections, native observations and complete
graph. A proof reference does not imply use by a particular tactic.
"""

from collections import Counter, defaultdict

from .formalmath_hold_origins import witnesses


def attribute(names, projected, observed, incoming, external, *, guard):
    """Require exact declaration, dependency, family and boundary coverage.

    projected maps each declaration to (family, name, dependencies, pair IDs).
    observed supplies (name, proof references, statement references) in the
    same identifier space. Out-of-inventory references are still checked
    against the projection before filtering to local edges.
    """
    guard()
    if not projected or projected.keys() != observed.keys():
        raise ValueError("incomplete declaration evidence")
    weights, pairs = Counter(), set()
    reasons = defaultdict(set)
    for i, (key, (family, name, dependencies, ids)) in enumerate(projected.items()):
        if i % 128 == 0:
            guard()
        actual, proof, statement = observed[key]
        if actual != name or name not in names or names[name] != family:
            raise ValueError("declaration mismatch")
        if sorted(set(proof) | set(statement)) != dependencies:
            raise ValueError("dependency mismatch")
        if not ids or len(set(ids)) != len(ids) or not pairs.isdisjoint(ids):
            raise ValueError("invalid pair membership")
        pairs.update(ids)
        weights[family] += len(ids)
        for kind, refs in (("proof", proof), ("statement", statement)):
            for ref in refs:
                if ref in names and names[ref] != family:
                    reasons[names[ref], family].add(kind)
    families = set(weights)
    boundary = {(p, q) for p, q in reasons if p not in families}
    if (set(map(tuple, incoming)) != reasons.keys() or len(incoming) != len(reasons)
            or set(map(tuple, external)) != boundary or len(external) != len(boundary)):
        raise ValueError("edge mismatch")
    direct = {q for p, q in boundary}
    internal = reasons.keys() - boundary
    paths = witnesses(families, internal, direct, guard=guard)
    if paths.keys() != families:
        raise ValueError("unexplained family")
    guard()
    return weights, dict(reasons), paths
