"""Construct proofs by switching between two partitions of a bipartite incidence graph."""

from functools import reduce
from itertools import permutations
from random import Random


def transpose(rows, width):
    return tuple(
        sum(1 << i for i, row in enumerate(rows) if row >> j & 1) for j in range(width)
    )


def canonical(rows, width):
    """Quotient row and column relabelings, and duals for square matrices."""
    if not 2 <= len(rows) <= width <= 7 or any(not 0 < x < 1 << width for x in rows):
        raise ValueError("bad graph")

    def least(matrix):
        # Enumerate permutations of the shorter side. The other side sorts.
        return min(tuple(sorted(transpose(p, width))) for p in permutations(matrix))

    cols = least(rows)
    if width == len(rows):
        cols = min(cols, least(transpose(rows, width)))
    return transpose(cols, len(rows))


def graphs(height, width, count, seed):
    """Omit twins, leaves, isolated vertices and disconnected examples."""
    if not 3 <= height <= width <= 7 or not 1 <= count <= 10000:
        raise ValueError("budget")
    rnd = Random(seed)
    seen = set()
    for _ in range(200 * count):
        rows = tuple(rnd.sample(range(1, 1 << width), height))
        cols = transpose(rows, width)
        if len(set(cols)) < width or min(x.bit_count() for x in rows + cols) < 2:
            continue
        reached = rows[0]
        for row in range(height):
            reached = reduce(int.__or__, (x for x in rows if x & reached), reached)
        if reached != (1 << width) - 1:
            continue
        graph = canonical(rows, width)
        if graph not in seen:
            seen.add(graph)
            yield graph
            if len(seen) == count:
                break


def fold(xs, op):
    return reduce(lambda rest, x: f"({x} {op} {rest})", reversed(xs))


def inject(pos, size, term):
    if pos < size - 1:
        term = f"(Or.inl {term})"
    return "(Or.inr " * pos + term + ")" * pos


def split_on(var, branches):
    if len(branches) == 1:
        return branches[0]
    return f"(Or.elim {var} (fun {var} => {branches[0]}) (fun {var} => {split_on(var, branches[1:])}))"


def routing(rows):
    """Both directions dispatch a witness via its exact edge, with no search."""
    width = max(rows).bit_length()
    cols = transpose(rows, width)
    vs = [f"x{i}" for i in range(len(rows))]
    ws = [f"y{i}" for i in range(width)]

    def neighbors(row):
        return [j for j in range(width + len(rows)) if row >> j & 1]

    def side(matrix, a, b):
        return fold(
            [
                f"({x} ∧ {fold([b[j] for j in neighbors(row)], '∨')})"
                for row, x in zip(matrix, a)
            ],
            "∨",
        )

    def prove(matrix, other):
        branches = []
        for i, row in enumerate(matrix):
            links = []
            for j in neighbors(row):
                choices = neighbors(other[j])
                target = inject(choices.index(i), len(choices), "p")
                links.append(inject(j, len(other), f"(And.intro q {target})"))
            branches.append(f"(And.elim (fun p q => {split_on('q', links)}) h)")
        return "fun h => " + split_on("h", branches)

    h = (
        "theorem incidence ("
        + " ".join(vs + ws)
        + " : Prop) : "
        + side(rows, vs, ws)
        + " ↔ "
        + side(cols, ws, vs)
    )
    return h, f"Iff.intro ({prove(rows, cols)}) ({prove(cols, rows)})"


def budgets(rows):
    """Combine row lower bounds and column upper bounds via the same edge sum."""
    cols = transpose(rows, max(rows).bit_length())
    x = [f"x{i}" for i in range(len(rows))]
    y = [f"y{i}" for i in range(len(cols))]
    edges = {
        (i, j): f"z{i}_{j}"
        for i, row in enumerate(rows)
        for j in range(len(cols))
        if row >> j & 1
    }
    terms = [
        [
            fold([v for edge, v in edges.items() if edge[axis] == i], "+")
            for i in range(len(names))
        ]
        for axis, names in enumerate((x, y))
    ]

    def combine(prefix, n):
        return reduce(
            lambda rest, i: f"(Nat.add_le_add {prefix}{i} {rest})",
            reversed(range(n - 1)),
            prefix + str(n - 1),
        )

    h = "theorem incidence (" + " ".join([*x, *y, *edges.values()]) + " : Nat)"
    for i, v in enumerate(x):
        h += f" (a{i} : {v} ≤ {terms[0][i]})"
    for i, v in enumerate(y):
        h += f" (b{i} : {terms[1][i]} ≤ {v})"
    h += f" : {fold(x, '+')} ≤ {fold(y, '+')}"
    proof = f"""by
  have bridge : {fold(terms[0], "+")} = {fold(terms[1], "+")} := by ac_rfl
  have left := {combine("a", len(x))}
  rw [bridge] at left
  exact Nat.le_trans left {combine("b", len(y))}"""
    return h, proof
