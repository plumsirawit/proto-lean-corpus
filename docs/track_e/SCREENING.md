# Candidate digest handoff · zahedi-screen/2

[Consumer request](https://github.com/plumsirawit/learned-variable-recurrence/blob/49400ae/reports/track_e/SCREENING.md) · [Policy](EXCLUSIONS.md) · [Projection](../../src/lean_corpus/track_e/projection.py) · [Encoding](../../src/lean_corpus/track_e/sidecar.py)

One gzip member with one canonical UTF-8 JSON object per line, sorted by handle. No BOM. Each line ends in LF. Hash the compressed and uncompressed byte streams separately. Use the private manifest and public digest pins before ingestion. No proofs, statements, names, raw types, credentials or benchmark records in this digest route. The role is a request for screening only. Never concatenate this material with a student stream. Standard track-e/v1 admission remains separate.

## Field mapping

Each digest below is lowercase SHA-256 of compact sorted-key JSON, UTF-8 without ASCII escaping. Opaque handles are 32 random bytes encoded as lowercase hex.

| Key | Meaning |
|---|---|
| handle | Unique candidate handle persisted privately before comparison |
| family | Review unit for exact type equality in this batch. Preserve all linked context. Broader near and provenance matches remain for the custodian. |
| role | `proof_supervision` or `context_only`. A context member never receives proof eligibility. |
| binding | Commits to the exact staging digest, record, family, role, handle, features, source review, context, environment, dependency and evidence pins and producer software |
| surface | Array of NFC syntax leaves after the declaration name and before the outer assignment, hashed as one array. Exact non-whitespace coverage required. |
| structural | Hash of the pair of universe arity and [tagged D2 type](PROFILES.md#dual-type-audit--0632-utc) |
| windows | Sorted distinct hashes of each five-leaf subarray. Short nonempty sequences have one window. |
| subtrees | Sorted distinct hashes of each tagged expression subtree with 3 through 32 expression nodes. No arity wrapper on individual subtrees. |
| name_hash | Hash of the qualified Lean name as a JSON string |
| dependencies | Sorted distinct hashes of direct type and proof constant names as JSON strings. These are direct references, not a transitive closure. |
| origins | Two hashes in order. First the array of repository slug, exact revision and module locator. Then the array of revision, locator and UTF-8 declaration offsets. Init uses source paths, Batteries uses the relative dotted data module. |
| source_review | Commitment to root grant, per-file review and notice, explicit permission evidence and teacher field |
| environment | Exact release or project profile digest |

The projection checks every private row against its original syntax and receipt. Both isolated passes must agree across all members. For context-only views the exact local type must join one of the strict classes. No inherited proof or support credit. The raw material, crosswalk and additional provenance are retained on ribeiro. No known benchmark provenance in these source selections. Source-level checks alone do not establish benchmark independence. Resolve missing evidence conservatively, retaining the remaining eligible groups.

## Initial cohorts

Both cohorts use Lean 4.37.0-rc2 at [97c12b4](https://github.com/leanprover/lean4/tree/97c12b4b3a30da846df0acb6ea9bedffa21428ea). The first includes [Batteries e8e5cbc](https://github.com/leanprover-community/batteries/tree/e8e5cbcdeaa844fd93d3b5cab6b64b05f16d633b). Apache-2.0 candidate grants and scoped notices are retained privately. Original formal artifacts only. No commissioned proof alternatives. The first has 3,360 distinct syntax keys and 3,374 structural types. The separate range inventory has 823 syntax keys and 817 structural types. No grouping or admission by syntax key alone.

296 initial prefix checks took 173.369 wall seconds, 847.39 CPU seconds and peak child RSS 1,805,672 KiB. The range cohort took 44 checks, 37.465 wall seconds, 197.79 CPU seconds and peak child RSS 1,070,040 KiB. No GPU. [Prefix observation](../../src/lean_corpus/track_e/Prefix.lean) is a distinct offline test of action states. The digest channel has no actions, proof text, goal displays or trace receipts.

## Separate proof intake

The private rehearsal binds each screening handle to its original evidence digest, family and role. Every strict member has one draft example, an audit row, revision and file notice, Lean environment and verification evidence. Context-only members have a null example ID and remain in the crosswalk. Preserve these dispositions when applying custodian results. Restrict any subsequent projection to the cleared scope and check the resulting joins again.

The three original parent tables are for reconstruction only. Their source prefixes can contain comments and their problem templates include a proof placeholder. Neither is student input. Draft proof views use only the exact UTF-8 declaration through its outer assignment and the original proof bytes. Neither screening fields nor diagnostic traces appear in these two spans. The private manifest format is `track-e/private-preflight-1`. All draft audit records have `permitted_use=none`, `split=quarantine` and `exclusion=pending`. A later track-e/v1 offer requires a distinct manifest. Never activate a draft in place.

## Mathlib cohorts

Use the same digest schema with source slug `leanprover-community/mathlib4` and repository-relative `Mathlib/….lean` paths without spaces. Each environment binds the D2 source revision, Lean toolchain, dependency lock and compiled library inventory. Different incremental builds have separate environment hashes. A compatible tagged type can identify a potential repeat across inventories. It does not establish identical proof support or permission to substitute contexts.
