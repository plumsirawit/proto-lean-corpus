import Lean

open Lean Elab

namespace EFastIIDependencyFixture

/- Public synthetic fixture only. The driver must pin the toolchain, hash the
   exact source and receipts, and independently check the resulting kernel
   environment. These records are not production evidence or admission.

   Bounded validation command (on a compute allocation):
   lean -o /tmp/e-fast-ii-dependency.olean tests/fixtures/formalmath_dependency.lean

   Expected: three EFAST_II_ACCEPT records. Ordinals 0 and 1 are separate
   theorem units; ordinal 2 is one inductive unit containing Box, Box.rec and
   Box.mk. The before/after membership fields must not be used as a substitute
   for the recorded acceptance ordinal. -/

def theoremDeclaration (name : Name) (value : Expr) : Declaration :=
  .thmDecl { name := name, levelParams := [], type := .const ``True [], value := value }

def boxDeclaration : Declaration :=
  let box := `EFastIIDependencyFixture.Box
  let ctor := `EFastIIDependencyFixture.Box.mk
  let boxType := .const box []
  let ctorType := .forallE .anonymous (.const ``Nat []) boxType .default
  .inductDecl [] 0 [{
    name := box
    type := .sort (.succ .zero)
    ctors := [{ name := ctor, type := ctorType }]
  }] false

def fixtureNames : List Name := [
  `EFastIIDependencyFixture.first,
  `EFastIIDependencyFixture.second,
  `EFastIIDependencyFixture.Box,
  `EFastIIDependencyFixture.Box.rec,
  `EFastIIDependencyFixture.Box.mk
]

def emitAcceptance (ordinal : Nat) (decl : Declaration) : Command.CommandElabM Unit := do
  let before ← getEnv
  Lean.Elab.Command.liftCoreM (Lean.addDecl decl)
  let after ← getEnv
  let names := decl.getNames
  let obj := Json.mkObj [
    ("ordinal", toJson ordinal),
    ("topLevel", toJson (decl.getTopLevelNames.map (·.toString))),
    ("names", toJson (names.map (·.toString))),
    ("beforeKnown", toJson (fixtureNames.map (fun name =>
      (name.toString, before.contains name)))),
    ("afterKnown", toJson (fixtureNames.map (fun name =>
      (name.toString, after.contains name))))
  ]
  Lean.Elab.Command.liftCoreM (IO.println ("EFAST_II_ACCEPT " ++ obj.compress))

set_option Elab.async false in
run_cmd do
  let firstName := `EFastIIDependencyFixture.first
  let secondName := `EFastIIDependencyFixture.second
  emitAcceptance 0 (theoremDeclaration firstName (.const ``True.intro []))
  emitAcceptance 1 (theoremDeclaration secondName (.const firstName []))
  emitAcceptance 2 boxDeclaration

end EFastIIDependencyFixture
