"""Diagnostic translation of typed function exercises. No TeX or arbitrary Lean."""

from itertools import product
from pathlib import Path
import re

from ..common import digest, file_hash
from . import cold, textbook
from .fixture import sha
from .logic import require, AXIOMS

EDITION = {
    "composition": "1733e9f6b7f1009f7d36cb47b3f11ec8cccc28ef173a379e4d69c3de352fcf28",
    "inverses": "9d406f3004039898ffc8e85e39c8af14f723839c2a77abb44af871d3d7bfa54d",
    "function-kinds": "4d30902b7c66720afabb8b079294106a685aefba0dc02ca10d9921bb554db0ac",
}
PROP = r"!!\{(injective|surjective)\}"
MAP = r"\$([a-z])\s*\\colon ([A-Z]) \\to ([A-Z])\$"
COMPOSE = re.compile(
    "Show that if "
    + MAP
    + " and "
    + MAP
    + " are both "
    + PROP
    + r", then \$\\comp\{([a-z])\}\{([a-z])\}\\colon ([A-Z]) \\to ([A-Z])\$ is "
    + PROP
    + r"\."
)
INVERSE = re.compile(
    "Show that if "
    + MAP
    + r" has a (left|right) inverse~\$([a-z])\$, then \$([a-z])\$~is "
    + PROP
    + r"\."
)


def parse(text):
    m = COMPOSE.fullmatch(text)
    if m:
        f, a, b, g, middle, c, p, left, right, start, end, result = m.groups()
        require(
            b == middle
            and (f, g, a, c) == (left, right, start, end)
            and p == result
            and f != g
            and len({a, b, c}) == 3,
            "composition binding",
        )
        return "composition", p
    m = INVERSE.fullmatch(text)
    if m:
        f, a, b, direction, g, subject, p = m.groups()
        require(
            f == subject
            and f != g
            and a != b
            and (direction, p) in {("left", "injective"), ("right", "surjective")},
            "inverse binding",
        )
        return direction, p
    raise ValueError("unsupported syntax")


def predicates(template):
    kind, property_name = template

    def prop(dom, cod, fn):
        if property_name == "injective":
            return f"∀ x y : {dom}, {fn('x')} = {fn('y')} → x = y"
        require(property_name == "surjective", "property")
        return f"∀ y : {cod}, ∃ x : {dom}, {fn('x')} = y"

    if kind == "composition":
        return [
            prop("A", "B", lambda x: "f " + x),
            prop("B", "C", lambda x: "g " + x),
            prop("A", "C", lambda x: "g (f " + x + ")"),
        ]
    require(kind in ("left", "right"), "direction")
    inv = "∀ x : A, g (f x) = x" if kind == "left" else "∀ y : B, f (g y) = y"
    return [inv, prop("A", "B", lambda x: "f " + x)]


def header(template):
    comp = template[0] == "composition"
    ctx = "{A : Type u} {B : Type v} " + ("{C : Type w} " if comp else "")
    ctx += "(f : A → B) " + ("(g : B → C)" if comp else "(g : B → A)")
    exprs = predicates(template)
    return (
        ctx
        + " "
        + " ".join(f"(h{i} : {e})" for i, e in enumerate(exprs[:-1]))
        + " : "
        + exprs[-1]
    )


def models(template):
    comp = template[0] == "composition"
    for a, b in product(range(3), repeat=2):
        for c in range(3) if comp else [a]:
            for f in product(range(b), repeat=a):
                for g in product(range(c), repeat=b):
                    yield a, b, c, f, g


def oracle(template, model):
    a, b, c, f, g = model
    kind, prop = template

    def test(xs, n):
        return (
            len(set(xs)) == len(xs) if prop == "injective" else set(xs) == set(range(n))
        )

    gf = tuple(g[i] for i in f)
    if kind == "composition":
        return [test(f, b), test(g, c), test(gf, c)]
    inverse = (
        gf == tuple(range(a))
        if kind == "left"
        else tuple(f[i] for i in g) == tuple(range(b))
    )
    return [inverse, test(f, b)]


def definition(name, vals, cod):
    if len(vals) == 0:
        body = "Fin.elim0 x"
    elif len(vals) == 1:
        body = str(vals[0])
    else:
        body = f"if x.val = 0 then {vals[0]} else {vals[1]}"
    return f"let {name} : Fin {len(vals)} → Fin {cod} := fun {'_x' if len(vals) == 1 else 'x'} => {body}; "


def check_query(template):
    query = []
    expected = []
    for model in models(template):
        a, b, c, f, g = model
        ctx = definition("f", f, b) + definition("g", g, c)
        rendered = [
            s.replace("A", f"Fin {a}").replace("B", f"Fin {b}").replace("C", f"Fin {c}")
            for s in predicates(template)
        ]
        query.append(
            "#eval "
            + ctx
            + "["
            + ", ".join("decide (" + s + ")" for s in rendered)
            + "]"
        )
        expected.append(
            "[" + ", ".join(str(x).lower() for x in oracle(template, model)) + "]"
        )
    return "\n".join(query) + "\n", "\n".join(expected) + "\n"


def preimage_chain(arity):
    """Construct successive witnesses backwards along a typed chain.

    Premises h0 through h(n-1) certify the maps in application order.
    Only the number of composable arrows is an input.
    """
    require(type(arity) is int and 1 <= arity <= 8, "unsupported chain")
    steps = ["intro w0"]
    for i in range(1, arity + 1):
        steps.append(f"obtain ⟨w{i}, hw{i}⟩ := h{arity - i} w{i - 1}")
    steps += [
        f"refine ⟨w{arity}, ?_⟩",
        "rw [" + ", ".join(f"hw{i}" for i in range(arity, 0, -1)) + "]",
    ]
    return "\n  " + "\n  ".join(steps)


def check(tools, template, meaning):
    query, expected = check_query(meaning)
    actual, _ = check_query(template)
    observed, cost = cold.run(tools, actual, compact_stack=True)
    require(actual == query and observed == expected, "finite meaning mismatch")
    target = header(template)
    receipt = dict(
        target=target,
        target_sha256=sha(target),
        finite_cases=len(observed.splitlines()),
        semantic_sha256=sha(observed),
        query_sha256=sha(actual),
        cost=cost,
        attempts=[],
        paired=False,
        uses=[],
    )
    methods = ["grind", "solve_by_elim", "grind +ext"]
    if template == ("composition", "surjective"):
        methods.append(preimage_chain(len(predicates(template)) - 1))
    for tactic in methods:
        results = []
        for suffix in ("original", "fresh"):
            name = "te_" + sha(target)[:16] + "_" + suffix
            program = f"universe u v w\ntheorem {name} {target} := by {tactic}\n#print axioms {name}\n"
            try:
                output, cost = cold.run(tools, program, compact_stack=True)
            except cold.CheckFailure as err:
                if err.status != 1 or "error:" not in str(err):
                    raise
                receipt["attempts"].append(
                    dict(
                        method=tactic,
                        source=sha(program),
                        diagnostic=sha(str(err)),
                        cost=err.cost,
                    )
                )
                if results:
                    raise ValueError("fresh failure") from err
                break
            ax = re.fullmatch(
                "'" + name + r"' depends on axioms: \[([^\]]+)\]\n", output
            )
            require(
                output == f"'{name}' does not depend on any axioms\n"
                or ax
                and set(ax[1].split(", ")) <= set(AXIOMS),
                "bad terminal output",
            )
            results.append(sorted(ax[1].split(", ")) if ax else [])
            receipt["attempts"].append(
                dict(
                    method=tactic,
                    source=sha(program),
                    output=sha(output),
                    axioms=results[-1],
                    cost=cost,
                )
            )
        if len(results) == 2:
            require(results[0] == results[1], "changed axioms")
            receipt["paired"] = True
            break
    return receipt


def pilot(folder, tools, annotations):
    require(
        file_hash(tools / "bin/lean") == textbook.PINS["lean_sha256"]
        and file_hash(folder / "LICENSE.md") == textbook.LICENSE
        and file_hash(folder / "README.md") == textbook.README,
        "pin drift",
    )
    documents = {}
    for section, checksum in EDITION.items():
        path = folder / (
            "content_sets-functions-relations_functions_" + section + ".tex"
        )
        require(file_hash(path) == checksum, "section drift")
        documents[section] = path.read_text()
    require(
        r"g(f(x))" in documents["composition"]
        and r"g(f(x))" in documents["inverses"]
        and r"f(g(y))" in documents["inverses"],
        "notation",
    )
    rows = []
    for section in ("composition", "inverses"):
        for loc, text in textbook.extract(documents[section]):
            row = dict(section=section, location=loc, uses=[])
            rows.append(row)
            if loc["kind"] != "prob":
                continue
            try:
                template = parse(text)
            except ValueError:
                continue
            reference = tuple(annotations[loc["raw_sha256"]])
            require(reference == template, "unreviewed meaning")
            row["assessment"] = check(tools, template, reference)
    require(len(annotations) == sum("assessment" in r for r in rows), "scope mismatch")
    return dict(
        schema="track-e/function-translation-v1",
        origin=textbook.ROOT + "content/sets-functions-relations/functions/",
        attribution="The Open Logic Text by The Open Logic Project",
        revision=textbook.REV,
        license="CC-BY-4.0",
        license_sha256=textbook.LICENSE,
        notice_sha256=textbook.README,
        license_url="https://creativecommons.org/licenses/by/4.0/",
        explicit_consent="not established",
        source_hashes=EDITION,
        modifications="Typed predicate translation and new symbolic attempts. Prose and diagrams omitted.",
        annotations=digest(annotations),
        parser=file_hash(Path(__file__)),
        runner=file_hash(Path(cold.__file__)),
        toolchain=textbook.PINS,
        teacher=None,
        rows=rows,
        exposure="unresolved",
        review="bounded diagnostic only, separate fidelity review pending",
        uses=[],
    )
