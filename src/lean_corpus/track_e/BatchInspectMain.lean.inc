/- The trusted structural collector in Inspect.lean is reused unchanged.
   A batch contains original declaration ends and names, never fresh names. -/
unsafe def main : IO Unit := do
  Lean.enableInitializersExecution
  let text ← IO.FS.readFile "/Task.lean"
  let spec :: lines := text.splitOn "\n" | throw (IO.userError "invalid request")
  let src := String.intercalate "\n" lines
  let targets ← (spec.splitOn ",").mapM fun entry => do
    let [offset, name] := entry.splitOn ":" | throw (IO.userError "invalid target")
    let some stop := offset.toNat? | throw (IO.userError "invalid offset")
    pure (stop, name)
  let input := Parser.mkInputContext src "Task.lean"
  let (imports, parser, messages) ← Parser.parseHeader input
  let options := Elab.async.set {} false
  let (initial, log) ← processHeader imports options messages input (mainModule := `Task)
  if log.hasErrors then throw (IO.userError "invalid imports")
  let mut front : Frontend.State := {
    commandState := Command.mkState initial log options, parserState := parser, cmdPos := parser.pos }
  let mut pending := targets
  repeat
    let prev := front.commandState.env
    let (last, updated) ← (Frontend.processCommand.run {inputCtx := input}).run front
    front := updated
    if front.commandState.messages.hasErrors then throw (IO.userError "elaboration failed")
    if last then break
    let some stx := front.commands.back? | throw (IO.userError "missing syntax")
    let some pos := stx.getTailPos? | continue
    if let (stop, name) :: rest := pending then
      if pos.byteIdx == stop then
        let obj ← collect prev front.commandState.env name stop
        IO.println ("TRACK_E " ++ obj.compress)
        pending := rest
      else if pos.byteIdx > stop then
        throw (IO.userError "missing boundary")
  unless pending.isEmpty do throw (IO.userError "missing target")
