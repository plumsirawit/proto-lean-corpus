import Lean

open Lean Elab

namespace EFastIITargetOrderingFixture

/- Public synthetic same-command kernel-ordering witness for Lean 4.37.0-rc2.
   The acceptance counter advances only after Lean.addDecl succeeds. Negative
   attempts must emit HOLD and leave environment membership unchanged. This is
   not production evidence, admission, or a source of eligible training pairs. -/

def theoremDeclaration (name : Name) (value : Expr) : Declaration :=
  .thmDecl { name := name, levelParams := [], type := .const ``True [], value := value }

def fixtureNames : List Name := [
  `EFastIITargetOrderingFixture.first,
  `EFastIITargetOrderingFixture.second,
  `EFastIITargetOrderingFixture.forward,
  `EFastIITargetOrderingFixture.later,
  `EFastIITargetOrderingFixture.self
]

def known (env : Environment) : Json :=
  toJson (fixtureNames.map (fun name => (name.toString, env.contains name)))

def namesJson (decl : Declaration) : Json :=
  toJson (decl.getNames.map (·.toString))

def emitAccept (label : String) (ordinal : Nat) (decl : Declaration)
    (before after : Environment) : Command.CommandElabM Unit := do
  let obj := Json.mkObj [
    ("label", toJson label),
    ("ordinal", toJson ordinal),
    ("names", namesJson decl),
    ("beforeKnown", known before),
    ("afterKnown", known after)
  ]
  Lean.Elab.Command.liftCoreM (IO.println ("EFAST_II_TARGET_ACCEPT " ++ obj.compress))

def emitHold (label : String) (decl : Declaration)
    (before after : Environment) : Command.CommandElabM Unit := do
  let obj := Json.mkObj [
    ("label", toJson label),
    ("names", namesJson decl),
    ("beforeKnown", known before),
    ("afterKnown", known after)
  ]
  Lean.Elab.Command.liftCoreM (IO.println ("EFAST_II_TARGET_HOLD " ++ obj.compress))

def attempt (label : String) (decl : Declaration) (ordinal : Nat) :
    Command.CommandElabM Bool := do
  let before ← getEnv
  let accepted ← try
    Lean.Elab.Command.liftCoreM (Lean.addDecl decl)
    pure true
  catch _ =>
    pure false
  let after ← getEnv
  if accepted then
    emitAccept label ordinal decl before after
  else
    emitHold label decl before after
  return accepted

set_option Elab.async false in
run_cmd do
  let firstName := `EFastIITargetOrderingFixture.first
  let secondName := `EFastIITargetOrderingFixture.second
  let forwardName := `EFastIITargetOrderingFixture.forward
  let laterName := `EFastIITargetOrderingFixture.later
  let selfName := `EFastIITargetOrderingFixture.self
  let mut nextOrdinal := 0
  let firstOk ← attempt "first" (theoremDeclaration firstName (.const ``True.intro [])) nextOrdinal
  if firstOk then
    nextOrdinal := nextOrdinal + 1
  let secondOk ← attempt "second" (theoremDeclaration secondName (.const firstName [])) nextOrdinal
  if secondOk then
    nextOrdinal := nextOrdinal + 1
  let duplicateOk ← attempt "duplicate" (theoremDeclaration firstName (.const ``True.intro [])) nextOrdinal
  if duplicateOk then
    nextOrdinal := nextOrdinal + 1
  let forwardOk ← attempt "forward" (theoremDeclaration forwardName (.const laterName [])) nextOrdinal
  if forwardOk then
    nextOrdinal := nextOrdinal + 1
  let laterOk ← attempt "later" (theoremDeclaration laterName (.const ``True.intro [])) nextOrdinal
  if laterOk then
    nextOrdinal := nextOrdinal + 1
  let selfOk ← attempt "self" (theoremDeclaration selfName (.const selfName [])) nextOrdinal
  if selfOk then
    nextOrdinal := nextOrdinal + 1
  if !(firstOk && secondOk && !duplicateOk && !forwardOk && laterOk && !selfOk) then
    throw (IO.userError "unexpected same-command ordering outcome")

end EFastIITargetOrderingFixture
