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
MATHLIB_SAMPLE = frozenset(
    {
        "Mathlib.Algebra.Field.Basic",
        "Mathlib.Algebra.Order.Field.Basic",
        "Mathlib.Data.Nat.GCD.Basic",
        "Mathlib.Data.Finset.Card",
        "Mathlib.Data.Fintype.Card",
        "Mathlib.LinearAlgebra.AffineSpace.AffineMap",
        "Mathlib.LinearAlgebra.AffineSpace.AffineEquiv",
        "Mathlib.LinearAlgebra.AffineSpace.Midpoint",
        "Mathlib.LinearAlgebra.AffineSpace.Ordered",
    }
)
STD_SAMPLE = frozenset(
    f"Std.Data.{name}.Lemmas"
    for name in ("TreeSet", "HashSet", "ExtTreeSet", "ExtHashSet", "TreeMap", "HashMap")
)


STD_LONG = frozenset(
    {
        "Std.Data.Internal.List.Associative",
        "Std.Data.DHashMap.RawLemmas",
        "Std.Data.DTreeMap.Raw.Lemmas",
        "Std.Data.DTreeMap.Internal.WF.Lemmas",
        "Std.Data.DHashMap.Internal.RawLemmas",
        "Std.Data.DHashMap.Internal.WF",
        "Std.Data.DTreeMap.Internal.Model",
        "Std.Data.DTreeMap.Internal.Zipper",
    }
)
# Lean distribution source modules passing both first-round local probes.
DISTRIBUTION_SAMPLE = frozenset(
    {
        "Init.Data.Array.Bootstrap",
        "Init.Data.Array.Monadic",
        "Init.Data.BitVec.Bootstrap",
        "Init.Data.Dyadic.Inv",
        "Init.Data.Erased",
        "Init.Data.Int.Kernel",
        "Init.Data.List.Lex",
        "Init.Data.Nat.Power2.Lemmas",
        "Init.Data.Nat.Simproc",
        "Init.Data.Option.Array",
        "Init.Data.Order.MinMaxOn",
        "Init.Data.Range.Lemmas",
        "Init.Data.Range.Polymorphic.NatLemmas",
        "Init.Data.Range.Polymorphic.UInt",
        "Init.Data.Rat.Lemmas",
        "Init.Data.Slice.List.Lemmas",
        "Init.Data.String.Lemmas.FindPos",
        "Init.Data.String.Lemmas.Intercalate",
        "Init.Data.String.Lemmas.IsEmpty",
        "Init.Data.String.Lemmas.Iterate",
        "Init.Data.String.Lemmas.Pattern.Find.String",
        "Init.Data.String.Lemmas.Pattern.Memcmp",
        "Init.Data.String.Lemmas.Slice",
        "Init.Data.String.Lemmas.SliceOrder",
        "Init.Data.UInt.Lemmas",
        "Init.Data.Vector.MapIdx",
        "Init.Data.Vector.Monadic",
        "Init.Grind.Ring.CommSemiringAdapter",
        "Init.Grind.Ring.Envelope",
        "Init.Grind.Ring.Field",
        "Init.Grind.Ring.Kronecker",
        "Init.Grind.Ring.Packed",
        "Std.Data.DHashMap.Internal.AssocList.Lemmas",
        "Std.Data.DHashMap.Internal.Raw",
        "Std.Data.DHashMap.Internal.RawLemmas",
        "Std.Data.DHashMap.Internal.WF",
        "Std.Data.DHashMap.IteratorLemmas",
        "Std.Data.DHashMap.Lemmas",
        "Std.Data.DTreeMap.Internal.Model",
        "Std.Data.DTreeMap.Internal.Zipper",
        "Std.Data.DTreeMap.Raw.Iterator",
        "Std.Data.ExtDHashMap.Basic",
        "Std.Data.ExtDTreeMap.Basic",
        "Std.Data.ExtHashMap.Lemmas",
        "Std.Data.ExtHashSet.Lemmas",
        "Std.Data.ExtTreeMap.Lemmas",
        "Std.Data.ExtTreeSet.Lemmas",
        "Std.Data.HashMap.RawLemmas",
        "Std.Data.HashSet.Lemmas",
        "Std.Data.HashSet.RawLemmas",
        "Std.Data.Iterators.Lemmas.Producers.Slice",
        "Std.Data.String.ToInt",
        "Std.Data.TreeSet.Raw.Lemmas",
    }
)
# Modules with stable replay and syntax receipts in the 0c200c9 domain pilot.
MATHLIB_DOMAINS = frozenset(
    {
        "Mathlib.Algebra.Group.Basic",
        "Mathlib.Algebra.Group.End",
        "Mathlib.Algebra.Module.Equiv.Basic",
        "Mathlib.Algebra.Module.Equiv.Defs",
        "Mathlib.Algebra.Module.LinearMap.Defs",
        "Mathlib.Algebra.Module.LinearMap.End",
        "Mathlib.Algebra.Module.Submodule.Ker",
        "Mathlib.Algebra.Module.Submodule.Lattice",
        "Mathlib.Algebra.Module.Submodule.Map",
        "Mathlib.Algebra.Module.Submodule.Pointwise",
        "Mathlib.Algebra.Module.Submodule.Range",
        "Mathlib.Algebra.Module.Submodule.RestrictScalars",
        "Mathlib.Algebra.Ring.Defs",
        "Mathlib.Algebra.Ring.Divisibility.Basic",
        "Mathlib.Algebra.Ring.Equiv",
        "Mathlib.Algebra.Ring.Hom.Defs",
        "Mathlib.Algebra.Ring.Semiconj",
        "Mathlib.Algebra.Ring.Subring.Basic",
        "Mathlib.Algebra.Ring.Subsemiring.Basic",
        "Mathlib.Data.Finset.Basic",
        "Mathlib.Data.Finset.BooleanAlgebra",
        "Mathlib.Data.Finset.Disjoint",
        "Mathlib.Data.Finset.Image",
        "Mathlib.Data.Finset.Insert",
        "Mathlib.Data.Finset.Lattice.Basic",
        "Mathlib.Data.Finset.Lattice.Fold",
        "Mathlib.Data.Finset.Max",
        "Mathlib.Data.Finset.Prod",
        "Mathlib.Data.Finset.SDiff",
        "Mathlib.Data.Fintype.EquivFin",
        "Mathlib.Data.Fintype.Sets",
        "Mathlib.Data.Int.Cast.Lemmas",
        "Mathlib.Data.Int.GCD",
        "Mathlib.Data.List.Basic",
        "Mathlib.Data.List.Chain",
        "Mathlib.Data.List.Dedup",
        "Mathlib.Data.List.Infix",
        "Mathlib.Data.List.Lattice",
        "Mathlib.Data.List.MinMax",
        "Mathlib.Data.List.Nodup",
        "Mathlib.Data.List.Rotate",
        "Mathlib.Data.List.Sort",
        "Mathlib.Data.List.Sublists",
        "Mathlib.Data.Multiset.AddSub",
        "Mathlib.Data.Multiset.Bind",
        "Mathlib.Data.Multiset.Count",
        "Mathlib.Data.Multiset.Defs",
        "Mathlib.Data.Multiset.Filter",
        "Mathlib.Data.Multiset.FinsetOps",
        "Mathlib.Data.Multiset.MapFold",
        "Mathlib.Data.Multiset.Powerset",
        "Mathlib.Data.Multiset.UnionInter",
        "Mathlib.Data.Multiset.ZeroCons",
        "Mathlib.Data.Nat.BinaryRec",
        "Mathlib.Data.Nat.Bits",
        "Mathlib.Data.Nat.Cast.Defs",
        "Mathlib.Data.Nat.Cast.Order.Basic",
        "Mathlib.Data.Nat.Choose.Basic",
        "Mathlib.Data.Nat.ModEq",
        "Mathlib.Data.Nat.Pairing",
        "Mathlib.Data.Set.Card",
        "Mathlib.Data.Set.Function",
        "Mathlib.Data.Set.Image",
        "Mathlib.Data.Set.Insert",
        "Mathlib.Data.Set.Lattice.Bounded",
        "Mathlib.Data.Set.Lattice.Image",
        "Mathlib.Data.Set.Lattice.Indexed",
        "Mathlib.Data.Set.NAry",
        "Mathlib.Data.Set.Pairwise.Basic",
        "Mathlib.Data.Set.Prod",
        "Mathlib.GroupTheory.GroupAction.Hom",
        "Mathlib.GroupTheory.GroupAction.SubMulAction",
        "Mathlib.LinearAlgebra.AffineSpace.Slope",
        "Mathlib.LinearAlgebra.BilinearMap",
        "Mathlib.LinearAlgebra.Pi",
        "Mathlib.LinearAlgebra.Prod",
        "Mathlib.LinearAlgebra.Span.Basic",
        "Mathlib.LinearAlgebra.Span.Defs",
        "Mathlib.Logic.Function.Basic",
        "Mathlib.Logic.Function.Const",
        "Mathlib.Logic.Function.Iterate",
        "Mathlib.Order.CompleteLattice.Basic",
        "Mathlib.Order.Filter.Basic",
        "Mathlib.Order.Filter.Map",
        "Mathlib.Order.Filter.Prod",
        "Mathlib.Order.Heyting.Basic",
        "Mathlib.Order.Interval.Finset.Basic",
        "Mathlib.Order.Interval.Set.LinearOrder",
        "Mathlib.Order.SuccPred.Basic",
        "Mathlib.Order.SymmDiff",
    }
)
COMPILED_MODULES = (
    MATHLIB_SAMPLE | STD_SAMPLE | STD_LONG | DISTRIBUTION_SAMPLE | MATHLIB_DOMAINS
)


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
        module in COMPILED_MODULES
        or re.fullmatch(
            r"(?:Init|Batteries)\.Data(?:\.[A-Za-z][A-Za-z0-9_]*)+", module
        ),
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


def corroborate(module, rows, output):
    """Compare local pairs with their compiled owners, retaining disagreements."""
    require(module in COMPILED_MODULES and rows, "outside sample")
    path = module.replace(".", "/") + ".lean"
    if module in STD_SAMPLE or module in STD_LONG or module in DISTRIBUTION_SAMPLE:
        path = "src/" + path
    request = query(module, [x["name"] for x in rows])
    results = []
    for x, line in zip(rows, output.splitlines(), strict=True):
        require(
            x["path"] == path
            and x["paired"]
            and x["stable"]
            and not x["compiled"]
            and not x["uses"]
            and line.startswith("DUAL "),
            "invalid local observation",
        )
        y = json.loads(line[5:])
        require(
            y["owner"] == module and y["name"] == x["name"],
            "wrong compiled owner or target",
        )
        binding = digest([x["evidence"], sha(request), sha(line)])
        if sorted(y["proof_constants"]) != x["proof"]:
            results.append(
                dict(
                    key=x["key"],
                    status="support_disagreement",
                    evidence=binding,
                    uses=[],
                )
            )
            continue
        # Require every signature, reference and axiom check in join before
        # returning a compiled observation. The input receipt stays unchanged.
        candidate = dict(x, compiled=True, evidence=binding)
        (keys,) = join(module, [candidate], line)
        results.append(
            dict(
                key=x["key"],
                status="matched",
                local_receipt=candidate,
                compiled_keys=keys,
                uses=[],
            )
        )
    return results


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
