import Lean

open Lean Elab Meta

-- Synthetic controls perturb only selection or continuity, never proof construction.
private structure Observation where
  context : ContextInfo
  info : TacticInfo
  outer : MetavarContext
  path : Array Nat

private partial def candidates (tree : InfoTree) (path : Array Nat)
    (context : Option ContextInfo) (outer : Option MetavarContext)
    (target : Syntax) : Array Observation := Id.run do
  match tree with
  | .hole _ => return #[]
  | .context part child =>
    return candidates child (path.push 0) (part.mergeIntoOuter? context) outer target
  | .node data children =>
    let mut result := #[]
    let mut saved := outer
    if let .ofTacticInfo ti := data then
      saved := outer.orElse fun _ => some ti.mctxAfter
      if let .original .. := ti.stx.getHeadInfo then
        if ti.stx.getRange? == target.getRange? && ti.stx.getKind == target.getKind then
          if let some ctx := context then
            result := result.push (Observation.mk ctx ti (saved.getD ti.mctxAfter) path)
    let mut slot := 0
    for child in children do
      result := result ++ candidates child (path.push slot) context saved target
      slot := slot + 1
    return result

private def displayGoals (ids : List MVarId) : MetaM (List String) :=
  ids.mapM fun id => do return (← ppGoal id).pretty

private def bounds (s : Syntax) : IO (Nat × Nat) := do
  let some r := s.getRange? | throw (IO.userError "missing bounds")
  return (r.start.byteIdx, r.stop.byteIdx)

-- Lossless for the constructor vocabulary of the frozen sample.
-- Unknown constructors fail closed. The reader validates both roots independently.
private partial def nameTree : Name → Json
  | .anonymous => .arr #[]
  | .num parent i => toJson (nameTree parent, i)
  | .str parent key => toJson (nameTree parent, key)

private partial def levelTree : Level → Json
  | .zero => .arr #[.str "zero"]
  | .succ u => .arr #[.str "succ", levelTree u]
  | .param id => .arr #[.str "param", nameTree id]
  | .max u v => .arr #[.str "max",levelTree u,levelTree v]
  | .imax u v => .arr #[.str "imax",levelTree u,levelTree v]
  | .mvar _ => .null

private def proofReceipt (root : Expr) : MetaM Json := do
  let mut refs : Std.HashMap ExprStructEq Nat := {}
  let mut table : Array Json := #[]
  let mut stack := [(root,false)]
  repeat
    let (expr,expanded) :: rest := stack | break
    stack := rest
    if refs.contains ⟨expr⟩ then continue
    let children := match expr with
      | .app a b | .lam _ a b _ | .forallE _ a b _ => [a,b]
      | .letE _ ty value body _ => [ty,value,body]
      | .mdata _ body => [body]
      | _ => []
    if !expanded && !children.isEmpty then
      stack := children.map (·,false) ++ (expr,true) :: stack
      continue
    let mut ids := #[]
    for child in children do
      let some idx := refs[ExprStructEq.mk child]? | throwError "unbound child"
      ids := ids.push (toJson idx)
    let row ← match expr with
      | .app .. => pure (Json.arr (#[.str "app"] ++ ids))
      | .lit (.natVal n) => pure (toJson ("nat",n))
      | .letE n _ _ _ nondep =>
        pure (Json.arr (#[.str "let",nameTree n] ++ ids ++ #[toJson nondep]))
      | .mdata md _ =>
        let mut fields := #[]
        for (key,value) in md.entries do
          let .ofBool flag := value | throwError "unreviewed metadata"
          fields := fields.push (Json.arr #[nameTree key,toJson ("bool",flag)])
        pure (Json.arr (#[.str "mdata",.arr fields] ++ ids))
      | .bvar n => pure (toJson ("bvar",n))
      | .fvar v => pure (Json.arr #[.str "fvar",nameTree v.name])
      | .sort u => pure (Json.arr #[.str "sort",levelTree u])
      | .const n us => pure (Json.arr #[.str "const",nameTree n,toJson (us.map levelTree)])
      | .lam n _ _ bi | .forallE n _ _ bi =>
        let label := if expr.isLambda then "lam" else "forall"
        let annotation := match bi with
          | .default => "default"
          | .instImplicit => "instImplicit"
          | .implicit => "implicit"
          | .strictImplicit => "strictImplicit"
        pure (Json.arr (#[.str label,nameTree n] ++ ids ++ #[.str annotation]))
      | _ => throwError "unreviewed constructor"
    refs := refs.insert ⟨expr⟩ table.size
    table := table.push row
  return toJson (table.size - 1, table)

private def checkEncoding : MetaM Unit := do
  let n := mkRawNatLit 37
  let body := Expr.letE `x (mkConst `Nat) n (.bvar 0) false
  let wrapped := Expr.mdata (KVMap.empty.setBool `test true) body
  let expected := Json.arr #[toJson 4, .arr #[
    .arr #[.str "const",nameTree `Nat,.arr #[]], toJson ("nat",37), toJson ("bvar",0),
    .arr #[.str "let",nameTree `x,toJson 0,toJson 1,toJson 2,toJson false],
    .arr #[.str "mdata",.arr #[.arr #[nameTree `test,toJson ("bool",true)]],toJson 3]]]
  unless (← proofReceipt wrapped) == expected do throwError "encoding"
  for bad in [mkStrLit "invented", Expr.mdata (KVMap.empty.setNat `test 1) body] do
    let rejected ← try
      discard <| proofReceipt bad
      pure false
    catch _ => pure true
    unless rejected do throwError "unsupported accepted"

private def verify (source file mode : String) (parent : Nat × Nat) (log : IO.Ref (Array Json)) :
    IO String := do
  let input := Parser.mkInputContext source file
  let (header, cursor, messages) ← Parser.parseHeader input
  let opts := Elab.async.set {} false
  let moduleId := ((file.dropEnd 5).toString.replace "/" ".").toName
  let (env, diagnostics) ← processHeader header opts messages input (mainModule := moduleId)
  let frontend ← IO.processCommands input cursor (Command.mkState env diagnostics opts)
  let state := frontend.commandState
  if state.messages.hasErrors then return "prefix_error"
  let [command] := frontend.commands.toList.filter (fun cmd =>
    cmd.getRange?.any fun r => (r.start.byteIdx, r.stop.byteIdx) == parent)
    | return "parent"
  let blocks := command.find? (fun stx => stx.isOfKind ``Lean.Parser.Term.byTactic)
  let some block := blocks | return "missing_by"
  let rhs ← bounds block
  if rhs.2 != parent.2 || !block[1][0].isOfKind ``Lean.Parser.Tactic.tacticSeq1Indented then
    return "shape"
  let tactics := block[1][0][0].getSepArgs
  log.modify fun a => a.push (toJson ("inventory", parent, rhs, tactics.size))
  let mut initialHit : Option Observation := none
  let mut parsed : Array Syntax := #[]
  let mut expected : Array (List String × List String) := #[]
  let mut prior : Option (List MVarId × List String) := none
  for tactic in tactics do
    let (lo,hi) ← bounds tactic
    let mut hits := #[]
    let mut index := 0
    for tree in state.infoState.trees do
      hits := hits ++ candidates tree #[index] none none tactic
      index := index + 1
    if mode == "missing" then hits := #[]
    if mode == "ambiguous" then hits := hits ++ hits
    log.modify fun a => a.push (toJson ("span",lo,hi,tactic.getKind.toString,hits.map (·.path)))
    let [hit] := hits.toList | return if hits.isEmpty then "missing" else "ambiguous"
    let t := hit.info
    let pre ← {hit.context with mctx := t.mctxBefore}.runMetaM {} (displayGoals t.goalsBefore)
    let post ← {hit.context with mctx := t.mctxAfter}.runMetaM {} (displayGoals t.goalsAfter)
    if pre.isEmpty then return "empty"
    if let some (previous, view) := prior then
      if previous != t.goalsBefore || view != pre then return "continuation"
    prior := some (if mode == "broken" then [] else t.goalsAfter, post)
    log.modify fun a => a.push (toJson ("states",t.goalsBefore.map (·.name.toString),
      t.goalsAfter.map (·.name.toString),pre,post))
    let literal := (String.Pos.Raw.mk lo).extract source (String.Pos.Raw.mk hi)
    let .ok action := Parser.runParserCategory hit.context.env `tactic literal | return "parse"
    if action.getKind != tactic.getKind then return "kind"
    expected := expected.push (pre,post)
    parsed := parsed.push action
    if initialHit.isNone then initialHit := some hit
  if mode == "open_control" then prior := some ([],["invented open goal"])
  let some ([],[]) := prior | return "open"
  let some first := initialHit | return "empty"
  let [root] := first.info.goalsBefore | return "root"
  let initial := {first.context with mctx := first.info.mctxBefore, ngen := first.context.ngen.mkChild.1}
  initial.runMetaM {} do
    let task : TermElabM (List MVarId) := Term.withoutErrToSorry <| Term.withSynthesize do
      Tactic.run root <| Tactic.withoutRecover do
        for act in parsed, (wantBefore,wantAfter) in expected do
          let before ← displayGoals (← Tactic.getUnsolvedGoals)
          unless before == wantBefore do throwError "incoming mismatch"
          Tactic.evalTactic act
          let after ← displayGoals (← Tactic.getUnsolvedGoals)
          log.modify fun a => a.push (toJson ("fresh",before,after))
          unless after == wantAfter do throwError "outgoing mismatch"
    let pending ← task.run'
    if !pending.isEmpty || (← Core.getMessageLog).hasErrors then return "replay_error"
    let replay ← instantiateMVars (mkMVar root)
    let original ← withMCtx first.outer <| instantiateMVars (mkMVar root)
    if [original,replay].any (fun e => e.hasMVar || e.hasSorry) then return "incomplete"
    checkEncoding
    let lhs ← proofReceipt original
    let rhs ← proofReceipt replay
    log.modify fun a => a.push (Json.arr #[.str "graphs",lhs,rhs])
    log.modify fun a => a.push (toJson ("proof",pending.length,Expr.equal original replay,
      original == replay, original.hash, replay.hash))
    return if original == replay then "compare_receipt" else "mismatch"

unsafe def main : IO Unit := do
  initSearchPath (← findSysroot)
  enableInitializersExecution
  let input ← IO.getStdin
  let line ← input.getLine
  unless (← input.getLine).isEmpty do throw (IO.userError "multiple frames")
  let j ← IO.ofExcept (Json.parse line)
  let (source,file,mode,parent) ← IO.ofExcept
    (fromJson? (α := String × String × String × (Nat × Nat)) j)
  unless ["review","missing","ambiguous","broken","open_control"].contains mode do throw (IO.userError "mode")
  let receipt ← IO.mkRef (#[] : Array Json)
  let result ← verify source file mode parent receipt
  IO.println (toJson (result, ← receipt.get)).compress
