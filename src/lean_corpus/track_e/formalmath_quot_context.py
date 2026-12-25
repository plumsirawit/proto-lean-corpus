"""Audit a Lean quotation-context difference without granting eligibility.

Both executions must have been authenticated by the caller. A positive
result only describes the difference. Strict replay remains a separate gate.
"""
from .formalmath_admission import canon, require
from .formalmath_reference_scope import _constants


def _parts(tree):
    parts = []
    while tree != []:
        require(type(tree) is list and len(tree) == 2, "name shape")
        tree, part = tree
        require((type(part) is str and part and "\0" not in part) or
                (type(part) is int and part >= 0), "name component")
        parts.append(part)
    return tuple(reversed(parts))


def _contexts(module, names):
    require(type(module) is tuple and module and
            all(type(x) is str and x and "." not in x for x in module), "module")
    require(type(names) is list and names, "no recorded contexts")
    result = {_parts(name) for name in names}
    require(len(result) == len(names) and all(
        n[:-2] == module and n[-1] == "_hygCtx" and type(n[-2]) is int
        for n in result), "invalid declaration contexts")
    return result


def _split(tree, contexts):
    parts = _parts(tree)
    found = [(parts[:i], ctx, parts[i + len(ctx):]) for ctx in contexts
             for i in range(2, len(parts) - len(ctx) + 1)
             if parts[i:i + len(ctx)] == ctx]
    require(len(found) == 1, "unbound or ambiguous generated name")
    prefix, context, suffix = found[0]
    require(prefix.count("_@") == 1 and prefix.count("_hygCtx") == 0 and
            len(suffix) >= 2 and suffix[0] == "_hyg" and
            all(type(n) is int for n in suffix[1:]), "hygiene markers")
    return prefix, context, suffix


def context_differences(left, right, source_module, named_module):
    """Count only isolated generated binder differences on aligned DAGs."""
    require(all(type(x) is list and len(x) == 6 and x[0] == "match"
                for x in (left, right)), "missing replay")
    require(canon(left[2]) == canon(right[2]), "level parameters")
    a = _contexts(source_module, left[5])
    b = _contexts(named_module, right[5])
    forward, reverse = {}, {}
    changed = 0
    for x, y in zip(left[3:5], right[3:5]):
        _constants(x)
        _constants(y)
        require(x[0] == y[0], "graph size")
        for u, v in zip(x[1], y[1], strict=True):
            require(u[0] != "fvar" and u[0] == v[0], "constructor")
            if canon(u) == canon(v):
                continue
            require(u[0] in ("lam", "forall", "let") and len(u) == len(v) == 5
                    and canon(u[2:]) == canon(v[2:]), "non-binder difference")
            pre, p, post = _split(u[1], a)
            other, q, rest = _split(v[1], b)
            require((pre, post) == (other, rest), "binder drift")
            require(forward.setdefault(p, q) == q and reverse.setdefault(q, p) == p,
                    "context alias")
            changed += 1
    return changed
