"""Private project-path vs stdin diagnostics, only on reviewed proof spans."""

import json
import re

from ..common import digest
from . import cold
from .library import require, sha
from .logic import AXIOMS

# Use the compiler's declaration positions to distinguish the exact declaration
# from an imported name, generated sibling, or earlier namespace match.
PROBE = """
run_cmd do
  let env ← Lean.getEnv
  let some (.thmInfo c) := env.find? ``NAME | throwError "missing theorem"
  if (env.getModuleIdxFor? c.name).isSome then throwError "imported"
  let some loc ← Lean.findDeclarationRanges? c.name | throwError "missing range"
  let s := loc.selectionRange.pos
  let t := loc.range.endPos
  for e in [c.type, c.value] do
    if e.hasSorry || e.hasMVar || e.hasFVar || e.hasLooseBVars then
      throwError "open term"
  let ax ← Lean.collectAxioms c.name
  let rec strip (e : Lean.Expr) : Lean.Expr :=
    match e with
    | .mdata _ x => strip x
    | .forallE _ t b bi => .forallE .anonymous (strip t) (strip b) bi
    | .lam _ t b bi => .lam .anonymous (strip t) (strip b) bi
    | .app f x => .app (strip f) (strip x)
    | .letE _ t v b flag => .letE .anonymous (strip t) (strip v) (strip b) flag
    | .proj k i x => .proj k i (strip x)
    | other => other
  let params := (List.range c.levelParams.length).map fun i => Lean.Level.param (.num .anonymous i)
  let ty := strip (c.type.instantiateLevelParams c.levelParams params)
  let refs := fun (e : Lean.Expr) => Lean.toJson (e.getUsedConstants.map (·.toString))
  let out := Lean.Json.mkObj [
    ("module", Lean.toJson env.header.mainModule.toString),
    ("name", Lean.toJson c.name.toString),
    ("pos", Lean.toJson [s.line,s.column,t.line,t.column]),
    ("type", Lean.toJson (reprStr ty)),
    ("params", Lean.toJson params.length),
    ("type_refs", refs c.type), ("proof_refs", refs c.value),
    ("axioms", Lean.toJson (ax.map (·.toString)))]
  IO.println ("TE_SCOPE " ++ out.compress)
"""


def position(text):
    return [text.count("\n") + 1, len(text.rpartition("\n")[2])]


def evidence(text, module, name, pos):
    lines = [x for x in text.splitlines() if x.startswith("TE_SCOPE ")]
    require(len(lines) == 1, "expected one scope record")
    data = json.loads(lines[0][9:])
    full = data["name"]
    require(
        (full == name or full.endswith("." + name))
        and data["module"] == module
        and data["pos"] == pos,
        "wrong declaration",
    )
    require(
        data["type"]
        and "…" not in data["type"]
        and full not in data["type_refs"] + data["proof_refs"]
        and set(data["axioms"]) <= set(AXIOMS),
        "invalid theorem",
    )
    # Keep all names including generated auxiliaries. Differences need review.
    return dict(
        qualified=full,
        type_sha256=digest([data["params"], data["type"]]),
        axioms=sorted(data["axioms"]),
        type_refs=sorted(data["type_refs"]),
        proof_refs=sorted(data["proof_refs"]),
    )


def check(tools, libs, module, source, name, offset, *, stdin):
    require(
        re.fullmatch(r"[A-Za-z_][\w'?!]*(?:\.[A-Za-z_][\w'?!]*)*", name)
        and 0 <= offset < len(source)
        and source.startswith(name, offset)
        and "\0" not in source,
        "bad declaration",
    )
    pos = position(source[:offset]) + position(source)
    program = source + "\n" + PROBE.replace("NAME", name)
    mode = "_stdin" if stdin else module
    record = dict(source=sha(source), program=sha(program), module=mode, uses=[])
    try:
        text, cost = cold.run(
            tools, program, libs, compact_stack=True, project_module=module, stdin=stdin
        )
    except cold.CheckFailure as exc:
        if exc.status != 1 or "error:" not in str(exc):
            raise
        return dict(**record, cost=exc.cost, diagnostic=sha(str(exc)))
    return dict(
        **record, cost=cost, output=sha(text), evidence=evidence(text, mode, name, pos)
    )


def compare(first, second, original, fresh):
    if "evidence" not in first or "evidence" not in second:
        return "unresolved"
    a, b = first["evidence"], second["evidence"]
    require(
        first["module"] == second["module"]
        and first["source"] != second["source"]
        and original != fresh
        and a["qualified"].endswith(original)
        and a["qualified"].removesuffix(original) + fresh == b["qualified"],
        "namespace drift",
    )
    if any(a[k] != b[k] for k in ("type_sha256", "type_refs", "axioms")):
        return "signature_difference"
    if a["proof_refs"] != b["proof_refs"]:
        return "support_difference"
    return "matched"
