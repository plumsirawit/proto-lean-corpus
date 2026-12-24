import Lean

open Lean

private def nameOf (s : String) : Name :=
  (s.splitOn ".").foldl Name.str .anonymous

private def encodeName : Name → Json
  | .anonymous => Json.null
  | .str n s => Json.arr #[encodeName n, toJson s]
  | .num n i => Json.arr #[encodeName n, toJson i]

private def encodeLevel : Level → Json
  | .zero => toJson "zero"
  | .succ x => Json.arr #[toJson "succ", encodeLevel x]
  | .max x y => Json.arr #[toJson "max", encodeLevel x, encodeLevel y]
  | .imax x y => Json.arr #[toJson "imax", encodeLevel x, encodeLevel y]
  | .param n => Json.arr #[toJson "param", encodeName n]
  | .mvar _ => toJson "unresolved"

private def binderInfo : BinderInfo → String
  | .default => "default"
  | .implicit => "implicit"
  | .strictImplicit => "strictImplicit"
  | .instImplicit => "instImplicit"

private partial def encodeExpr : Expr → Json
  | .bvar n => Json.arr #[toJson "bvar", toJson n]
  | .fvar _ | .mvar _ => toJson "unresolved"
  | .sort u => Json.arr #[toJson "sort", encodeLevel u]
  | .const n us => Json.arr #[toJson "const", encodeName n, toJson (us.map encodeLevel)]
  | .app f a => Json.arr #[toJson "app", encodeExpr f, encodeExpr a]
  | .lam _ t e bi => Json.arr #[toJson "lam", encodeExpr t, encodeExpr e, toJson (binderInfo bi)]
  | .forallE _ t e bi => Json.arr #[toJson "forall", encodeExpr t, encodeExpr e, toJson (binderInfo bi)]
  | .letE _ t v e nd => Json.arr #[toJson "let", encodeExpr t, encodeExpr v, encodeExpr e, toJson nd]
  | .lit (.natVal n) => Json.arr #[toJson "nat", toJson n]
  | .lit (.strVal s) => Json.arr #[toJson "string", toJson s]
  | .mdata _ e => encodeExpr e
  | .proj n i e => Json.arr #[toJson "proj", encodeName n, toJson i, encodeExpr e]

private partial def recoverReference : Expr → IO Expr
  | .mdata _ e => recoverReference e
  | .forallE n domain tail binder =>
    if n == `_ribeiroReferenceProof then do
      unless binder == .default && tail.isConstOf ``True do
        throw (IO.userError "unexpected reference witness")
      return domain
    else do
      return .forallE n domain (← recoverReference tail) binder
  | _ => throw (IO.userError "reference witness binder missing")

private def inspect (moduleName target : Name) (kind : String) : IO Json := do
  let env ← importModules #[{module := moduleName}] {} (loadExts := true)
  let some moduleIndex := env.getModuleIdxFor? target
    | throw (IO.userError "target missing from compiled artifact")
  unless env.header.moduleNames[moduleIndex.toNat]? == some moduleName do
    throw (IO.userError "target belongs to another artifact")
  let some c := env.find? target | throw (IO.userError "missing target")
  match kind, c with
  | "proof", .thmInfo _ | "expected", .thmInfo _ => pure ()
  | _, _ => throw (IO.userError "unexpected declaration kind")
  let original ← if kind == "expected" then recoverReference c.type else pure c.type
  if original.hasSorry || original.hasMVar || original.hasFVar || original.hasLooseBVars then
    throw (IO.userError "open or incomplete type")
  let levels := (List.range c.levelParams.length).map fun i => Level.param (.num .anonymous i)
  let type := original.instantiateLevelParams c.levelParams levels
  let axioms ← (collectAxioms target : CoreM (Array Name)).toIO'
    {fileName := "ReadType", fileMap := default} {env}
  return Json.mkObj [
    ("type", encodeExpr type),
    ("universes", toJson levels.length),
    ("axioms", toJson (axioms.toList.map (·.toString)))]

unsafe def main (args : List String) : IO Unit := do
  let [moduleName, target, kind] := args | throw (IO.userError "expected module, target, kind")
  Lean.initSearchPath "/lean"
  Lean.enableInitializersExecution
  let result ← inspect (nameOf moduleName) (nameOf target) kind
  IO.println ("RIBEIRO_REVIEW " ++ result.compress)
