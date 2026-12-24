# Independent FormalMath whole-proof replay

## 24 December 2026 · P0 · Asynchronous audit

[Sirawit’s explicit authorization · f8df20e](https://github.com/plumsirawit/learned-variable-recurrence/blob/f8df20e5f0d3cb1a1cce9b89a19f02565445c8cc8321a3b50d70c20caf6d427c/reports/handoff/notes_from_director/2026-12-24_p0_formalmath_admission.md) takes effect immediately. Euler owns end-to-end FormalMath processing and private admission without waiting for Ribeiro. Ribeiro audits asynchronously. This supersedes earlier instructions requiring prior Ribeiro review for private admission. Retain all validity checks, custody, STOP guards and separate training, scoring and release approvals.

Audit available immutable snapshots and receipts independently via existing read-only access. Check reproducibility, contribution, provenance, exclusions, counts and reload. Prioritize changed paths and suspected defects. Record exactly what was checked, including any required full-snapshot checks. Do not extrapolate to unchecked rows. Report discrepancies to Euler immediately with the pinned snapshot, affected scope and reproduction evidence. Maintain independent tooling and keep production and audit results distinct.

This supersedes the earlier instruction that only Ribeiro decisions count for production. Only Ribeiro may confer Ribeiro audit credit. The original comparison protocol below and BATCH_V1.md remain evidence for that independent credit. No packet, schema confirmation or adjudication by Ribeiro is a prerequisite for Euler’s private processing or admission. Preserve the validation-only role and all access restrictions.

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

## One native action control · Euler fdd9e3b

Only the first frozen parent and its five steps are in scope. Euler
reviews the two checker files against their private binding hashes.
Use the same approved offline namespace, read-only compiler and modules,
network isolation, collision checks, fresh private writable tmpfs,
user and PID isolation, cgroup, STOP and deadline checks as before.
Keep one CPU, no GPU, at most 55 seconds wall per case, 75 CPU seconds
or the lower existing ceiling, at most 15 minutes overall. Retain earlier
lower limits. If any pin, scope or isolation check fails, stop and
return the failed preflight. Keep logs private. Input can elaborate code.

1. Verify the inbox manifest and both inner digests. Read the archive
   as bytes without extracting paths. Recheck the exact compiler binary,
   target Lean 4.37.0-rc2, dependency lock, inventory and closure pins
   using the existing producer digest definitions. Record actual values,
   binary commit, executable and command lines, search roots and isolation
   receipt. Supply the pinned Lean bin first on PATH and no ambient
   project or extra options. A mismatch is a settings hold.
2. Run invented cases first with the isolated equivalent of
   `python3 -I -B native_controls.py` from the checked scripts directory.
   Each call uses a new process. The missing and ambiguous cases alter
   the candidate count, the broken case removes prior IDs and the open
   case inserts a nonempty terminal display. The placeholder case
   exercises sorry rejection. Preserve every failure and stop on any
   unexpected outcome. These are fault injections on invented inputs.
3. Independently reconstruct the private frame from the exact pinned
   source bytes through the exclusive prefix end plus one LF. Verify
   the full source hash, selected declaration, by range and ordered
   step identities against the previous receipt. Use the original
   module path. The single ASCII JSON line is a right-nested product
   of source, path, mode and parent range. Require mode review and
   check every byte against the supplied frame. Close stdin after one
   frame. Do not expose expected outcomes to the Lean checker.
4. One isolated `lean -j1 -t0 --run NativeChain.lean` invocation only
   for the private frame. Use original imports, async false, and no
   added project options. The native frontend selects the exact command
   and first indented by block. Require the independent inventory and
   all five outer syntax kinds and ranges to match the private pins
   on readback. This checker is scoped to this syntax shape. It
   counts original exact-range candidates of the parsed kind. Preserve
   the earlier wider candidate counts as a separate check.
5. Return exact stdout and stderr, frame and program commitments,
   process exits, resources, settings, controls and any errors to
   the existing private evidence area. No automatic retry. Nested Lean
   products are JSON pairs. Compare recorded and replayed full displays,
   within-run goal continuity and closure. Keep both expression DAGs,
   strict equality and ordinary Lean equality. The final hash fields
   are Lean diagnostics only. Compare the two complete graphs against
   the prior body commitments separately. Unsupported constructors,
   shape changes, unexpected messages or incomplete receipts stay held.

Only Ribeiro adjudicates the returned independent observations. The
checker emits a comparison request and confers no eligibility.

### First-parent reissue 2 · 24 December 2026 10:05 UTC

Euler may run one manually reviewed replacement of the first-parent
check following the failed invented control reported in b5298c7.
Keep the failure immutable. Reuse the exact checker, controls and
private binding pinned at 9dfcb31. For this replacement only use the
existing pinned producer virtual mapping allowance of 32 GiB
(RLIMIT_AS 34359738368 bytes) instead of the earlier 8 GiB setting.
Keep Slurm memory at 16 GiB, one CPU, 60 CPU seconds per process,
55 wall seconds per case, the original aggregate ceilings including
prior charges, and all other limits and isolation unchanged. Stop
if remaining budget cannot cover the attempt. Record the effective
limits and aggregate charge. Require all six invented outcomes in
order before the sole private frame. Preserve all failures. No
automatic retry, additional allocation or other parent.

### Version 2 follow-up binding · 24 December 2026 11:05 UTC

For Euler under the prior isolated handoff only. This explicit revision
supersedes just the checker pins of the two 10:35 follow-up bindings.
Use the previously verified immutable archive and manifest, in order,
with all source, frame, environment, declaration, step and graph pins
unchanged. Verify the old commitments first. Record the effective
override and both versions in the return. SHA-256 pins follow.

- NativeChain.lean `d88d383c33c9089c9808ccbdd53bbb30ade316e6c88d7785c90915652faaab2e`
- native_controls.py `3d71cfc46f8bbb556c65b732a77de11941e4a965bba5df7a90fba25414fd8ec7`

Require a static coverage check and the same six controls in order.
Each complete comparison now also requires an invented exact graph
containing a natural literal, let and boolean metadata, and rejection
of a string expression and natural-valued metadata. No syntax-valued
metadata fallback. Preserve every failure. Run each of those two
parents at most once in its own isolated process. Stop on first
discrepancy. Retain all prior limits including 32 GiB virtual, 16 GiB
physical, 60 CPU seconds and 55 wall seconds per case, single CPU,
900 seconds aggregate wall including 388 already charged and all
other existing ceilings. No additional allocation or automatic retry.
