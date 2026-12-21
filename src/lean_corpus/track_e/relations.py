"""Offline diagnostic translation of four pinned relational propositions.

An edition-specific parser maps relation classes and transformations to
quantified predicates. Interpret equality of classes by extensional equality
of membership. No source macro expansion, student view or exposure grant.
"""

from itertools import product
import json
import re

from . import textbook, cold, internal
from .library import require
from ..common import file_hash, digest

FILES = {
    "special-properties": "c5de912ff92c9ae603c672c3f9d51a2e81f53201221e9bba0480cb471c51150b",
    "orders": "79593789022fef31c0609b9c94856e2aef5cd5e88e92864e782bb6e6e5f4bce4",
    "equivalence-relations": "d9531aa5cd774c12090fbd5c9fb289181e93cf7e9a96ecf7d4fd3fcdf5d250c7",
}
ANNOTATIONS = {
    ("orders", 104): "add",
    ("orders", 138): "remove",
    ("orders", 155): "ext",
    ("equivalence-relations", 42): "classes",
}


def parse(text):
    m = re.fullmatch(
        r"\\ollabel\{prop:([a-z]+)\} If \$R\$ is a (strict|partial) order on~\$A\$, "
        r"then \$R\^([+-]) = R \\(cup|setminus) \\Id\{A\}\$ is a (strict|partial) order\. "
        r"Moreover, if \$R\$ is a (strict )?linear order, then \$R\^\3\$ is a (strict )?linear order\.",
        text,
    )
    if m:
        label, src, op, action, dst, first, last = m.groups()
        require(
            label == src + "to" + dst
            and (src == "strict") == bool(first)
            and (dst == "strict") == bool(last),
            "order binding",
        )
        if (src, op, action, dst) == ("strict", "+", "cup", "partial"):
            return "add"
        if (src, op, action, dst) == ("partial", "-", "setminus", "strict"):
            return "remove"
    if (
        re.fullmatch(
            r"\\ollabel\{prop:extensionality-strictlinearorders\} If \$<\$ is a strict linear order "
            r"on \$A\$, then: \\\[ \(\\forall ([a-z]), ([a-z]) \\in A\)"
            r"\(\(\\forall ([a-z]) \\in A\)\(\3 < \1 \\liff \3 < \2\) \\lif \1 = \2\)\. \\\]",
            text,
        )
        and textbook.sha(text)
        == "1f80261c669263093d5f189bc502ce0c2356eb2b357df5a902548421f054f387"
    ):
        return "ext"
    if (
        re.fullmatch(
            r"If \$([A-Z]) \\subseteq A\^2\$ is an equivalence relation, then "
            r"\$\1([a-z])([a-z])\$ iff \$\\equivrep\{\2\}\{\1\} = \\equivrep\{\3\}\{\1\}\$\.",
            text,
        )
        and textbook.sha(text)
        == "80075fd78ad1e813f3c25dfb46697846c05bb63c4bf332dfbbff9f2573a15c0d"
    ):
        return "classes"
    raise ValueError("unrecognized relation")


def extract(folder):
    require(
        file_hash(folder / "LICENSE.md") == textbook.LICENSE
        and file_hash(folder / "README.md") == textbook.README,
        "notice",
    )
    rows = []
    for section, pin in FILES.items():
        f = folder / ("content_sets-functions-relations_relations_" + section + ".tex")
        require(file_hash(f) == pin, "section drift")
        for loc, txt in textbook.extract(f.read_text()):
            if loc["kind"] != "prop":
                continue
            template = parse(txt)
            require(ANNOTATIONS.get((section, loc["line"])) == template, "binding")
            rows.append(dict(section=section, location=loc, template=template))
    require(len(rows) == len(ANNOTATIONS), "coverage")
    return rows


def predicates(kind):
    """Return predicates independently so finite tests detect vacuity."""
    require(kind in ANNOTATIONS.values(), "kind")

    def atom(x, y, op):
        if op == "add":
            return f"(R {x} {y} ∨ {x} = {y})"
        if op == "remove":
            return f"(R {x} {y} ∧ {x} ≠ {y})"
        return f"R {x} {y}"

    def laws(mode, op=None):
        xy, yx, yz, xz, xx = [atom(*p, op) for p in ("xy", "yx", "yz", "xz", "xx")]
        refl = f"∀ x : A, {xx}"
        anti = f"∀ x y : A, {xy} → {yx} → x = y"
        if mode == "strict":
            refl = f"∀ x : A, ¬ {xx}"
            anti = f"∀ x y : A, {xy} → ¬ {yx}"
        elif mode == "classes":
            anti = f"∀ x y : A, {xy} → {yx}"
        trans = f"∀ x y z : A, {xy} → {yz} → {xz}"
        connected = f"∀ x y : A, x ≠ y → {xy} ∨ {yx}"
        return [refl, anti, trans, connected]

    if kind == "classes":
        return laws("classes")[:3] + ["∀ x y : A, R x y ↔ (∀ z : A, R x z ↔ R y z)"]
    if kind == "ext":
        return laws("strict") + ["∀ a b : A, (∀ x : A, R x a ↔ R x b) → a = b"]
    source, dest = ("strict", "partial") if kind == "add" else ("partial", "strict")
    return laws(source) + laws(dest, kind)


def header(kind):
    ps = predicates(kind)

    def both(parts):
        return " ∧ ".join("(" + s + ")" for s in parts)

    ctx = "{A : Type u} (R : A → A → Prop)"
    if kind in ("ext", "classes"):
        return (
            ctx
            + " "
            + " ".join(f"(h{i} : {s})" for i, s in enumerate(ps[:-1]))
            + " : "
            + ps[-1]
        )
    # Keep the general and total-order clauses in one proposition.
    return (
        ctx
        + " : "
        + f"(({both(ps[:3])}) → ({both(ps[4:7])})) ∧ (({both(ps[:4])}) → ({both(ps[4:])}))"
    )


def oracle(kind, n, mask):
    vertices = range(n)
    square = set(product(vertices, repeat=2))
    edges = {(i, j) for i, j in square if mask & (1 << (i * n + j))}
    diagonal = {(x, x) for x in vertices}

    def graph(g, mode):
        rev = {(j, i) for i, j in g}
        comp = {(i, k) for i, j in g for mid, k in g if j == mid}
        if mode == "classes":
            return [diagonal <= g, rev == g, comp <= g]
        strict = mode == "strict"
        return [
            not (diagonal & g) if strict else diagonal <= g,
            not (g & rev) if strict else (g & rev) <= diagonal,
            comp <= g,
            square <= diagonal | g | rev,
        ]

    if kind == "classes":
        rows = [{j for i, j in edges if i == x} for x in vertices]
        return graph(edges, "classes") + [
            edges == {(i, j) for i, j in square if rows[i] == rows[j]}
        ]
    if kind == "ext":
        cols = {frozenset(i for i, j in edges if j == x) for x in vertices}
        return graph(edges, "strict") + [len(cols) == n]
    if kind == "add":
        return graph(edges, "strict") + graph(edges | diagonal, "partial")
    require(kind == "remove", "kind")
    return graph(edges, "partial") + graph(edges - diagonal, "strict")


def query(kind):
    source = []
    expected = []
    for n in range(4):
        ps = [s.replace("A", f"Fin {n}") for s in predicates(kind)]
        body = ", ".join(f"decide ({s})" for s in ps)
        source.append(
            f"#eval (List.range {1 << (n * n)}).map fun m => let R : Fin {n} → Fin {n} → Prop := fun x y => m.testBit (x.val * {n} + y.val) = true; [{body}]"
        )
        expected.extend(oracle(kind, n, m) for m in range(1 << (n * n)))
    return "\n".join(source) + "\n", expected


def validate_finite(text, expected):
    decoder = json.JSONDecoder()
    chunks = []
    tail = text.strip()
    for n in range(4):
        group, length = decoder.raw_decode(tail)
        require(isinstance(group, list) and len(group) == 1 << (n * n), "domain size")
        chunks.extend(group)
        tail = tail[length:].strip()
    require(not tail and digest(chunks) == digest(expected), "finite mismatch")


def diagnostic(tools, binary, kind):
    require(file_hash(tools / "bin/lean") == textbook.PINS["lean_sha256"], "compiler")
    target = header(kind)
    source, expected = query(kind)
    text, cost = cold.run(tools, source, compact_stack=True)
    validate_finite(text, expected)
    receipt = dict(
        target=textbook.sha(target),
        semantic=digest(expected),
        finite=len(expected),
        query=textbook.sha(source),
        output=textbook.sha(text),
        cost=cost,
        attempts=[],
        paired=False,
        uses=[],
    )
    methods = ["grind"]
    if kind == "ext":
        # Instantiate the universally quantified row comparison at both endpoints.
        examples = [f"have inst{i} := same {v}" for i, v in enumerate(("l", "r"))]
        methods.append("\n  " + "\n  ".join(["intro l r same", *examples, "grind"]))
    for method in methods:
        pair = []
        for label in ("first", "fresh"):
            name = "te_" + receipt["target"][:16] + "_" + label
            program = (
                f"universe u\ntheorem {name} {target} := by"
                + (" " if method == "grind" else "")
                + method
            )
            try:
                result = internal.inspect(tools, program, name, native_binary=binary)
            except cold.CheckFailure as err:
                if err.status != 1 or "elaboration failed" not in str(err) or pair:
                    raise
                receipt["attempts"].append(
                    dict(
                        source=textbook.sha(program),
                        error=textbook.sha(str(err)),
                        cost=err.cost,
                    )
                )
                break
            receipt["attempts"].append(result)
            pair.append(result)
        if len(pair) == 2:
            require(internal.paired(*pair), "different signatures")
            receipt.update(
                paired=True,
                same_direct_refs=pair[0]["proof_refs"] == pair[1]["proof_refs"],
            )
            break
    return receipt
