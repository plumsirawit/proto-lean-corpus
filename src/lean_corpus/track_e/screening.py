"""Offline synthetic rehearsal. No benchmark reader or admission authority.

The artificial grammar uses variables @0 through @9, decimal literals and
a finite alphabet. It cannot parse Lean. Production keys need the actual
pinned Lean frontend and an independent, authorized custodian.
"""

from collections import defaultdict
from dataclasses import dataclass
import re

from ..common import digest

ATOM = re.compile(r"(?:@[0-9]|[0-9]+|[A-Z]|[=+*<>])")


@dataclass(frozen=True)
class Fixture:
    surface: str
    expression: tuple
    provenance: str
    family: str

    def keys(self):
        # Ordered tokens are separate from the mock elaborator's tree.
        tokens = tuple(self.surface.split())
        if not tokens or not all(ATOM.fullmatch(t) for t in tokens):
            raise ValueError("synthetic tokens only")
        return digest(tokens), digest(tree(self.expression)), tokens


def tree(expr):
    if isinstance(expr, str) and ATOM.fullmatch(expr):
        return expr
    if (
        isinstance(expr, tuple)
        and len(expr) == 3
        and expr[0] in ("app", "forall", "implicit")
    ):
        return [expr[0], tree(expr[1]), tree(expr[2])]
    raise ValueError("synthetic expression required")


def grams(tokens):
    # Short statements fall back to unigrams. Never erase numeric literals.
    width = min(len(tokens), 2)
    return {tokens[i : i + width] for i in range(len(tokens) - width + 1)}


def rehearse(reserved, candidates):
    """Exact and near-match triage. Family holds apply across the request."""
    if not reserved or not candidates:
        raise ValueError("empty simulation")
    surfaces, structures, sources, families = set(), set(), set(), set()
    index = defaultdict(set)
    features = []
    for i, item in enumerate(reserved):
        surface, structure, tokens = item.keys()
        surfaces.add(surface)
        structures.add(structure)
        sources.add(item.provenance)
        families.add(item.family)
        features.append(grams(tokens))
        for g in features[-1]:
            index[g].add(i)
    decisions = {}
    for item in candidates:
        surface, structure, tokens = item.keys()
        if surface in surfaces or structure in structures or item.provenance in sources:
            decisions[item.family] = "exclude"
            continue
        if decisions.get(item.family) == "exclude":
            continue
        query = grams(tokens)
        hits = set().union(*(index[g] for g in query))
        near = any(
            5 * len(query & features[i]) >= 3 * len(query | features[i]) for i in hits
        )
        if near or item.family in families:
            decisions[item.family] = "review"
        else:
            decisions.setdefault(item.family, "no_signal")
    return dict(families=decisions, uses=[])


def sample(groups, seed, quota):
    """Reproducible random ranks within disjoint family strata after freeze."""
    if not seed or type(quota) is not int or quota <= 0 or not groups:
        raise ValueError("invalid sample plan")
    seen = set()
    selected = {}
    for label, names in sorted(groups.items()):
        if not names or len(set(names)) != len(names) or seen.intersection(names):
            raise ValueError("ambiguous family strata")
        seen.update(names)
        selected[label] = sorted(names, key=lambda x: digest([seed, label, x]))[:quota]
    return selected
