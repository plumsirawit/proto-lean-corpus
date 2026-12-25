"""Cross-check direct Lean support against authenticated expression graphs.

The driver supplies module bindings from the pinned environment. Local names
and projection-only references remain explicit. No rights or admission grants.
"""
from .formalmath_reference_scope import _constants
from .formalmath_reduction import require


def _name(tree):
    parts = []
    while tree != []:
        require(type(tree) is list and len(tree) == 2, "name")
        tree, part = tree
        require((type(part) is str and part and "\0" not in part)
                or (type(part) is int and part >= 0), "name component")
        parts.append(part)
    require(parts, "anonymous constant")
    return tuple(reversed(parts))


def direct_support(graph, bindings):
    """Require exact direct constant coverage and expose unbound projections."""
    _constants(graph)  # Validates DAG reachability and child edges.
    constants, projections = set(), set()
    for row in graph[1]:
        if row[0] == "const":
            require(len(row) == 3, "constant shape")
            constants.add(_name(row[1]))
        if row[0] == "proj":
            require(len(row) == 4 and type(row[2]) is int and row[2] >= 0,
                    "projection shape")
            projections.add(_name(row[1]))
    require(type(bindings) is list, "bindings")
    refs = {}
    for entry in bindings:
        require(type(entry) is list and len(entry) == 3, "binding")
        name, module, known = entry
        key = _name(name)
        require(known is True and key not in refs, "ambiguous or unknown constant")
        require(module is None or (type(module) is str and module and "\0" not in module),
                "module")
        refs[key] = module
    require(constants <= refs.keys() <= (constants | projections), "constant coverage")
    return refs, projections - refs.keys()


def compare_support(parts):
    """Merge consistent references without clearing cross-role projection holds.

    A projection unbound in one part remains unbound even if another part has
    a constant with the same name. Callers must treat any returned unbound
    projection as a hold; role-aware resolution is in formalmath_dependency.
    """
    modules, unbound = {}, set()
    for graph, bindings in parts:
        refs, projections = direct_support(graph, bindings)
        for key, module in refs.items():
            require(modules.setdefault(key, module) == module, "module drift")
        unbound.update(projections)
    return modules, unbound
