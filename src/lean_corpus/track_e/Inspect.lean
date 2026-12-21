import Lean

open Lean Lean.Elab

/- This isolated offline check receives one target and one source prefix.
   A metadata line precedes the source and is never parsed as Lean. -/

private partial def stripLabels (e : Expr) : Expr :=
  match e with
  | .mdata _ x => stripLabels x
  | .forallE _ t body bi => .forallE .anonymous (stripLabels t) (stripLabels body) bi
  | .lam _ t body bi => .lam .anonymous (stripLabels t) (stripLabels body) bi
  | .app f x => .app (stripLabels f) (stripLabels x)
  | .letE _ t v b flag => .letE .anonymous (stripLabels t) (stripLabels v) (stripLabels b) flag
  | .proj k i x => .proj k i (stripLabels x)
  | e => e

private def collect (before after : Environment) (suffix : String) (stop : Nat) : IO Json := do
  let found := after.checked.get.constants.foldStage2 (s := #[]) fun (names : Array Name) key _ =>
    if (key.toString == suffix || key.toString.endsWith ("." ++ suffix)) && !before.contains key then
      names.push key
    else names
  let #[key] := found | throw (IO.userError "nonunique declaration")
  let some (.thmInfo c) := after.find? key | throw (IO.userError "non-theorem")
  for e in [c.type, c.value] do
    if e.hasSorry || e.hasMVar || e.hasFVar || e.hasLooseBVars then
      throw (IO.userError "open or incomplete term")
  let params := (List.range c.levelParams.length).map fun i => Level.param (.num .anonymous i)
  let t := stripLabels (c.type.instantiateLevelParams c.levelParams params)
  let axioms ← (collectAxioms key : CoreM _).toIO'
    { fileName := "Task.lean", fileMap := default } { env := after }
  return Json.mkObj [
    ("qualified", toJson key.toString), ("end", toJson stop),
    ("universe_count", toJson params.length), ("signature", toJson (reprStr t)),
    ("type_refs", toJson (t.getUsedConstants.map (·.toString))),
    ("proof_refs", toJson (c.value.getUsedConstants.map (·.toString))),
    ("axioms", toJson (axioms.map (·.toString)))]

unsafe def main : IO Unit := do
  Lean.enableInitializersExecution
  let text ← IO.FS.readFile "/Task.lean"
  let name :: lines := text.splitOn "\n" | throw (IO.userError "invalid request")
  let src := String.intercalate "\n" lines
  let input := Parser.mkInputContext src "Task.lean"
  let (imports, parser, messages) ← Parser.parseHeader input
  let options := Elab.async.set {} false
  let (initial, log) ← processHeader imports options messages input (mainModule := `Task)
  if log.hasErrors then
    for msg in log.toList do IO.println (← msg.toString)
    throw (IO.userError "invalid imports")
  let mut front : Frontend.State := {
    commandState := Command.mkState initial log options, parserState := parser, cmdPos := parser.pos }
  let mut answer : Option Json := none
  repeat
    let prev := front.commandState.env
    let (last, updated) ← (Frontend.processCommand.run {inputCtx := input}).run front
    front := updated
    if front.commandState.messages.hasErrors then throw (IO.userError "elaboration failed")
    if last then break
    let some stx := front.commands.back? | throw (IO.userError "missing syntax")
    if let some pos := stx.getTailPos? then
      if pos.byteIdx == src.utf8ByteSize then
        if answer.isSome then throw (IO.userError "duplicate boundary")
        answer := some (← collect prev front.commandState.env name pos.byteIdx)
  let some obj := answer | throw (IO.userError "missing boundary")
  IO.println ("TRACK_E " ++ obj.compress)
