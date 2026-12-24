"""Bind compiled context separately from the direct proof and type uses.

The caller pins the graph and supplies reviewed, role-specific commitments.
These checks cannot grant use of an imported file as a training example.
"""
from .formalmath_admission import digest, pin, require


def compiled_context(root, edges, bindings, guard):
    """Traverse a root once, including local references. Reject cycles and gaps."""
    active, seen = set(), set()
    stack = [(root, False)]
    guard()
    while stack:
        name, leaving = stack.pop()
        if leaving:
            active.remove(name)
            seen.add(name)
            continue
        if name in seen:
            continue
        require(name not in active, "cyclic imports")
        require(name in edges and pin(bindings.get(name)), "unbound import")
        imports = edges[name]
        require(isinstance(imports, list) and all(isinstance(v, str) and v for v in imports),
                "malformed imports")
        active.add(name)
        stack.append((name, True))
        stack.extend((v, False) for v in imports)
    guard()
    return frozenset(seen), digest([[m, bindings[m], edges[m]] for m in sorted(seen)])


def support_receipt(declaration, root, context, proof, types, decisions, local):
    """Hold the affected declaration if a direct use lacks a positive decision."""
    modules, closure = context
    require(root in modules and pin(closure) and pin(local), "unbound context")
    uses, holds = [], []
    for role, refs in (("proof", proof), ("type", types)):
        require(isinstance(refs, list) and len(set(refs)) == len(refs), "reference set")
        for name in sorted(refs):
            require(name in modules, "unreachable reference")
            evidence = decisions.get((name, role))
            if evidence is None:
                holds.append([role, name])
            else:
                require(pin(evidence), "unbound decision")
                uses.append([role, name, evidence])
    return dict(holds=holds, evidence=digest([declaration, root, closure, local, uses, holds]))
