import Lean

open Lean

/- Diagnostic only. Inputs are JSON data, never Lean commands. The caller
   authenticates proof graphs and the imported environment. Compare structured
   names even when two names have the same flattened spelling. -/
private partial def decodeName (j : Json) : Except String Name := do
  let parts ← j.getArr?
  if parts.isEmpty then return .anonymous
  unless parts.size == 2 do throw "invalid name arity"
  let p ← decodeName parts[0]!
  match parts[1]! with
  | .str s => return .str p s
  | x => return .num p (← x.getNat?)

private def isTheoremEndpoint (env : Environment) (n : Name) : Bool :=
  match env.find? n with
  | some (.thmInfo _) => true
  | _ => false

private def checkLink (env : Environment) (candidates : Array Name)
    (parent child : String) (tree : Name) : Json := Id.run do
  let ps := candidates.filter fun n => n.toString == parent
  let cs := candidates.filter fun n => n.toString == child
  let exactParent := ps == #[tree]
  let mut found := false
  let mut childThm := false
  if let #[c] := cs then
    if let some (.thmInfo info) := env.find? c then
      childThm := true
      found := info.value.getUsedConstants.contains tree
  return Json.arr #[toJson ps.size, toJson cs.size, toJson exactParent,
    toJson (tree.toString == parent), toJson (isTheoremEndpoint env tree),
    toJson childThm, toJson found]

unsafe def main : IO Unit := do
  initSearchPath (← findSysroot)
  enableInitializersExecution
  let env ← importModules #[{module := `Mathlib}] {} (loadExts := true)
  let input ← IO.ofExcept (Json.parse (← (← IO.getStdin).getLine))
  let rows ← IO.ofExcept (fromJson? (α := Array (String × String × Json)) input)
  let mut wanted : Std.HashSet String := {}
  for (p, c, _) in rows do
    wanted := (wanted.insert p).insert c
  let names := env.constants.fold (init := #[]) fun (acc : Array Name) n _ =>
    if wanted.contains n.toString then acc.push n else acc
  let mut result := #[]
  for (p, c, j) in rows do
    result := result.push (checkLink env names p c (← IO.ofExcept (decodeName j)))
  IO.println (Json.arr result).compress
