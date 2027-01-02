/-
FormalMath-02 tracer. Elaborates released Lean 4 proofs against one imported
environment and emits every TacticInfo node (kind, span, original flag, text,
full ordered goals before and after, native goal ids) plus verification facts per item
(full sorted transitive axiom set per declaration; v0.7).

Usage (run under `lake env` of the Mathlib workspace so LEAN_PATH is set):
  fm02trace items  <imports-csv> <in.jsonl> <out.jsonl> [skip]
      each input line {"id": ..., "code": ...}; `import` lines in code must be
      a subset of the given imports and are stripped (positions are kept by
      blanking them, so line/column refer to the original code).
  fm02trace file   <path.lean> <out.jsonl> [id]
      whole file with its own header.
-/
import Lean
import Std.Data.HashSet
open Lean Elab Meta

def ltrim (s : String) : String := String.ofList (s.toList.dropWhile Char.isWhitespace)
def trimS (s : String) : String :=
  String.ofList ((s.toList.dropWhile Char.isWhitespace).reverse.dropWhile Char.isWhitespace).reverse
def takeS (s : String) (n : Nat) : String := String.ofList (s.toList.take n)
def dropS (s : String) (n : Nat) : String := String.ofList (s.toList.drop n)

def allowedAxioms : List Name := [``propext, ``Classical.choice, ``Quot.sound]

def posJson (fm : FileMap) (p : String.Pos.Raw) : Json :=
  let q := fm.toPosition p
  Json.mkObj [("line", q.line), ("column", q.column), ("byte", p.byteIdx)]

def ppGoalsIn (ctx : ContextInfo) (mctx : MetavarContext) (gs : List MVarId) : IO (Array Json) := do
  let ctx := { ctx with mctx := mctx, ngen := ctx.ngen.mkChild.1 }
  let mut out := #[]
  for g in gs do
    let s ← try
        (ctx.runMetaM {} (do return toString (← ppGoal g)))
      catch e => pure s!"<pp-error: {e}>"
    out := out.push (Json.str s)
  return out

/-- Copied from leanprover-community/repl@7cd717a5 REPL/Lean/InfoTree.lean (`TacticInfo.isSubstantive`). -/
def isSubstantive (t : TacticInfo) : Bool :=
  match t.stx with
  | Syntax.node _ n _ =>
    !(n == `null || n == ``Lean.cdot || n == ``Lean.cdotTk || n == ``Lean.Parser.Term.byTactic ||
      n == ``Lean.Parser.Tactic.tacticSeq || n == ``Lean.Parser.Tactic.tacticSeq1Indented ||
      n == ``Lean.Parser.Tactic.«tactic_<;>_» || n == ``Lean.Parser.Tactic.paren)
  | _ => false

/-- Copied from repl@7cd717a5 (`TacticInfo.getUsedConstantsAsSet`). -/
/-  Same result as the REPL's version; a visited set avoids re-traversing shared metavariables (DAG blow-up). -/
partial def usedConstsGo (mvars : Array MVarId) (mctx : MetavarContext) (acc : NameSet)
    (seen : Std.HashSet MVarId) : NameSet := Id.run do
  let fresh := mvars.filter (fun m => !seen.contains m)
  if fresh.isEmpty then return acc else
  let seen := fresh.foldl (fun s m => s.insert m) seen
  let assignments := fresh.filterMap mctx.getExprAssignmentCore?
  if assignments.isEmpty then return acc else
  let usedCs : NameSet := assignments.map Expr.getUsedConstantsAsSet |>.foldl .merge {}
  let childMVars := assignments.map fun expr => (expr.collectMVars {}).result
  return usedConstsGo childMVars.flatten mctx (acc.merge usedCs) seen

def usedConsts (t : TacticInfo) : Array Name := (usedConstsGo t.goalsBefore.toArray t.mctxAfter {} {}).toArray

partial def findKind (s : Syntax) (ks : List Name) : Option Syntax :=
  if ks.contains s.getKind then some s else s.getArgs.findSome? (findKind · ks)

def spanJ (fm : FileMap) (s : Syntax) : Json :=
  match s.getPos?, s.getTailPos? with
  | some p, some e => Json.arr #[posJson fm p, posJson fm e]
  | _, _ => Json.null

/-- Declaration facts of a command: name, kind, whole span, signature span, value span. -/
def declInfo (fm : FileMap) (cmd : Syntax) : Json :=
  let kind := match findKind cmd [``Lean.Parser.Command.theorem, ``Lean.Parser.Command.definition,
      ``Lean.Parser.Command.instance, ``Lean.Parser.Command.example, ``Lean.Parser.Command.abbrev,
      ``Lean.Parser.Command.opaque, ``Lean.Parser.Command.structure, ``Lean.Parser.Command.inductive] with
    | some d => d.getKind.toString
    | none => cmd.getKind.toString
  let sig := findKind cmd [``Lean.Parser.Command.declSig, ``Lean.Parser.Command.optDeclSig]
  let val := findKind cmd [``Lean.Parser.Command.declValSimple, ``Lean.Parser.Command.declValEqns,
      ``Lean.Parser.Command.whereStructInst]
  Json.mkObj [("decl_kind", kind), ("decl_span", spanJ fm cmd),
    ("sig_span", (sig.map (spanJ fm)).getD Json.null), ("val_span", (val.map (spanJ fm)).getD Json.null)]

/-- Name in the `declId` of a command, if any. -/
partial def findDeclId (s : Syntax) : Option String :=
  if s.getKind == ``Lean.Parser.Command.declId then some s[0].getId.toString
  else s.getArgs.findSome? findDeclId

structure Step where
  json : Json

def collectSteps (src : String) (fm : FileMap) (cmdIdx : Nat) (decl : String)
    (t : InfoTree) (acc : Array Json) : IO (Array Json) :=
  t.foldInfoM (init := acc) fun ctx info acc => do
    match info with
    | .ofTacticInfo ti =>
      let stx := ti.stx
      match stx.getPos? (canonicalOnly := false), stx.getTailPos? (canonicalOnly := false) with
      | some p, some e =>
        let orig := (stx.getPos? (canonicalOnly := true)).isSome
        -- ATOM uses original-syntax nodes only; synthetic (macro) nodes are not rendered.
        if !orig then return acc
        let gb ← ppGoalsIn ctx ti.mctxBefore ti.goalsBefore
        let ga ← ppGoalsIn ctx ti.mctxAfter ti.goalsAfter
        let text := String.fromUTF8! (src.toUTF8.extract p.byteIdx e.byteIdx)
        return acc.push <| Json.mkObj [
          ("ord", acc.size), ("cmd", cmdIdx), ("decl", decl),
          ("kind", stx.getKind.toString), ("start", posJson fm p), ("end", posJson fm e),
          ("original", orig), ("substantive", isSubstantive ti),
          ("used_constants", toJson ((usedConsts ti).map toString)), ("text", text), ("goals_before", Json.arr gb),
          ("goals_after", Json.arr ga),
          ("goals_before_ids", toJson (ti.goalsBefore.map (·.name.toString))),
          ("goals_after_ids", toJson (ti.goalsAfter.map (·.name.toString)))]
      | _, _ => return acc
    | _ => return acc

/-- Key under which a declaration is reported: user name for `private` declarations (v0.7), none for other
internal names (auxiliaries). -/
def declKey (n : Name) : Option Name :=
  if isPrivateName n then
    match privateToUserName? n with
    | some u => if u.isInternal then none else some u
    | none => none
  else if n.isInternal then none else some n

/-- Source line of a declaration in the elaborated file (for disambiguating short names across namespaces). -/
def declLine (env : Environment) (n : Name) : Json :=
  match declRangeExt.find? env n with
  | some r => toJson r.range.pos.line
  | none => Json.null

abbrev EnvM := StateM Environment
instance : MonadEnv EnvM where
  getEnv := get
  modifyEnv f := modify f

def axiomsOf (env : Environment) (n : Name) : Array Name :=
  (collectAxioms n : EnvM (Array Name)).run' env

/-- Elaborate `src` (header-free) on top of `env`, return result JSON. -/
def runCommands (env : Environment) (opts : Options) (src fileName : String) : IO Json := do
  let inputCtx := Parser.mkInputContext src fileName
  let fm := inputCtx.fileMap
  let cmdState : Command.State := { Command.mkState env {} opts with infoState := { enabled := true } }
  let s ← IO.processCommands inputCtx {} cmdState
  let st := s.commandState
  -- messages
  let msgs := st.messages.toList
  let mut errs : Array Json := #[]
  let mut nerr := 0
  for m in msgs do
    if m.severity == .error then
      nerr := nerr + 1
      if errs.size < 5 then
        let p := m.pos
        errs := errs.push (Json.mkObj [("line", p.line), ("column", p.column),
          ("msg", takeS (← m.data.toString) 400)])
  -- declarations added on top of the base environment
  let mut decls : Array Json := #[]
  let mut allOk := true
  for (n, ci) in st.env.constants.map₂.toList do
    let some un := declKey n | continue
    match ci with
    | .thmInfo _ | .defnInfo _ | .opaqueInfo _ =>
      let ax := axiomsOf st.env n
      let bad := ax.filter (fun a => !allowedAxioms.contains a)
      if !bad.isEmpty then allOk := false
      decls := decls.push (Json.mkObj [("name", un.toString), ("private", toJson (isPrivateName n)),
        ("line", declLine st.env n),
        ("thm", ci matches .thmInfo _), ("bad_axioms", toJson (bad.map toString)),
        ("axioms", toJson ((ax.map toString).qsort (· < ·)))])
    | _ => pure ()
  -- steps, one tree per command (in order); only rendered for verified proofs
  let ok := nerr == 0 && allOk && !decls.isEmpty
  let trees := st.infoState.trees.toArray
  let mut steps : Array Json := #[]
  let mut cmds : Array Json := #[]
  let mut ci := 0
  for t in trees do
    let (decl, dj) := match t with
      | .context _ (.node (.ofCommandInfo c) _) => ((findDeclId c.stx).getD "", declInfo fm c.stx)
      | _ => ("", Json.null)
    cmds := cmds.push (dj.setObjVal! "decl_name" (Json.str decl) |>.setObjVal! "cmd" (toJson ci))
    -- FM02_STEPS_ALWAYS=1 (v0.7 cold replay): render steps even when the file has errors, so one failing
    -- declaration does not hide the observed states of the others
    if ok || (← IO.getEnv "FM02_STEPS_ALWAYS") == some "1" then steps ← collectSteps src fm ci decl t steps
    ci := ci + 1
  return Json.mkObj [("ok", ok), ("n_errors", nerr),
    ("errors", Json.arr errs), ("decls", Json.arr decls), ("cmds", Json.arr cmds), ("steps", Json.arr steps)]

/-- Blank `import` lines (keep newlines so positions are unchanged). -/
def stripImports (code : String) : List String × String :=
  let lines := code.splitOn "\n"
  let imps := lines.filterMap fun l =>
    let t := ltrim l
    if t.startsWith "import " then
      let body := (dropS t 7)
      let body := match body.splitOn "--" with | b :: _ => b | [] => body
      some (trimS body)
    else none
  let out := lines.map fun l => if (ltrim l).startsWith "import " then "" else l
  (imps, "\n".intercalate out)

def baseOpts : Options :=
  ((({} : Options).set `maxHeartbeats (400000 : Nat)).set `maxRecDepth (2048 : Nat)).setBool `pp.unicode.fun true

unsafe def itemsMain (imports : List String) (inp outp : String) (skip : Nat) : IO UInt32 := do
  initSearchPath (← findSysroot)
  enableInitializersExecution
  let mods := imports.map fun m => ({ module := m.toName } : Import)
  let env ← importModules mods.toArray {} (loadExts := true)
  let lines := (← IO.FS.lines inp)
  let h ← IO.FS.Handle.mk outp (if skip == 0 then .write else .append)
  let mut i := 0
  for line in lines do
    if i < skip then i := i + 1; continue
    i := i + 1
    if (trimS line).isEmpty then continue
    let j ← IO.ofExcept (Json.parse line)
    let id := (j.getObjValAs? String "id").toOption.getD ""
    let code := (j.getObjValAs? String "code").toOption.getD ""
    let (imps, body) := stripImports code
    let t0 ← IO.monoMsNow
    let res ←
      if imps.all (fun m => imports.contains m || ["Aesop", "Batteries", "Std", "Init", "Qq", "Lean"].contains m ||
          ["Mathlib", "Aesop.", "Batteries.", "Std.", "Init.", "Qq."].any (m.startsWith ·)) then
        try runCommands env baseOpts body s!"{id}.lean"
        catch e => pure (Json.mkObj [("ok", false), ("exception", toString e)])
      else pure (Json.mkObj [("ok", false), ("exception", s!"unsupported imports {imps}")])
    let t1 ← IO.monoMsNow
    let res := res.setObjVal! "id" (Json.str id) |>.setObjVal! "ms" (toJson (t1 - t0))
      |>.setObjVal! "line_no" (toJson (i - 1))
    h.putStrLn res.compress
    h.flush
  return 0

unsafe def fileMain (path outp id : String) : IO UInt32 := do
  initSearchPath (← findSysroot)
  enableInitializersExecution
  let src ← IO.FS.readFile path
  let inputCtx := Parser.mkInputContext src path
  let (header, parserState, msgs) ← Parser.parseHeader inputCtx
  let (env, msgs) ← processHeader header baseOpts msgs inputCtx
  let mut nerrHeader := 0
  for m in msgs.toList do
    if m.severity == .error then nerrHeader := nerrHeader + 1
  let cmdState : Command.State := { Command.mkState env msgs baseOpts with infoState := { enabled := true } }
  let s ← IO.processCommands inputCtx parserState cmdState
  -- reuse the analysis of runCommands by re-deriving from state
  let st := s.commandState
  let fm := inputCtx.fileMap
  let mut nerr := 0
  let mut errs : Array Json := #[]
  for m in st.messages.toList do
    if m.severity == .error then
      nerr := nerr + 1
      if errs.size < 5 then
        errs := errs.push (Json.mkObj [("line", m.pos.line), ("msg", takeS (← m.data.toString) 400)])
  let mut decls : Array Json := #[]
  for (n, ci) in st.env.constants.map₂.toList do
    let some un := declKey n | continue
    match ci with
    | .thmInfo _ | .defnInfo _ | .opaqueInfo _ =>
      let ax := axiomsOf st.env n
      let bad := ax.filter (fun a => !allowedAxioms.contains a)
      decls := decls.push (Json.mkObj [("name", un.toString), ("private", toJson (isPrivateName n)),
        ("line", declLine st.env n),
        ("thm", ci matches .thmInfo _), ("bad_axioms", toJson (bad.map toString)),
        ("axioms", toJson ((ax.map toString).qsort (· < ·)))])
    | _ => pure ()
  let mut steps : Array Json := #[]
  let mut cmds : Array Json := #[]
  let mut ci := 0
  for t in st.infoState.trees.toArray do
    let (decl, dj) := match t with
      | .context _ (.node (.ofCommandInfo c) _) => ((findDeclId c.stx).getD "", declInfo fm c.stx)
      | _ => ("", Json.null)
    cmds := cmds.push (dj.setObjVal! "decl_name" (Json.str decl) |>.setObjVal! "cmd" (toJson ci))
    steps ← collectSteps src fm ci decl t steps
    ci := ci + 1
  let res := Json.mkObj [("id", id), ("path", path), ("n_errors", nerr), ("n_header_errors", nerrHeader),
    ("errors", Json.arr errs), ("decls", Json.arr decls), ("cmds", Json.arr cmds), ("steps", Json.arr steps)]
  IO.FS.writeFile outp (res.compress ++ "\n")
  return 0

unsafe def main (args : List String) : IO UInt32 := do
  match args with
  | ["items", imps, inp, outp] => itemsMain (imps.splitOn ",") inp outp 0
  | ["items", imps, inp, outp, skip] => itemsMain (imps.splitOn ",") inp outp skip.toNat!
  | ["file", path, outp] => fileMain path outp path
  | ["file", path, outp, id] => fileMain path outp id
  | _ => IO.eprintln "usage: fm02trace items <imports> <in> <out> [skip] | file <path> <out> [id]"; return 2
