import Lean

open Lean Elab Meta

/-- Reparse just one tactic while preserving its initial source column.
    Only the first line lost its indentation when the byte range was sliced.
    Refuse a partial parse or a change of tactic kind. -/
def reparseFormalMathTactic (env : Environment) (source : String) (map : FileMap)
    (lo hi : Nat) (kind : SyntaxNodeKind) : Option (Syntax × FileMap) := do
  guard (lo < hi && hi <= source.utf8ByteSize)
  let text := (String.Pos.Raw.mk lo).extract source (String.Pos.Raw.mk hi)
  guard (text.utf8ByteSize == hi - lo)
  let col := (map.toPosition (String.Pos.Raw.mk lo)).column
  let input := String.ofList (List.replicate col ' ') ++ text
  let .ok action := Parser.runParserCategory env `tactic input | none
  let range ← action.getRange?
  guard (action.getKind == kind && range.start.byteIdx == col &&
    range.stop.byteIdx == input.utf8ByteSize)
  return (action, FileMap.ofString input)
