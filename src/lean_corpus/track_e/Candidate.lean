import Lean
open Lean Lean.Elab

-- INSERT TAGGED ENCODER

private partial def ranges (s : Syntax) : Array (Nat × Nat) := Id.run do
  if s.isAtom || s.isIdent then
    let some r := s.getRange? (canonicalOnly := true) | return #[]
    return #[(r.start.byteIdx, r.stop.byteIdx)]
  return s.getArgs.foldl (fun acc arg => acc ++ ranges arg) #[]

private partial def declaration (cmd : Syntax) : IO Syntax := do
  if cmd.getKind == ``Parser.Command.«in» && cmd[2].getTailPos? == cmd.getTailPos? then
    return ← declaration cmd[2]
  let isLemma := cmd.getKind == Name.mkSimple "lemma"
  unless (cmd.getKind == ``Parser.Command.declaration || isLemma) &&
      (cmd[1].getKind == ``Parser.Command.theorem ||
        (isLemma && cmd[1][0].isAtom && cmd[1][0].getAtomVal == "lemma")) &&
      cmd[1][3].getKind == ``Parser.Command.declValSimple &&
      cmd[1][3][0].getAtomVal == ":=" &&
      cmd[1][3][1].getTailPos? == cmd.getTailPos? do
    throw (IO.userError "unexpected declaration")
  return cmd[1]

unsafe def main : IO Unit := do
  enableInitializersExecution
  let text ← IO.FS.readFile "/Task.lean"
  let ends :: lines := text.splitOn "\n" | throw (IO.userError "missing offsets")
  let targets := (ends.splitOn ",").map String.toNat!
  let ctx := Parser.mkInputContext (String.intercalate "\n" lines) "Task.lean"
  let (header, ps, msgs) ← Parser.parseHeader ctx
  let opts := Elab.async.set {} false
  let (env, msgs) ← processHeader header opts msgs ctx (mainModule := `Task)
  if msgs.hasErrors then throw (IO.userError "header")
  let mut state : Frontend.State := {
    commandState := Command.mkState env msgs opts, parserState := ps, cmdPos := ps.pos }
  repeat
    let prev := state.commandState.env
    let (done, next) ← (Frontend.processCommand.run {inputCtx := ctx}).run state
    state := next
    if state.commandState.messages.hasErrors then throw (IO.userError "invalid prefix")
    if done then break
    let cmd := state.commands.back!
    let some pos := cmd.getTailPos? | continue
    if !targets.contains pos.byteIdx then continue
    let thm ← declaration cmd
    let some nameEnd := thm[1].getTailPos? | throw (IO.userError "no name")
    let some assign := thm[3][0].getPos? | throw (IO.userError "no assignment")
    let env := state.commandState.env
    let suffix := thm[1][0].getId.toString
    let names := env.checked.get.constants.foldStage2 (s := #[]) fun (acc : Array Name) n _ =>
      if !prev.contains n && (n.toString == suffix || n.toString.endsWith ("." ++ suffix))
      then acc.push n else acc
    let #[n] := names | throw (IO.userError "ambiguous target")
    let some (.thmInfo c) := env.find? n | throw (IO.userError "not theorem")
    if c.type.hasMVar || c.type.hasLooseBVars || c.type.hasFVar || c.type.hasSorry ||
       c.value.hasSorry then throw (IO.userError "invalid target")
    let params := (List.range c.levelParams.length).map fun i => Level.param (.num .anonymous i)
    let t := c.type.instantiateLevelParams c.levelParams params
    let obj := Json.mkObj [
      ("stop", toJson pos.byteIdx), ("name", toJson n.toString),
      ("nameEnd", toJson nameEnd.byteIdx), ("assignment", toJson assign.byteIdx),
      ("ranges", toJson (ranges thm[2])), ("type", Json.arr #[toJson params.length, typ t])]
    IO.println ("CANDIDATE " ++ obj.compress)
