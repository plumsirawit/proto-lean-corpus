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

This uses a linked theorem as a positive control and checks detection of
a valid proof of the wrong type, a forbidden transitive axiom, an admitted
helper, a compiler failure, a missing evidence binding and a STOP.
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

The plan identifies a statement's context and type by exact UTF-8
byte ranges. The checker compiles a standalone reference declaration of
that type in a separate environment, discarding the original statement
placeholder. Any context scopes are closed with the original closing
lines. An irrelevant alias after the placeholder is outside the type
projection. The generated reference declaration never enters the proof
environment. Candidate proof bytes are compiled separately. A trusted
reader verifies the declared artifact and extracts its exact elaborated
expression and universe arity, stripping only expression metadata and
binder names and standardizing universe parameter names by position.
It independently traverses transitive axioms from the compiled theorem
and compares them to the policy and the producer's recorded set. Review
metaprogramming and unusual source commands before admitting an input
to this checker.

Return the indexed case receipts, full process logs, preflight and
isolation evidence, and the exact plan and checker digests through the
private route. Failed or unexecuted cases remain visible. The checkout
and the reported evidence do not write to shared storage, train, score
or release anything.
