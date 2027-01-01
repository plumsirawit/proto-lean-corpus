# FormalMath-02 · v0.7 trajectory-clean tracer upgrade (proposal)

Boulder, 1 January 2027 (CET). Target: Apex's `lvr-v07/trajectory-schema-proposal.md` (tables `proofs` / `steps` / `replay`). Pin: Lean 4.37.0-rc2, Mathlib `0c200c9b`, driver v2 `e7ca8fc1…` for the common comparison.

## 1. Why the Stage-0 numbers look the way they do (root causes in `fm02trace` + ATOM v1.1)

`fm02trace` (`fm02/tracer/Fm02Trace.lean`, 270 lines) folds each command's InfoTree pre-order. For every original-syntax `TacticInfo` it emits kind, byte span, text, used constants and the full pretty-printed goal lists before and after. `atom.py` then turns these nodes into rows. Haken's three findings map to three mechanisms:

| Finding | Mechanism in the current pipeline |
| --- | --- |
| 36.3% shortened heads | For a multi-line `have/obtain/replace/suffices … := by …`, ATOM emits the **head** (`have h : T`) but pairs it with the node's recorded `goals_after`. That is the state after the **whole** nested proof (`h` in context, `T` already closed), whereas the head run alone yields `[T, main]`. The pair is not a real transition. |
| 22.7% compound | One-line containers (`t <;> s`, `first \| …`, `all_goals …`, `exact f (by simp)`) are emitted as one row **and** their first inner occurrence is also emitted as a leaf (only later repeats are removed as `dup_span`). A row sequence in ordinal order therefore applies some tactics twice. |
| 15.2% cold replay on chains of 8+ | `ordinal` is the pre-order event index over the **whole file**, across all nesting levels. It mixes container rows, head rows and nested leaves, and the goal lists of nested steps are *local* (inside the `by`/`·` focus) instead of the full stack a flat replay sees. Chains built from these rows cannot replay once they cross a nesting boundary, and long chains almost always do. |

Already sound and kept: byte-exact spans (import lines are blanked, so positions refer to the original code), declaration / signature / value spans per command, the axiom check, and original-syntax-only nodes.

## 2. Minimal upgrade

### 2a. Tracer (Lean): three small additions, same elaboration

1. **Native goal ids.** Emit `goals_before_ids` / `goals_after_ids` (the `MVarId` names, scoped to the trace) next to the pretty-printed goals. This gives `focus_evidence = native_ids` and lets us check which goal an action touched.
2. **Full transitive axioms.** Emit the full sorted axiom set per declaration; today only the disallowed ones are written. This feeds `transitive_axioms` and `closure_receipt_sha256`.
3. **Event indices.** Emit `event_index` per command next to `command_index`, renaming today's global `ord`. This is kept for audit only.

No change to elaboration or verification, so verified/failed outcomes are identical to v0.6.1.

### 2b. Linearizer (Python, replaces the ordinal-based row order for trajectories)

Walk each proof's top-level `tacticSeq` in **source order** and build the trajectory by span containment:

- **Focus blocks** (`· seq`, `focus seq`, `next => seq` without binders, `case t => seq` when `t` is the first goal): emit no action and recurse.
  - Continuation stack = the block's recorded `goals_after`.
- **Heads** (`have/haveI/replace/obtain pat : T := by seq`): emit the head action (`projection_status = rewritten`, `is_shortened_head = true`), then recurse into `seq`.
  - The head's after-state is **rebuilt from recorded data**: `seq[0].goals_before ++ node.goals_after`.
  - `suffices` and headless `obtain` start a new segment in v0.7.0.
- **Everything else** is one atomic action with its exact source text, at `projection_status = original_span`:
  - leaves;
  - one-line containers, including `<;>`, `first`, `try`, `all_goals`;
  - `calc`, `conv`;
  - multi-line structural blocks (`induction … with`, `rcases … with`, `match`).
  - Flags: `is_compound` for tactic children, `has_nested_by` for a `by` inside a term. All descendants are **excluded from the trajectory**; they stay available as supervised rows with `in_trajectory = false`.
- **Full states.** For a nested step, `full_state = local_goals ++ continuation stack`.
- **Step indices.** `step_index` runs from 0 in proof order within each segment, with `previous_step_index` set.
- **New segments** start on:
  - an unreconciled state (`full_after[i] ≠ full_before[i+1]`, compared on the pretty-printed text with a versioned serializer);
  - a focus change we do not model (`case` on a non-first goal, `pick_goal`, `on_goal`, `swap`, binders in `next`/`case`);
  - a filtered step (`sorry`, `native_decide`, term-mode tails).

This removes the double application and the unbound heads by construction. Compound actions remain, but they are flagged and atomic, so replay stays valid and compound share becomes a reported stratum, not a defect.

### 2c. Cold replay (uses the same tracer binary, fresh process)

- Render each trajectory as a **flat script**: the exact source prefix (header plus declaration signature through `:= by`), then the actions one per line, in order. The flat script is also the clean `proof_script` reference.
- Run it through `fm02trace file` in a fresh process on the pinned environment.
- Compare step by step:
  - observed `goals_after` against the expected full state, giving `matched_steps` and `first_mismatch_step`;
  - the terminal outcome;
  - the closure: no errors, allowed axioms only, declaration added.
- Write one `replay.parquet` row per trajectory with:
  - `replay_environment_sha256`: sha of `env-437.tar.zst` plus the leanpath;
  - `driver_sha256`: the `fm02trace` binary sha;
  - `prefix_source_sha256` and `action_sequence_sha256`;
  - `status` and `failure_class` from the fixed set.
- Timeouts and unsupported cases stay in the denominator.
- Driver v2 cross-check: export the same (header, prefix, action) triples in the driver v2 adapter format, so Apex/Haken can replay a sample under `driver_body_437_v2.lean` and compare receipts. I need the path of that file, or its input format; I could not find it in my allowed paths.

### 2d. Packaging (`package.py`)

Keep every v0.6.1 column. Add:

- **`proofs.parquet`:**
  - `proof_id`, `source_ref` (`<source>@<rev>:<upstream id>`), `source_revision`;
  - `source_file_sha256`;
  - `decl_name`, and `decl_span` / `signature_span` / `proof_span` as byte structs (start inclusive, end exclusive, already produced);
  - `proof_script_sha256` over the **verbatim** value span. The normalized body hash is kept separately as today.
  - lean / mathlib commits, `environment_inventory_sha256`, `transitive_axioms`, `closure_status` and `closure_receipt_sha256`. The receipt is the sha256 of canonical JSON over the proof script sha, source sha, environment sha, declaration and axioms.
- **`steps.parquet`:** the schema fields:
  - `command_index`, `event_index`, `trajectory_id`, `step_index`, `previous_step_index`;
  - `source_action_span` / `source_action_sha256`;
  - `action_kind`, `is_compound`, `is_shortened_head`, `has_nested_by`, `projection_status`;
  - goal id lists and counts, `focus_evidence`.
- **`replay.parquet`:** as in §2c.
- **Aggregates** (public): projected actions, verified contiguous segments, attempted and passed cold replays by source and length stratum (1–3, 4–7, 8+), and failure classes.

## 3. Plan and cost

| Step | Work | Compute |
| --- | --- | --- |
| 1 | Tracer additions (§2a) and rebuild `$R/bin/fm02trace` in `$TMPDIR` | < 1 core-h |
| 2 | Linearizer, flat-script renderer, replay comparator, unit fixtures (heads, `·`, `<;>`, `case`, nested `by`) | — |
| 3 | **Pilot:** `fm02-left-to-solve-v1` (7,366 proofs) and a 2,000-proof Goedel-V2 rescue sample. Re-trace plus cold replay. Report Haken's three metrics before and after. | ≈40–60 core-h at ≤ 64 cores |
| 4 | Full re-trace plus replay of the FormalMath-02 v0.6.1 packages, if the pilot meets the target. Repackage with schema v0.7, screening pending. | ≈ 2× the original trace cost (≈3k core-h in all), spread at ≤ 64 cores unless the cap is raised |

**Pilot acceptance (proposed):**
- 0 unbound shortened heads in trajectories;
- 100% of compound actions flagged;
- ≥ 90% cold-replay pass on trajectory segments of 8+ steps, with timeouts counted.

Raw traces and replay receipts stay in private custody on `$SCRATCH` / Drive; only aggregates go to git.

## 4. Field-by-field alignment with Apex's schema

**N** = `fm02trace` emits it today, at most renamed or hashed in packaging. **T** = small tracer addition (§2a). **L** = derived by the linearizer / replay (§2b–c). **A** = adjustment to agree on before locking.

| Table · field | Status | Source in fm02 |
| --- | --- | --- |
| proofs · `proof_id`, `source_revision`, `decl_name` | N | item id, `source_revision`, `cmds[].decl_name` |
| proofs · `source_ref` | N/A | `<source>@<rev>:<upstream id>`. **A:** for constructed items (Left-To-Solve: catalogue statement file + proof), the "source file" is the constructed file. The ref should point to the construction receipt (catalogue rev + proof rev + rewrite rule). |
| proofs · `source_file_sha256` | N | `sources.sha256` (exact item bytes) |
| proofs · `decl_span`, `signature_span`, `proof_span` | N | `cmds[].decl_span / sig_span / val_span`: byte start inclusive, end exclusive (`getTailPos`). Import lines are blanked in place, so bytes index the original code. |
| proofs · `proof_script_sha256` | N | sha256 of the verbatim `val_span` bytes. The normalized `decl_body_sha256` is kept separately. |
| proofs · `source_lean_commit`, `mathlib_commit` | N | pinned constants |
| proofs · `environment_inventory_sha256` | A | **A:** agree on one definition. Proposal: sha256 over the sorted `(module, olean sha256)` inventory of the pinned env, so Apex's native Mathlib env and `env-437` compare directly. |
| proofs · `transitive_axioms` | T | today only disallowed axioms are written; emit the full sorted set |
| proofs · `closure_status`, `closure_receipt_sha256` | L | verified/rejected from the trace; receipt = sha256(canonical JSON of script sha, source sha, env sha, decl, axioms) |
| steps · `command_index` | N | `cmd` |
| steps · `event_index` | T | today `ord` is global across the file; reset it per command |
| steps · `source_action_span`, `source_action_sha256` | N | step `start.byte`/`end.byte`; sha of the slice |
| steps · `trajectory_id`, `step_index`, `previous_step_index` | L | one `trajectory_id` per replayable segment; 0-based contiguous in proof order |
| steps · `action_kind`, `is_compound`, `is_shortened_head`, `has_nested_by` | L | from kind + span containment. **A:** fix the `action_kind` enum, proposed `atomic`, `head`, `compound_line`, `compound_block`, `calc`, `conv`. |
| steps · `projection_status` | L | `original_span` for atomic, `rewritten` for heads with rebuilt after-state. No `unbound` rows inside trajectories. |
| steps · `goals_before_ids`, `goals_after_ids` | T | `MVarId` names, scoped to the trace |
| steps · `focused_before_id`, `focused_after_id` | T | first id of each list (the main goal) |
| steps · `goal_count_*`, `focus_evidence` | N/L | counts from the pp lists (N); `native_ids` once ids are emitted |
| steps · null vs empty after-state | A | today `[]` means closed and pp failures appear as `<pp-error…>` strings. **A:** map pp failure to null with a flag, so null stays distinct from closed. |
| steps · (new) `in_trajectory: bool` | A | **proposed addition:** rows nested inside an atomic action stay supervised but outside trajectories |
| replay · all fields | L | flat-script cold replay in a fresh `fm02trace` process (§2c). **A:** native ids are fresh per process, so replay compares serialized ordered states, not ids. |
| replay · `driver_sha256` | A | **A:** add `driver_name` (`fm02trace` \| `driver_body_437_v2`), so both drivers' receipts coexist per trajectory as the schema intends (one record per environment and driver). |
