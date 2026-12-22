import Lean
open Lean Lean.Elab

-- INSERT TAGGED ENCODER

private partial def ranges (s : Syntax) : Array (Nat × Nat) := Id.run do
  if s.isAtom || s.isIdent then
    let some r := s.getRange? (canonicalOnly := true) | return #[]
    return #[(r.start.byteIdx, r.stop.byteIdx)]
  return s.getArgs.foldl (fun acc arg => acc ++ ranges arg) #[]

/- Select simple, named definitions or abbreviations from the actual command node.
   Keep all byte offsets relative to the original Lean source, without the
   offline request line. Equation definitions and generated declarations are held. -/
private def defNode? (cmd : Syntax) : Option Syntax := do
  guard (cmd.getKind == ``Parser.Command.declaration)
  let d := cmd[1]
  guard (d.getKind == ``Parser.Command.definition || d.getKind == ``Parser.Command.«abbrev»)
  guard (d[1][0].isIdent)
  let val := d[3]
  guard (val.getKind == ``Parser.Command.declValSimple && val[0].getAtomVal == ":=")
  guard (val[1].getTailPos? == cmd.getTailPos?)
  return d

/- Traverse the named type and transparent definition dependencies. Imported
   opaque values and theorem bodies are not requested by this inspector. -/
private def dependencies (env : Environment) (initial : Array Name) : IO (Array String) := do
  let mut pending := initial
  let mut visited : Std.HashSet Name := {}
  let mut names := #[]
  while !pending.isEmpty do
    let n := pending.back!
    pending := pending.pop
    if visited.contains n then continue
    if names.size >= 4096 then throw (IO.userError "dependency limit")
    let some info := env.find? n | throw (IO.userError "missing dependency")
    visited := visited.insert n
    names := names.push n.toString
    pending := pending ++ info.type.getUsedConstants
    if let some value := info.value? then
      pending := pending ++ value.getUsedConstants
  return names

private def checkDefinition (before after : Environment) (suffix : String) : IO Json := do
  let names := after.checked.get.constants.foldStage2 (s := #[]) fun (acc : Array Name) n _ =>
    if !before.contains n && (n.toString == suffix || n.toString.endsWith ("." ++ suffix))
    then acc.push n else acc
  let #[n] := names | throw (IO.userError "ambiguous definition")
  let some (.defnInfo c) := after.find? n | throw (IO.userError "not a definition")
  if n.toString.startsWith "_private" then throw (IO.userError "private definition")
  for e in [c.type, c.value] do
    if e.hasSorry || e.hasMVar || e.hasFVar || e.hasLooseBVars ||
       e.getUsedConstants.contains n then
      throw (IO.userError "open, circular or incomplete definition")
  let params := (List.range c.levelParams.length).map fun i => Level.param (.num .anonymous i)
  let t := c.type.instantiateLevelParams c.levelParams params
  let v := c.value.instantiateLevelParams c.levelParams params
  let axioms ← (collectAxioms n : CoreM _).toIO'
    { fileName := "Task.lean", fileMap := default } { env := after }
  let deps ← dependencies after (t.getUsedConstants ++ v.getUsedConstants)
  return Json.mkObj [
    ("qualified", toJson n.toString),
    ("type", Json.arr #[toJson params.length, typ t]),
    ("value", Json.arr #[toJson params.length, typ v]),
    ("type_refs", toJson (t.getUsedConstants.map (·.toString))),
    ("value_refs", toJson (v.getUsedConstants.map (·.toString))),
    ("dependencies", toJson deps),
    ("axioms", toJson (axioms.map (·.toString)))]

unsafe def main : IO Unit := do
  enableInitializersExecution
  let text ← IO.FS.readFile "/Task.lean"
  let request :: lines := text.splitOn "\n" | throw (IO.userError "missing request")
  let src := String.intercalate "\n" lines
  let targets := if request == "spans" then [] else (request.splitOn ",").map String.toNat!
  let ctx := Parser.mkInputContext src "Task.lean"
  let (header, ps, msgs) ← Parser.parseHeader ctx
  let opts := Elab.async.set {} false
  let (env, msgs) ← processHeader header opts msgs ctx (mainModule := `Task)
  if msgs.hasErrors then throw (IO.userError "invalid imports")
  let mut state : Frontend.State := {
    commandState := Command.mkState env msgs opts, parserState := ps, cmdPos := ps.pos }
  repeat
    let prev := state.commandState.env
    let (done, next) ← (Frontend.processCommand.run {inputCtx := ctx}).run state
    state := next
    if state.commandState.messages.hasErrors then throw (IO.userError "invalid prefix")
    if done then break
    let cmd := state.commands.back!
    let some d := defNode? cmd | continue
    let some start := cmd.getPos? | continue
    let some stop := cmd.getTailPos? | continue
    let some nameStart := d[1][0].getPos? | continue
    let some nameEnd := d[1][0].getTailPos? | continue
    let some assignment := d[3][0].getPos? | continue
    let some afterAssignment := d[3][0].getTailPos? | continue
    let suffix := d[1][0].getId.toString
    if request == "spans" then
      IO.println ("DEFINITION " ++ (Json.mkObj [
        ("start", toJson start.byteIdx), ("stop", toJson stop.byteIdx),
        ("name_start", toJson nameStart.byteIdx), ("name_end", toJson nameEnd.byteIdx),
        ("assignment", toJson assignment.byteIdx), ("after_assignment", toJson afterAssignment.byteIdx),
        ("signature_ranges", toJson (ranges d[2])),
        ("header_ranges", toJson ((ranges cmd).filter (fun r => r.2 <= assignment.byteIdx))),
        ("body_ranges", toJson (ranges d[3][1])),
        ("name", toJson suffix)]).compress)
    else if targets.contains stop.byteIdx then
      let result ← checkDefinition prev state.commandState.env suffix
      IO.println ("DEFINITION " ++ result.compress)
