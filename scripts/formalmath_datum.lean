import Lean

open Lean Meta

/-- Preserve the type of each supported proof annotation. Unsupported
    values must stop verification even when both proof terms agree. -/
def formalMathDatum (value : DataValue) : MetaM Json := do
  match value with
  | .ofBool b => return toJson ("bool", b)
  | .ofNat n => return toJson ("nat", n)
  | _ => throwError "unreviewed metadata"
