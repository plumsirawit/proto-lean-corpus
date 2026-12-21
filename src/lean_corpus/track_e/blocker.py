"""Construct distributive normal-form proofs for finite clutters and their blockers."""

from functools import reduce
from itertools import permutations, product
from operator import or_
from random import Random


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask ^= bit


def minimal(masks):
    result = []
    for x in sorted(masks):
        if not any(y & x == y for y in result):
            result.append(x)
    return tuple(result)


def blocker(edges):
    """All inclusion-minimal vertex sets meeting every edge."""
    support = reduce(or_, edges)
    return minimal(
        x
        for x in range(1, support + 1)
        if not x & ~support and all(x & edge for edge in edges)
    )


def canonical(edges):
    """Minimize over relabelings within incident edge-size classes."""
    groups = {}
    for b in bits(reduce(or_, edges)):
        color = tuple(sorted(x.bit_count() for x in edges if x & b))
        groups.setdefault(color, []).append(b)
    choices = [permutations(groups[c]) for c in sorted(groups)]
    return min(
        tuple(sorted(sum(1 << i for i, b in enumerate(order) if x & b) for x in edges))
        for parts in product(*choices)
        for order in [sum(parts, ())]
    )


def families(width, count, seed):
    """Reject dummies, singleton edges, disconnected supports, isomorphs and duals."""
    if width not in (5, 6) or not 1 <= count <= 4096:
        raise ValueError("budget")
    rng = Random(seed)
    seen = set()
    full = (1 << width) - 1
    pool = [x for x in range(full) if 2 <= x.bit_count() <= 4]
    for _ in range(80 * count):
        edges = minimal(rng.sample(pool, rng.randint(4, 14)))
        if not 4 <= len(edges) <= 10:
            continue
        reached = 1
        for _ in range(width):
            reached = reduce(or_, (x for x in edges if x & reached), reached)
        if reached != full:
            continue
        dual = blocker(edges)
        if not 4 <= len(dual) <= 10 or min(x.bit_count() for x in dual) < 2:
            continue
        key = min(canonical(edges), canonical(dual))
        if key not in seen:
            seen.add(key)
            yield key
            if len(seen) == count:
                return


def chain(xs, op):
    return reduce(lambda b, a: f"({a} {op} {b})", reversed(xs))


def pick(h, i, size):
    term = h + ".2" * i
    return term if i == size - 1 else term + ".1"


def inject(term, i, size):
    if i < size - 1:
        term = f"(Or.inl {term})"
    return "(Or.inr " * i + term + ")" * i


def split(term, xs, f):
    # The recursive right branch shadows the outer disjunction binder only.
    if len(xs) == 1:
        return f(xs[0], term)
    return f"(Or.elim {term} (fun z => {f(xs[0], 'z')}) (fun r => {split('r', xs[1:], f)}))"


def combine(xs):
    return reduce(lambda b, a: f"(And.intro {a} {b})", reversed(xs))


def construct(edges, name):
    """Derive the equivalence constructively by branching on an unmet clause."""
    clauses = tuple(sorted(blocker(edges), key=lambda x: (x.bit_count(), x)))
    vertices = list(bits(reduce(or_, edges)))
    labels = {b: f"p{i}" for i, b in enumerate(vertices)}

    def formula(rows, outer, inner):
        return chain(
            [chain([labels[b] for b in bits(row)], inner) for row in rows], outer
        )

    left = formula(edges, "∨", "∧")
    right = formula(clauses, "∧", "∨")
    header = f"theorem {name} ({' '.join(labels.values())} : Prop) : {left} ↔ {right}"

    def forward(edge, term):
        values = list(bits(edge))
        parts = []
        for clause in clauses:
            b = next(bits(edge & clause))
            row = list(bits(clause))
            parts.append(
                inject(pick(term, values.index(b), len(values)), row.index(b), len(row))
            )
        return combine(parts)

    def backward(known):
        for i, edge in enumerate(edges):
            if edge & known == edge:
                return inject(combine([f"h{b}" for b in bits(edge)]), i, len(edges))
        j = next(i for i, x in enumerate(clauses) if not x & known)

        def branch(b, term):
            return f"(let h{b} := {term}; {backward(known | b)})"

        return split(pick("a", j, len(clauses)), list(bits(clauses[j])), branch)

    proof = (
        f"Iff.intro (fun a => {split('a', edges, forward)}) (fun a => {backward(0)})"
    )
    return header, proof
