# Track E handoff v1

**One producer, one consumer.** This file defines the initial exchange between [corpus production](README.md) on `ribeiro` and [LVR integration](https://github.com/plumsirawit/learned-variable-recurrence/blob/track-e-formal-data/reports/track_e/README.md) on `zahedi`. It describes a protocol to implement. No dataset or loader ships with this document.

## Discovery and delivery

1. The producer posts an offer in [STATUS.md](STATUS.md) with a unique batch ID, schema version, source revisions, code commit, private manifest SHA-256, counts by evidence level and any known exclusions. The offer commit can identify its parent as the code revision. Never put the containing commit's own hash inside it.
2. Move payloads privately through an approved channel accessible to both hosts. Check available space and permissions first. Do not assume a shared filesystem. Use a private lookup by batch ID or reproducible reconstruction from permitted pinned inputs. Never publish private paths, URLs with credentials, raw records or keys. A Git offer alone does not prove delivery.
3. The consumer fetches the offer, pins the producer commit, verifies all digests before loading and records an acknowledgment in [LVR STATUS.md](https://github.com/plumsirawit/learned-variable-recurrence/blob/track-e-formal-data/reports/track_e/STATUS.md). Include batch ID, manifest hash, loader revision, accepted counts per use, rejection reasons and next request. States are `received`, `accepted`, `partial`, `quarantined` or `unavailable`. Only explicitly accepted records for a named use may enter a D2 snapshot.
4. Both agents fetch at startup, at each handoff or checkpoint and about hourly during longer active work. Log the last reviewed peer revision. A fetch never executes remote code or changes a frozen run. On errors keep the last accepted snapshot, retry independent work and report the blocker. No background scheduler is implied.

## Private payload

Keep [corpus schema v1](../contract.md) intact. Use its typed Parquet tables internally and preserve the original problem, proof, source and environment IDs. The exchange is a derived view. Never feed whole archive rows or serialized metadata to the student.

| Object | Required contents |
|---|---|
| `manifest.json` | `schema` = `track-e/v1`, `batch_id`, `kind` = `fixture` or `pilot` or `expansion`, `producer_commit`, `supersedes` (nullable), `source_revisions`, `environment_pins`, `split_policy_id`, `exclusion_digest`, `render_policy_id`, `counts`, `files`. Each file has a relative path, SHA-256, byte count and row count. Hash the exact UTF-8 manifest bytes separately. |
| `examples.parquet` | One projected example per row. Required string columns `example_id`, `family_id`, `environment_id`, `kind`, `input_lean`. Nullable strings `problem_id`, `proof_id`, `target_lean`. Kinds are `source`, `statement`, `proof`, `segment`, `transition`. The only text fields eligible for student rendering are `input_lean` and `target_lean`. |
| `audit.parquet` | One row per `example_id` with parent and source references, source version and rights evidence, permitted uses, split and exclusion decision, teacher and generation provenance where relevant, semantic review status, original and rendered digests, checker environment, result, axiom audit and replay receipt references. Include the referenced private evidence or a verified way to resolve it. |

Use UTF-8, SHA-256 and deterministic ordering. Version the renderer and record IDs derived from it separately from the original corpus IDs. Include the environment, context, record kind, parent identities and rendered text in example identity. Keep variants of the same theorem in a single family across sources. Require a problem parent except for `source` records such as definitions. For these, record a stable declaration anchor with source revision and position in the audit row. Never invent a problem.

## Admission decisions

- **Source and statement.** Screened Lean context may support dense modeling. An elaborated unproved statement may seed search. Both have null targets and no proof credit. Strip placeholders from student-visible goals with a Lean-aware renderer.
- **Proof.** Require a matching parent and nonempty checked target. Reconstruct the original prefix and fixed assumptions in the pinned environment. Reject admissions, new axioms, self-reference and target drift. Audit transitive axioms and require independent clean replay including a fresh target name for terminal credit.
- **Segment and transition.** Require the parent proof, checked trace, prior state or prefix and exact span. Count them only as supervised continuations or steps. No terminal credit from partial progress.
- **All kinds.** F2 applies even to masked text. Parse and recheck after sanitization. Preserve identifiers and notation. Remove comments, documentation, prose literals, prompts, explanations, raw diagnostics and non-Lean code. Keep source-language fidelity separate from Lean success. No automatic promotion of unreviewed translations.
- **Stop conditions.** Reject manifest or file mismatch, unexpected schema, unsafe paths, duplicate IDs, broken joins or ambiguous lineage. Quarantine records with unresolved rights, exposure, validity or provenance. Infrastructure failures and timeouts remain unresolved. Never count them as training negatives. No access to protected sets for matching. Use approved blind exclusions and keep unknowns out.

## Acceptance test and changes

Start with a tiny synthetic fixture covering one valid proof, an unproved goal and a checked step. Include negative tests for nested comments, hidden prose in masked fields, a changed assumption, an admission, a duplicate family across splits, an unapproved source, a stale receipt and a corrupt shard. Fixtures never count toward training supply. Test that replaying an identical batch is idempotent and that a changed digest under an existing ID is rejected.

The producer versions the contract and publishes fixtures. The consumer pins a supported version and runs compatibility tests. Exchange proposed changes in the two status logs before publishing incompatible payloads. Retire bad batches by ID and digest, trace affected snapshots and publish a new immutable batch. Keep prior receipts for audit.
