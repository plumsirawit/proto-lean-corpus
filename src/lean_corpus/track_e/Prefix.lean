import Lean
open Lean Lean.Elab

-- Offline prefix probe. The input ends with a single synthetic skip.
unsafe def main : IO Unit := do
  enableInitializersExecution
  let src ← IO.FS.readFile "/Task.lean"
  unless src.endsWith "skip" do throw (IO.userError "no probe")
  let ctx := Parser.mkInputContext src "Task.lean"
  let (header, ps, msgs) ← Parser.parseHeader ctx
  let opts := Elab.async.set {} false
  let (env, msgs) ← processHeader header opts msgs ctx (mainModule := `Task)
  if msgs.hasErrors then throw (IO.userError "header")
  let init := { Command.mkState env msgs opts with infoState.enabled := true }
  let mut state : Frontend.State := {commandState := init, parserState := ps, cmdPos := ps.pos}
  repeat
    let (done, next) ← (Frontend.processCommand.run {inputCtx := ctx}).run state
    if done then break
    let cs := next.commandState
    let some pos := next.commands.back!.getTailPos? | throw (IO.userError "missing end")
    if pos.byteIdx == src.utf8ByteSize then
      for tree in cs.infoState.substituteLazy.get.trees do
        tree.visitM' (postNode := fun ci it _ => do
          let .ofTacticInfo t := it | return
          let some name := ci.parentDecl? | return
          let some r := t.stx.getRange? (canonicalOnly := true) | return
          if r.stop.byteIdx != pos.byteIdx || r.start.byteIdx + 4 != pos.byteIdx then return
          if t.goalsBefore.isEmpty || t.goalsBefore != t.goalsAfter then return
          let before := {ci with mctx := t.mctxBefore}
          let display := (← before.ppGoals t.goalsBefore).pretty 120
          let obj := Json.mkObj [("name",toJson name.toString),("start",toJson r.start.byteIdx),
            ("kind",toJson t.stx.getKind.toString), ("count",toJson t.goalsBefore.length),
            ("before",toJson display)]
          IO.println ("PROBE " ++ obj.compress))
      break
    if cs.messages.hasErrors then throw (IO.userError "invalid prior command")
    state := next
