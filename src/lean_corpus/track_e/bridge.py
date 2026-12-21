"""Dual type keys for a single compiled declaration under a fixed environment.

This is candidate-side evidence only. Never compare keys across environments
without an explicit compatibility decision. No evaluation or protected input.
"""

import json
from pathlib import Path
import re

from ..common import digest, file_hash
from . import internal, structure
from .fixture import PINS, sha
from .logic import AXIOMS, require

ENCODER = Path(__file__).with_name("Tagged.lean.inc")
D2_TARGETS = "e5592d632718797527c857ccd94082d6c2b85200538f506c74c33672f2ddb927"
D2_STAMP = "bb59c183cdc9eddfd189a1b376b3550190104e4d4b992c55c818fc8f62a57fe7"


def pins():
    return dict(
        tools=PINS,
        local=internal.pins(),
        template=sha(structure.PROBE),
        bridge=file_hash(Path(__file__)),
        encoder=file_hash(ENCODER),
        targets=D2_TARGETS,
        release=D2_STAMP,
    )


def query(module, names):
    require(
        re.fullmatch(r"(?:Init|Batteries)\.Data(?:\.[A-Za-z][A-Za-z0-9_]*)+", module),
        "invalid module",
    )
    require(
        0 < len(names) <= 18
        and len(set(names)) == len(names)
        and all(re.fullmatch(r"[\w'?!]+(?:\.[\w'?!]+)*", x) for x in names),
        "invalid targets",
    )
    prelude = structure.PROBE.split("run_cmd do")[0].replace(
        "Batteries.Data.MOD", module
    )
    return (
        prelude
        + ENCODER.read_text()
        + """
run_cmd do
  let env ← getEnv
  for n in (TARGETS : List String) do
    let some (.thmInfo c) := env.find? n.toName | throwError "missing theorem"
    let some idx := env.getModuleIdxFor? c.name | throwError "no owner"
    let owner := env.header.moduleNames[idx.toNat]!
    let lvls := (List.range c.levelParams.length).map fun i => Level.param (.num .anonymous i)
    let t := c.type.instantiateLevelParams c.levelParams lvls
    if t.hasSorry || t.hasMVar || t.hasFVar || t.hasLooseBVars then throwError "invalid expression"
    let ax ← collectAxioms c.name
    let data := Json.mkObj [
      ("owner",toJson owner.toString), ("name",toJson c.name.toString),
      ("repr",toJson (reprStr (normalizeType t))), ("tagged",Json.arr #[toJson lvls.length, typ t]),
      ("axioms",toJson (ax.map (·.toString))), ("type_constants",toJson (t.getUsedConstants.map (·.toString))),
      ("proof_constants",toJson (c.value.getUsedConstants.map (·.toString)))]
    IO.println ("DUAL " ++ data.compress)
""".replace("TARGETS", json.dumps(names, ensure_ascii=False))
    )


def join(module, rows, output):
    pairs = []
    for line, x in zip(output.splitlines(), rows, strict=True):
        require(line.startswith("DUAL "), "unexpected diagnostics")
        y = json.loads(line[5:])
        tagged = y["tagged"]
        require(
            x["stable"]
            and x["compiled"]
            and not x["uses"]
            and y["owner"] == module
            and y["name"] == x["name"]
            and sorted(y["axioms"]) == x["axioms"]
            and set(x["axioms"]) <= set(AXIOMS)
            and sorted(y["type_constants"]) == x["refs"]
            and sorted(y["proof_constants"]) == x["proof"],
            "compiled mismatch",
        )
        require(
            type(tagged) is list
            and len(tagged) == 2
            and type(tagged[0]) is int
            and tagged[0] >= 0
            and isinstance(tagged[1], list)
            and tagged[1]
            and "…" not in y["repr"]
            and digest([tagged[0], y["repr"]]) == x["normalized"],
            "local key mismatch",
        )
        pairs.append(
            dict(key=x["key"], local=x["normalized"], tagged=digest(tagged), uses=[])
        )
    return pairs


def compare(pairs):
    require(
        len({p["key"] for p in pairs}) == len(pairs) and pairs, "duplicate or empty"
    )
    local = {p["local"] for p in pairs}
    tagged = {p["tagged"] for p in pairs}
    require(
        len(local) == len(tagged) == len({(p["local"], p["tagged"]) for p in pairs}),
        "partition changed",
    )
    return dict(
        spans=len(pairs),
        types=len(local),
        mapping=digest(sorted((p["key"], p["local"], p["tagged"]) for p in pairs)),
        uses=[],
    )
