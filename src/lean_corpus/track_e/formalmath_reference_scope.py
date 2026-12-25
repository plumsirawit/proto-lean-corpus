"""Scope of a dependency in a frozen successful Lean replay, for audit only."""

import re


_CHILDREN = {
    "app": (1, 2), "lam": (2, 3), "forall": (2, 3),
    "let": (2, 3, 4), "proj": (3,), "mdata": (2,),
    "bvar": (), "fvar": (), "sort": (), "const": (), "nat": (), "str": (),
}


def _constants(graph):
    # The caller authenticates both proof encodings and checks the step chain.
    # Follow expression children only. Metadata names are not proof constants.
    root, nodes = graph
    if type(root) is not int or root < 0 or root != len(nodes) - 1:
        raise ValueError("invalid root")
    seen, stack, names = set(), [root], set()
    while stack:
        i = stack.pop()
        if i in seen:
            continue
        seen.add(i)
        row = nodes[i]
        if not row or row[0] not in _CHILDREN:
            raise ValueError("unsupported node")
        for j in _CHILDREN[row[0]]:
            if j >= len(row) or type(row[j]) is not int or not 0 <= row[j] < i:
                raise ValueError("invalid child")
            stack.append(row[j])
        if row[0] == "const":
            # Only unambiguous string components. Numeric or escaped names,
            # projections and indirect dependencies cannot establish a hit.
            name, parts = row[1], []
            while name != []:
                if not isinstance(name, list) or len(name) != 2:
                    raise ValueError("invalid name")
                name, part = name
                if type(part) is int and part >= 0:
                    parts.append(None)
                elif isinstance(part, str):
                    parts.append(part if re.fullmatch(r"[^\W\d][\w']*", part) else None)
                else:
                    raise ValueError("invalid component")
            if parts and None not in parts:
                names.add(".".join(reversed(parts)))
    if len(seen) != len(nodes):
        raise ValueError("unreachable proof data")
    return names


def reference_scope(original, replay, steps, references):
    """Classify enclosing proof references without assigning multi-step credit.

    A hit is a constant in both final proof terms. It does not demonstrate
    intent, causal necessity or leakage. Absence never clears a dependency.
    """
    if type(steps) is not int or steps < 1:
        raise ValueError("empty or invalid sequence")
    before, after = _constants(original), _constants(replay)
    if before != after:
        raise ValueError("replay constant mismatch")
    definite = "single_action" if steps == 1 else "sequence_only"
    return {ref: definite if ref in before else "unresolved" for ref in references}
