"""Offline syntax overlap diagnostics for the finite-container sample."""

from ..common import digest
from .bridge import STD_SAMPLE
from .logic import require


def implementation_patterns(items):
    """Count shared statement spellings across finite-container implementations.

    The caller supplies canonical Lean statement tokens after the theorem name.
    This heuristic ignores the ambient context. It cannot establish equivalence.
    """
    sets = {"TreeSet", "HashSet", "ExtTreeSet", "ExtHashSet"}
    maps = {"TreeMap", "HashMap"}
    groups = {}
    seen = set()
    for key, module, tokens in items:
        require(
            module in STD_SAMPLE
            and key not in seen
            and isinstance(tokens, list)
            and tokens
            and all(isinstance(t, str) and t for t in tokens),
            "invalid implementation pattern",
        )
        seen.add(key)
        container = module.split(".")[2]
        # Keep map operations separate from set operations even for identical
        # token lists. Do not rewrite substrings of unrelated identifiers.
        family = "set" if container in sets else "map"
        names = sets if container in sets else maps
        pattern = []
        for token in tokens:
            parts = token.split(".")
            if parts[0] in names:
                parts[0] = "$container"
            elif len(parts) >= 2 and parts[0] == "Std" and parts[1] in names:
                parts[1] = "$container"
            pattern.append(".".join(parts))
        groups.setdefault(digest([family, pattern]), []).append((key, module))
    shared = [g for g in groups.values() if len({m for _, m in g}) > 1]
    return dict(
        records=len(seen),
        patterns=len(groups),
        cross_implementation_patterns=len(shared),
        cross_implementation_records=sum(map(len, shared)),
        membership=digest(sorted((k, sorted(v)) for k, v in groups.items())),
        uses=[],
    )
