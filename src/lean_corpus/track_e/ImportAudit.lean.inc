  -- The 4.24 module environment exposes some imported proofs as axioms.
  -- Load complete artifacts separately, only after elaboration, for the audit.
  let complete ← importModules imports {} (level := .private)
  let mut actual : NameSet := {}
  for n in axioms do
    let some original := after.checked.get.find? n | throw (IO.userError "missing premise")
    let some i := after.getModuleIdxFor? n
      | do actual := actual.insert n
           continue
    let some j := complete.getModuleIdxFor? n | throw (IO.userError "missing owner")
    let some expanded := complete.checked.get.find? n | throw (IO.userError "missing body")
    unless after.header.moduleNames[i.toNat]! == complete.header.moduleNames[j.toNat]! &&
        original.type == expanded.type && original.levelParams == expanded.levelParams do
      throw (IO.userError "import identity drift")
    let (_, closure) := ((CollectAxioms.collect n).run complete).run {}
    for dep in closure.axioms do
      actual := actual.insert dep
  let effective := actual.toList.map (·.toString)
