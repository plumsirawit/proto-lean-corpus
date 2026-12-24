"""Research transformations for the reviewed, instrumented NativeChain.

No alternative is a production verifier. Context reuse is limited to the
identical complete source frame in one fresh process for producer studies.
"""
import hashlib
import json

from formalmath_profile import replace_one


def context_key(*, compiler, imports, module, source, options, checker):
    if not all((compiler, imports, module, source, options, checker)):
        raise ValueError("incomplete cache key")
    return hashlib.sha256(json.dumps(
        [compiler, imports, module, source, options, checker], sort_keys=True,
        separators=(",", ":"), allow_nan=False).encode()).hexdigest()


INDEX = """
private abbrev IndexKey := Nat × Nat × Name
private abbrev HitMap := Std.HashMap IndexKey (Array Observation)

private partial def indexTree (tree : InfoTree) (path : Array Nat)
    (context : Option ContextInfo) (outer : Option MetavarContext)
    (input : HitMap) : HitMap := Id.run do
  match tree with
  | .hole _ => return input
  | .context part child =>
    return indexTree child (path.push 0) (part.mergeIntoOuter? context) outer input
  | .node data children =>
    let mut table := input
    let mut saved := outer
    if let .ofTacticInfo ti := data then
      saved := outer.orElse fun _ => some ti.mctxAfter
      if let .original .. := ti.stx.getHeadInfo then
        if let some ctx := context then
          if let some r := ti.stx.getRange? then
            let key := (r.start.byteIdx, r.stop.byteIdx, ti.stx.getKind)
            let obs := Observation.mk ctx ti (saved.getD ti.mctxAfter) path
            let prior := table.getD key #[]
            table := table.insert key (prior.push obs)
    let mut slot := 0
    for child in children do
      table := indexTree child (path.push slot) context saved table
      slot := slot + 1
    return table
"""


def indexed(s):
    lo = s.index("private partial def candidates ")
    hi = s.index("private def displayGoals", lo)
    s = s[:lo] + INDEX + "\n" + s[hi:]
    s = replace_one(s, "  for tactic in tactics do", """  let mut table : HitMap := {}
  let mut treeNumber := 0
  for tree in state.infoState.trees do
    table := indexTree tree #[treeNumber] none none table
    treeNumber := treeNumber + 1
  tick times "index"
  for tactic in tactics do""")
    return replace_one(s, """    let mut hits := #[]
    let mut index := 0
    for tree in state.infoState.trees do
      hits := hits ++ candidates tree #[index] none none tactic
      index := index + 1""", """    let mut hits := table.getD (lo,hi,tactic.getKind) #[]""")


def shared_prefix(s):
    """One elaboration per identical prefix. Every parent gets its own replay.

    JSON input is a single frame with an array of parents. No state crosses
    the process boundary. Caller checks output again in fresh processes.
    """
    lo = s.index("private def verify ")
    start = s.index("  let input := Parser.mkInputContext", lo)
    end = s.index("  let state := frontend.commandState", start)
    header = s[start:end]
    s = s[:lo] + """private def verify (times : IO.Ref (Array (String × Nat)))
    (source mode : String) (parent : Nat × Nat) (log : IO.Ref (Array Json))
    (frontend : Frontend.State) : IO String := do
""" + s[end:]
    s = replace_one(s, "let (source,file,mode,parent)", "let (source,file,mode,parents)")
    s = replace_one(s, "String × String × String × (Nat × Nat)", "String × String × String × Array (Nat × Nat)")
    start = s.index("  let receipt ← IO.mkRef")
    end = s.index('  tick times "serialize"', start)
    return s[:start] + header + """  let mut results : Array Json := #[]
  for parent in parents do
    let receipt ← IO.mkRef #[]
    let result ← verify times source mode parent receipt frontend
    tick times "comparison"
    results := results.push (toJson (result, ← receipt.get))
  let output := (Json.arr results).compress
""" + s[end:]
