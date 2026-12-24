# Independent FormalMath whole-proof replay

This is the Ribeiro reviewer’s checker for Euler’s bounded replay. The
public tree carries the checker and invented controls. Corpus sources,
capture data, private plan bindings and receipts stay on the authorized
private path. Euler reviews the checker, controls execution under its
existing allocation and returns the complete private receipts. Ribeiro
adjudicates those receipts. A valid whole proof supplies no new action
replay, screening, licensing, admission or release decision.

## Run the invented controls first

```sh
python scripts/formalmath_review/synthetic.py "$LEAN_SYSROOT" "$FRESH_SYNTHETIC_SCRATCH"
```

This tests a linked theorem, unused section instances, an explicit
instance and a polymorphic proposition with its own forall. It checks
detection of a changed hypothesis, an omitted section instance, a valid
proof of the wrong type, a forbidden transitive axiom, an admitted helper,
a compiler failure, a missing evidence binding and a STOP. Controls
exercise theorem projection with warnings treated as errors, both with
and without a declaration docstring.
It uses the same network-free user namespace, fresh processes, read-only
inputs, one Lean thread, kernel trust level zero, 8 GiB address-space cap,
60 CPU-second cap and 65 wall-second cap per call as the real checker.
The per-call deadline is also clipped to the supplied absolute cutoff.
Use Euler's existing outer Slurm/cgroup and stop controls.

## Prepare a private replay

Place the immutable packets in a private directory using the relative
paths in the binding's `plan.packet_sha256`. Confirm the separately
delivered binding digest, then materialize the pinned content locally.

```sh
python scripts/formalmath_review/prepare.py \
  "$BINDINGS_JSON" "$BINDINGS_SHA256" "$PACKETS" "$FRESH_PREP_ROOT"
```

Review the plan before running. In particular, review the committed
original-to-checked byte bindings, statement projections, resolved Lean
release and library revision, library order, closure, dependency lock,
compiler and companion files. Use the runtime supplied by the existing
Euler allocation and the separately delivered companion inventory.
The runner checks exact compiler, lock, inventory and packet bytes and
hashes every mounted loadable companion. The runtime roots must remain
immutable during execution. The plan marks the 90 reference cache-tool
companions optional because they sit outside the pinned mathematical
closure. Any that are present still require exact hashes. The core toolchain
sysroot itself must have been installed from the pinned release and
checked by the executor before the run.

```sh
python scripts/formalmath_review/review.py \
  "$FRESH_PREP_ROOT/plan.json" "$PLAN_SHA256" "$FRESH_PREP_ROOT/blobs" \
  "$PINNED_MATHLIB_ROOT" "$LEAN_SYSROOT" "$FRESH_RECEIPTS" \
  --packets "$PACKETS" --inventory "$COMPANIONS_JSON" \
  --deadline "$AUTHORIZED_UTC_CUTOFF" --stop "$APPLICABLE_VALIDATION_STOP"
```

Use `--case-id` repeatedly for a bounded subset. The first pinned real
case is the previously verified unchanged control and runs before other
cases. A failed control leaves the requested cases inconclusive. Hold or
retry any failed runtime/setup attempt in fresh scratch with the same
pins. A build or environment failure is inconclusive. A successful
comparison reports a structurally different type or a forbidden axiom
as invalid for that obligation. It records original and migrated lanes
separately, including failed intermediate producer evidence in the
original source packets.

## What the checker compares

Each lane builds pinned definitions in order, reviews original dependency
solutions and their named versions separately and exports only a validated
named dependency to the next obligation. Each original/migrated lane
has fresh writable artifacts. A failed original dependency remains
visible even if work can proceed with its independently valid named
counterpart. A failed named binding holds consumers in that lane.

The plan identifies a statement's context and type by exact UTF-8 byte
ranges. Projection `theorem-proposition-domain-v2` retains the original
explicit binders, then adds a theorem that proves `P → True` for the
original return proposition `P`. Its proof is the fixed term
`fun _ => True.intro`. Lean applies its theorem section-variable rules to
this declaration. The reader discards the final witness binder and
recovers its proposition as the original result, retaining all surrounding
binders, universe parameters and dependencies. Check the reference's
transitive axioms separately. The reference theorem is built in its own
environment. It never stages the placeholder or enters the candidate
proof environment. A reference-only compiler option suppresses unused
section-variable warnings from the deliberately constant witness proof
while keeping any original docstring adjacent to the declaration.

The trusted reader verifies the target belongs to the compiled artifact,
then compares exact elaborated types and universe arities, stripping
expression metadata and binder names and standardizing universe
parameter names by position. It compares the candidate's independently
collected axiom set with policy and the producer receipt. Review
metaprogramming and unusual source commands before admitting an input.
The deprecated body-dependent section-variable mode requires separate
review. A projection that fails to build or lacks the witness is held.

The earlier axiom-based reference omitted unused section instances that
Lean includes for a theorem. The `DecidableEq` and `Inhabited` controls
reproduce this difference. Keep the earlier receipts immutable. Before
adjudicating potentially affected cases, repin the plan to this checker
and projection, rerun its controls and compare in fresh scratch.

Return the indexed case receipts, full process logs, preflight and
isolation evidence, and the exact plan and checker digests through the
private route. Failed or unexecuted cases remain visible. The checkout
and the reported evidence do not write to shared storage, train, score
or release anything.

## Invented ordered-goal fixture

Run `python scripts/formalmath_review/goal_fixture.py --output "$FRESH_FIXTURE_JSON"`
to reproduce the producer vectors for Science's section 6 storage rules.
The fixture pins exact ordered arrays, UTF-8 lengths, compact
ASCII-escaped pair identities and the single-goal v1 cross-reference.
It checks invalid counts, UTF-8 and stale identities. The separate
token vectors use fixture-only integer IDs to demonstrate reserved GSEP
boundaries, including two flat-string collision cases and literal
separator-like text. They assign no production tokenizer IDs and do
not revise the historical reader.
