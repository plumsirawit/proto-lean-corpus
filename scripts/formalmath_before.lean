import Lean

open Lean

/-- Return only the environment before the command enclosing the full action range.
    A range crossing commands or missing syntax is never a replay checkpoint. -/
partial def formalMathBefore (snap : Language.Lean.CommandParsedSnapshot)
    (prior : Environment) (lo hi : Nat) : Option Environment := Id.run do
  if lo >= hi then return none
  if let some span := snap.stx.getRange? then
    if span.start.byteIdx <= lo && lo < span.stop.byteIdx then
      if hi > span.stop.byteIdx then return none
      return some prior
  if let some next := snap.nextCmdSnap? then
    return formalMathBefore next.task.get snap.elabSnap.resultSnap.get.cmdState.env lo hi
  return none
