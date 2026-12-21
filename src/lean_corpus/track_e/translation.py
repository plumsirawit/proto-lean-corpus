"""Offline synthetic smoke test only. Fully parenthesized Boolean LaTeX.

Compare both *sides* against separately specified truth functions. A valid
but unrelated identity must not pass merely because both are tautologies.
"""

from itertools import product
import json
from pathlib import Path
import re
import sys

from ..common import digest, file_hash
from .cold import run
from .fixture import PINS, sha
from .logic import AXIOMS

# The private production pipeline would need independently reviewed source
# annotations. These bounded controls intentionally require no model or paper.
CASES = {
    "commute": (r"(p \land q) = (q \land p)", lambda p, q, r: p and q),
    "distribute": (
        r"(p \land (q \lor r)) = ((p \land q) \lor (p \land r))",
        lambda p, q, r: p and (q or r),
    ),
    "absorb": (r"(p \lor (p \land q)) = p", lambda p, q, r: p),
    "demorgan": (
        r"\neg (p \lor q) = (\neg p \land \neg q)",
        lambda p, q, r: not (p or q),
    ),
}
OPS = {r"\land": "&&", r"\lor": "||"}
VALUES = list(product([False, True], repeat=3))


def extract(text):
    m = re.fullmatch(
        r"\\begin\{lemma\}\\label\{([a-z]+)\}\$(.{1,200})\$\\end\{lemma\}", text
    )
    if not m or m[1] not in CASES:
        raise ValueError("outside synthetic fragment")
    return m[1], m[2]


def translate(expr):
    """Parse a data-only fragment. No TeX interpreter, evaluation or imports."""
    if len(expr) > 200:
        raise ValueError("length")
    tokens = re.findall(r"\\[a-z]+|\S", expr)[::-1]

    def pop():
        if not tokens:
            raise ValueError("unexpected end")
        return tokens.pop()

    def term():
        t = pop()
        if t in ("p", "q", "r"):
            return t
        if t == r"\neg":
            return "(!" + term() + ")"
        if t != "(":
            raise ValueError("unsupported atom")
        left = term()
        op = pop()
        if op not in OPS:
            raise ValueError("unknown operation")
        right = term()
        if pop() != ")":
            raise ValueError("unclosed expression")
        return f"({left} {OPS[op]} {right})"

    left = term()
    if pop() != "=":
        raise ValueError("expected equality")
    right = term()
    if tokens:
        raise ValueError("unexpected suffix")
    return left, right


def assess(tools, label, expr):
    left, right = translate(expr)
    expected = [CASES[label][1](*v) for v in VALUES]
    # Execute the actual rendered Lean terms on all valuations. The reference
    # functions do not share code with the translator.
    inputs = [" ".join(str(b).lower() for b in v) for v in VALUES]

    def binders(side):
        return " ".join(v if v in side else "_" + v for v in "pqr")

    query = "".join(
        f"#eval (fun ({binders(side)} : Bool) => {side}) {args}\n"
        for side in (left, right)
        for args in inputs
    )
    observed, cost = run(tools, query)
    truth = "".join(str(b).lower() + "\n" for b in expected)
    if not re.fullmatch(r"(?:(?:true|false)\n){16}", observed):
        raise ValueError("unexpected evaluator diagnostic")
    fidelity = observed == truth + truth
    header = f"(p q r : Bool) : {left} = {right}"
    frozen = sha(header)
    records = []
    for name in (label + "_fixture", label + "_fresh"):
        task = f"theorem {name} {header} := by cases p <;> cases q <;> cases r <;> rfl\n#print axioms {name}\n"
        output, usage = run(tools, task)
        prefix = f"'{name}' depends on axioms: "
        valid = output == f"'{name}' does not depend on any axioms\n"
        if output.startswith(prefix + "[") and output.endswith("]\n"):
            valid = set(output[len(prefix) + 1 : -2].split(", ")) <= set(AXIOMS)
        if not valid:
            raise ValueError("unexpected axiom or diagnostic")
        records.append(dict(source_sha256=sha(task), result=output, cost=usage))
    return dict(
        family=label,
        dependencies=["Init"],
        target_sha256=frozen,
        truth_digest=digest(expected),
        query_sha256=sha(query),
        observed_sha256=sha(observed),
        fidelity=fidelity,
        semantic_cost=cost,
        checked=records,
        uses=[],
    )


def smoke(tools):
    if file_hash(tools / "bin/lean") != PINS["lean_sha256"]:
        raise ValueError("toolchain drift")
    out = []
    for label, (expr, _) in CASES.items():
        source = r"\begin{lemma}\label{" + label + "}$" + expr + r"$\end{lemma}"
        rec = assess(tools, *extract(source))
        if not rec["fidelity"]:
            raise ValueError("render drift")
        out.append(dict(source_sha256=sha(source), **rec))
    # Deliberately substitute an equally provable identity into a synthetic
    # item only. The negative is never admitted to a production pipeline.
    negative = assess(tools, "commute", "p = p")
    if negative["fidelity"]:
        raise ValueError("false-positive meaning check")
    return dict(positive=out, negative=negative, uses=[])


if __name__ == "__main__":
    print(json.dumps(smoke(Path(sys.argv[1]))))
