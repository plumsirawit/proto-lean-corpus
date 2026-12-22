import Lean

open Lean Lean.Elab

/- Report only the top-level theorem or lemma's simple assignment and term.
   Never walk into its type, a nested declaration, or an equation block. -/
private partial def boundary? (cmd : Syntax) : Option Json := do
  if cmd.getKind == ``Parser.Command.«in» then
    guard (cmd[2].getTailPos? == cmd.getTailPos?)
    return ← boundary? cmd[2]
  let isLemma := cmd.getKind == Name.mkSimple "lemma"
  guard (cmd.getKind == ``Parser.Command.declaration || isLemma)
  let thm := cmd[1]
  guard (thm.getKind == ``Parser.Command.theorem ||
    (isLemma && thm[0].isAtom && thm[0].getAtomVal == "lemma"))
  let val := thm[3]
  if val.getKind == ``Parser.Command.declValEqns then
    let start ← thm.getPos?
    let stop ← cmd.getTailPos?
    return toJson [start.byteIdx, stop.byteIdx]
  guard (val.getKind == ``Parser.Command.declValSimple)
  guard (val[0].isAtom && val[0].getAtomVal == ":=")
  let start ← thm.getPos?
  let assign ← val[0].getPos?
  let after ← val[0].getTailPos?
  let body ← val[1].getPos?
  let stop ← val[1].getTailPos?
  guard (cmd.getTailPos? == some stop)
  return toJson [start.byteIdx, assign.byteIdx, after.byteIdx, body.byteIdx, stop.byteIdx]

unsafe def main : IO Unit := do
  Lean.enableInitializersExecution
  let src ← IO.FS.readFile "/Task.lean"
  let input := Parser.mkInputContext src "Task.lean"
  let (imports, parser, messages) ← Parser.parseHeader input
  let options := Elab.async.set {} false
  let (initial, log) ← processHeader imports options messages input (mainModule := `Task)
  if log.hasErrors then throw (IO.userError "invalid imports")
  let mut front : Frontend.State := {
    commandState := Command.mkState initial log options, parserState := parser, cmdPos := parser.pos }
  let mut rows := #[]
  repeat
    let (last, updated) ← (Frontend.processCommand.run {inputCtx := input}).run front
    front := updated
    if front.commandState.messages.hasErrors then throw (IO.userError "elaboration failed")
    if last then break
    let some cmd := front.commands.back? | throw (IO.userError "missing command")
    if let some row := boundary? cmd then rows := rows.push row
  IO.println ("BOUNDARIES " ++ (Json.arr rows).compress)
