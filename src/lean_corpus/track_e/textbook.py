"""A quarantined finite-fragment pilot on two pinned Open Logic Text sections.

Parse inert LaTeX, with no subprocess or macro evaluation of document text.
Coordinate and token choices are specific to this edition. No student output.
"""

from pathlib import Path
import re
from . import cold
from .fixture import PINS, sha
from .logic import AXIOMS, require
from ..common import file_hash, digest, read_json

REV = "0c87d6b912a97f6d74dff9e9425ff52f7fa39bbb"
ROOT = "https://github.com/OpenLogicProject/OpenLogic/blob/" + REV + "/"
BASE = "content/sets-functions-relations/sets/"
SECTIONS = {
    "unions-and-intersections": "72bf8d792eb2a9cdce4b0205e9c8733311e5c38377c0f6de71a4dbcfe2b76e04",
    "proofs-about-sets": "d98dde4cc6cc8f4fe016fc5fbc6271bee899541f371da3877a644ed6b4b55652",
}
LICENSE = "bb5e0179a1e9bdb55634a4303784cf73c297a1dcee27b92cd546bf398075531c"
README = "5caf9c104fd864181be05951028041799aaaa9f3dd52321b678b944d1be60176"
BLOCK = re.compile(r"\\begin\{(prop|prob)\}(.*?)\\end\{\1\}", re.S)
# Private annotations bind the premise and both sides separately in
# FF, FT, TF, TT order. A prefix traversal also detects dropping structure
# while preserving truth values, e.g. collapsing a law to reflexivity.
REVIEW = "4fd107df2361adaf9190c40ff252aa2a6ce9b97ed5e284cc5b2a34a209c4035c"
OPS = {r"\cap": "∧", r"\cup": "∨"}


def extract(text):
    for m in BLOCK.finditer(text):
        yield (
            dict(
                line=text.count("\n", 0, m.start()) + 1,
                start=len(text[: m.start()].encode()),
                end=len(text[: m.end()].encode()),
                raw_sha256=sha(m[0]),
                kind=m[1],
            ),
            " ".join(m[2].split()),
        )


def parse(kind, text):
    """Return variables in printed order, subset premise flag, and an equality AST."""
    if len(text) > 600:
        raise ValueError("size")
    if kind == "prop":
        m = re.fullmatch(
            r"\[[A-Za-z ]+\] For all sets \$([A-Z])\$, \$([A-Z])\$, \\\[ (.+?) \\\]",
            text,
        )
        if not m:
            raise ValueError("unsupported proposition")
        a, b, eq = m.groups()
        conditional = False
    elif kind == "prob":
        m = re.fullmatch(
            r"Prove(?: rigorously)? that if \$([A-Z]) \\subseteq ([A-Z])\$, then \$([^$]+)\$\.",
            text,
        )
        if m:
            a, b, eq = m.groups()
            conditional = True
        else:
            m = re.fullmatch(
                r"Prove in detail that \$([^$]+)\$\. Then give a shortened, compressed proof\. \(Hint: .+\)",
                text,
            )
            if not m:
                raise ValueError("unsupported exercise")
            eq = m[1]
            names = list(dict.fromkeys(re.findall("[A-Z]", eq)))
            require(len(names) == 2, "variable count")
            a, b = names
            conditional = False
    else:
        raise ValueError("environment")
    require(a != b, "duplicate variables")
    tokens = re.findall(r"\\[a-zA-Z]+|\S", eq)[::-1]

    def pop():
        require(bool(tokens), "truncated expression")
        return tokens.pop()

    def atom():
        t = pop()
        if t in (a, b):
            return t
        require(t == "(", "unknown atom")
        v = term()
        require(pop() == ")", "parentheses")
        return v

    def term():
        lhs = atom()
        if tokens and tokens[-1] in OPS:
            return (OPS[pop()], lhs, atom())
        return lhs

    left = term()
    require(pop() == "=", "relation")
    right = term()
    require(not tokens, "suffix")
    return a, b, conditional, left, right


def render(node):
    if isinstance(node, str):
        require(re.fullmatch("[A-Z]", node), "name")
        return node + " x"
    op, lhs, rhs = node
    require(op in OPS.values(), "connective")
    return f"({render(lhs)} {op} {render(rhs)})"


def program(parsed):
    a, b, conditional, lhs, rhs = parsed
    left, right = map(render, (lhs, rhs))
    premise = f"{a} x → {b} x" if conditional else "True"
    cond = f" (h : ∀ x, {premise})" if conditional else ""
    header = f"{{α : Type u}} ({a} {b} : α → Prop){cond} : (fun x => {left}) = (fun x => {right})"
    proof = (
        "by\n  funext x\n  apply propext\n"
        + ("  specialize h x\n" if conditional else "")
        + "  grind"
    )
    checks = []
    for side in (premise, left, right):
        for av, bv in (
            ("False", "False"),
            ("False", "True"),
            ("True", "False"),
            ("True", "True"),
        ):
            # Evaluate the same Lean subexpressions using decidable membership
            # predicates on a singleton, never just their overall equivalence.
            item = side.replace(a + " x", av).replace(b + " x", bv)
            checks.append("#eval decide (" + item + ")")
    return header, proof, "\n".join(checks) + "\n"


def semantic(output, expected):
    require(re.fullmatch(r"(?:(?:false|true)\n){12}", output), "diagnostic")
    return "".join("1" if x == "true" else "0" for x in output.splitlines()) == "".join(
        expected
    )


def verify(tools, parsed, expected, handle):
    header, proof, query = program(parsed)
    target_sha256 = sha(header)
    observed, cost = cold.run(tools, query)
    result = dict(
        target_sha256=target_sha256,
        header=header,
        truth_query=sha(query),
        observed=sha(observed),
        reference=digest(expected),
        semantic_cost=cost,
        finite_fragment_match=semantic(observed, expected),
        proof_checks=[],
        uses=[],
    )
    require(result["finite_fragment_match"], "semantic mismatch")
    for suffix in ("original", "fresh"):
        name = "olp_" + handle + "_" + suffix
        source = (
            f"universe u\ntheorem {name} {header} := {proof}\n#print axioms {name}\n"
        )
        response, usage = cold.run(tools, source)
        clean = response == f"'{name}' does not depend on any axioms\n"
        m = re.fullmatch(
            "'" + re.escape(name) + r"' depends on axioms: \[([^\]]+)\]\n", response
        )
        require(clean or (m and set(m[1].split(", ")) <= set(AXIOMS)), "bad replay")
        result["proof_checks"].append(
            dict(
                name=name,
                source_sha256=sha(source),
                output_sha256=sha(response),
                axioms=[] if clean else sorted(m[1].split(", ")),
                cost=usage,
            )
        )
    require(
        result["proof_checks"][0]["axioms"] == result["proof_checks"][1]["axioms"],
        "axiom drift",
    )
    result.update(
        proof=proof,
        dependencies=["Init"],
        method="deterministic extensionality and Lean grind",
    )
    return result


def shape(parsed):
    a, b, conditional, left, right = parsed

    def visit(node):
        if isinstance(node, str):
            return node
        op, lhs, rhs = node
        return op + visit(lhs) + visit(rhs)

    return ("→" + a + b if conditional else "") + "=" + visit(left) + visit(right)


def pilot(tools: Path, folder: Path):
    reference = read_json(folder / "reference.json")
    require(digest(reference) == REVIEW, "changed annotations")
    require(file_hash(tools / "bin/lean") == PINS["lean_sha256"], "tool drift")
    require(
        file_hash(folder / "LICENSE.md") == LICENSE
        and file_hash(folder / "README.md") == README,
        "rights drift",
    )
    inventory = []
    for section, expected in SECTIONS.items():
        path = BASE + section + ".tex"
        f = folder / path.replace("/", "_")
        require(file_hash(f) == expected, "changed edition")
        for row, text in extract(f.read_bytes().decode()):
            row.update(origin=ROOT + path, file_sha256=expected, uses=[])
            inventory.append(row)
            try:
                parsed = parse(row["kind"], text)
            except ValueError as err:
                row.update(status="unsupported", reason=str(err))
                continue
            key = section + "#" + str(row["line"])
            require(
                key in reference and shape(parsed) == reference[key]["tree"],
                "unreviewed meaning",
            )
            row.update(
                status="private_check",
                result=verify(
                    tools, parsed, reference[key]["truth"], row["raw_sha256"][:16]
                ),
            )
    require(
        len(inventory) == 6 and sum("result" in r for r in inventory) == len(reference),
        "coverage",
    )
    return dict(
        schema="track-e/textbook-pilot-v1",
        attribution="The Open Logic Text by The Open Logic Project",
        attribution_url="https://openlogicproject.org/people/",
        revision=REV,
        review=REVIEW,
        authorization="private research only, no production use",
        license="CC-BY-4.0",
        license_url="https://creativecommons.org/licenses/by/4.0/",
        license_sha256=LICENSE,
        notice=ROOT + "README.md",
        notice_sha256=README,
        ai_consent="not established",
        modification="Selected set identities translated to predicates over a common type. New deterministic proofs. Exercise presentation and compression instructions omitted. No source proof translation.",
        tooling=dict(
            lean=PINS,
            parser=file_hash(Path(__file__)),
            runner=file_hash(Path(cold.__file__)),
        ),
        teacher=None,
        semantics="finite membership check, no independent expert review",
        exposure="unresolved",
        uses=[],
        inventory=inventory,
    )
