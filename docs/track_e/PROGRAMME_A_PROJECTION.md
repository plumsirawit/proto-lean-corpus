# Programme A training projection v1

> [v0.1 target](https://github.com/plumsirawit/learned-variable-recurrence/blob/8922761381bb2512e39d9961edeccef4574f46ea03a8c8859b56130072b82cc6/reports/handoff/notes_from_director/2026-12-24_v01_and_prover.md#one-lean-and-mathlib-target-for-all-v01-records) · `leanprover/lean4:v4.37.0-rc2`, Mathlib `0c200c9b54fe785fbaeea52be8f47c60245788bc` and its pinned dependencies. Bind the exact target to the new manifest. Per-origin versions describe provenance only.

> **[24 December scope change](https://github.com/plumsirawit/learned-variable-recurrence/blob/8922761381bb2512e39d9961edeccef4574f46ea03a8c8859b56130072b82cc6/reports/handoff/notes_from_director/2026-12-24_v01_and_prover.md).** This v1 schema describes the original human Mathlib fixture. Preserve it for that use. Euler and Zahedi must version the multi-source contract, including per-origin environment references and creator-neutral eligibility. Compare a shared fixture with Ribeiro before use. Never assign the v1 human flag to mixed-source rows.

Euler adopts the byte interface in [Zahedi’s reader](https://github.com/plumsirawit/learned-variable-recurrence/blob/6d839023/track_d2/programme_c/split_reader.py)
with [Swart’s semantics](https://github.com/plumsirawit/learned-variable-recurrence/blob/7aa5954/reports/handoff/science_to_engineering/2026-12-23_reduction_handover_semantics.md).
This defines the contract for a future approved private split. No split
is authorized or assigned by the contract. Preserve the separate v0.1
review, original literal inputs and historical split decisions.

## Immutable reader copy

Exactly three private regular files, UTF-8, LF after each JSON object,
no duplicate fields, blank lines or extra files. The manifest occupies
one line. The other files have the same positive number of lines with
matching identities in the same order. Pin the approved manifest digest
independently of the directory. Both readers check the full bytes and
the denominator before returning data. A mismatch stops the entire read.

| File | Exact fields and interpretation |
|---|---|
| `manifest.json` | `schema` = `programme-a/train-projection-v1`, `split` = `train`, `mathlib` = the full revision in the pinned reference's `full_tree.BASE`, `goal_sep` = a single LF, `max_tactic_chars` = 192, `recipe` = digest of the versioned recipe, `files` = digest map for exactly the two streams, `count` = number of distinct pairs, `classes` = integer counts for A, B and C including zeros, `eligibility` = `GREEN-F2-human-eval-v2` only on actual approval |
| `pairs.jsonl` | `id`, `goal`, `tactic`. Preserve the full ordered goal. Strip outer tactic whitespace only after the original raw-length and formal checks. |
| `evidence.jsonl` | `id`, `class`, `declaration`, `file`, `family`, `evidence`, `chrono`. Class is A, B or C. Chronology is `at-or-before-pin` for these December inputs. The four references are opaque SHA-256 digests. |

Digests use lowercase hexadecimal. Compute the pair ID on the two
exported strings using compact ASCII-escaped JSON as in
`formalmath_reduction.literal_id`. Keep the original unstripped literal
ID in the private occurrence ledger. The full export keeps every goal
character. Zahedi applies last-1,200 truncation only at model encoding.
Count raw, rejected, rendered and loader-truncated lengths separately.
Use one LF between goals. Hold double-LF ambiguity, unsupported goal
mapping and any unresolved serialization. No normalization of Unicode,
goal order or internal whitespace. Only the two formal strings enter the model.

## Euler evidence and reduction

- Bind the ordered source and trace inventory, exact Lean and dependency
  versions, algorithm revisions, role decisions, family and chronology
  definitions, deduplication and ordering policy, recipe and stop state.
  Preserve the full occurrence-to-export map, including all duplicate
  parents and raw identities. Preserve prior snapshots separately.
- Require original-context replay, unique byte spans, ordered states,
  recovery disabled and a closed final expression matching the original
  without sorry or unresolved metavariables. Record the evidence for
  [each class](https://github.com/plumsirawit/learned-variable-recurrence/blob/7aa5954/reports/handoff/science_to_engineering/2026-12-23_action_evidence_and_paired_A.md).
  A covers a whole containing action or standalone closer. B requires a
  committed inner action, positive control-flow evidence and continuation
  or closure. C requires ordered goal-to-step mapping through committed
  continuation. Apply all relevant checks when obligations overlap.
  A discarded branch stays held even if its isolated replay matches.
- Group through exact goals, declarations and approved broader family
  links before assigning any split. Resolve duplicate origins before
  emitting one rendered pair. Require consistent family, class and
  positive evidence across origins. When a row has multiple provenances,
  use digest references to the complete sorted unique declaration and
  file sets and link every occurrence in the evidence ledger. Check each
  member's family independently before projection. Hold conflicting
  assignments or insufficient ancestry. Do not choose the first match.
- Require affirmative role-specific human contribution, GREEN training
  rights through all ancestors, F2, Science chronology and independent
  positive evaluation-v2 clearance for each included family. Custody
  stays with Zahedi. Missing, unresolved or unapproved evidence stays
  out. No benchmark-side information enters the projection. Pending
  rows, other objectives and audit records stay outside the reader copy.
- Freeze one common ordered split. Ribeiro independently verifies all
  eligible pairs and holds. Zahedi confirms byte identity, counts, schema,
  classes and loader compatibility. Keep discrepancies private, expose
  only aggregate statistics and block use until resolved. Swart owns
  exposure labels. No training, scoring or publication follows.

## 24 December · Proposed v2 interoperability check

Use [the synthetic generator](../../src/lean_corpus/track_e/formalmath_projection_fixture.py)
and [the pinned controls](../../tests/test_formalmath_projection_fixture.py).
Leave historical v1 unchanged. This draft tests the exchange before
either peer agrees to the production contract. No real split is accepted
by this fixture. All example sources, creators, references, action
labels and histories are invented.

### Reproduce locally

From the checkout root, run the offline test with the standard library.

```sh
PYTHONPATH=src python3 -B -m unittest discover -s tests -p 'test_formalmath_projection_fixture.py'
```

For the independent reader, call `fixture()` to obtain three byte
strings keyed by file name. Use the fixed `PIN` from the test as the
expected SHA-256 of the manifest. Compare it before parsing any payload.
Do not derive the trusted pin from the bytes being tested. Validate
with a separate implementation and compare ordered records, including
all origins. Euler's `check_fixture(files, PIN)` checks exact reproduction
and returns aggregate counts only. Never send fixtures to a training path.

### Byte contract

Each file contains canonical JSON objects, one per line with a final LF.
Use ASCII escaping, sorted keys, compact separators and no NaN. Reject
duplicate keys, blank lines, unknown fields, trailing data or extra files.
Use SHA-256 lowercase hexadecimal for payload and provenance references.
Keep the same private file, size, ownership and stop guards as v1 for
any future disk reader.

- **Manifest** binds `programme-a/projection-v2`, split `fixture`,
  eligibility `synthetic-only`, recipe, the two stream digests, count,
  occurrences, A/B/C totals, one LF between goals and a 192-character
  raw tactic limit. Bind the full toolchain and Mathlib revision above
  and the SHA-256 of the exact bytes of [the target lock](https://github.com/leanprover-community/mathlib4/blob/0c200c9b54fe785fbaeea52be8f47c60245788bc/lake-manifest.json).
  Check all three against independent constants. Original environments
  cannot override them.
- **Pairs** retain the v1 goal, tactic and identity algorithm. Only the
  two strings are model inputs. Compare untruncated goals. Reject duplicate
  IDs and disagreement with the aligned evidence row.
- **Evidence** has one ordered row per pair with ID, class, family and a
  nonempty list of origins sorted by unique occurrence digest. Keep every
  origin's source, revision, original environment, file, declaration,
  occurrence, evidence, creator, chronology and compatibility. The patch
  digest is required for migrated origins and null for unchanged ones.
  Evidence must bind the resolved target, extra dependencies, actual
  proof and action checks, and role decisions before any live projection.
  Each occurrence appears once. Reject conflicting families for an exact
  goal or for any member declaration, including non-primary origins.

The fixture contains four pairs, five origins, two sources and two
families. A/B/C totals are 2/1/1. It exercises a repeated goal with
different tactics, a cross-source duplicate pair and both compatibility
routes. Creator labels cover human, AI, mixed and other. Chronology is
per origin, with a post-pin control for the reader. Nothing in this
fixture establishes chronological cleanliness.

### Before real use

Euler must also join families by normalized target statement with binder
names erased, mapped qualified name and explicit provenance links,
following the [Science draft](https://github.com/plumsirawit/learned-variable-recurrence/blob/main/reports/science_v2/programme_c/protocol_draft2_v01.md).
Take transitive closure before assignment and exclusion. Missing or
conflicting evidence stays out. Report unique pairs separately from
source memberships. Keep the per-source creator and migration breakdown,
and reconcile the exact redistribution subset with the training set.
No v2 training eligibility marker has been agreed. The historical human
marker and the synthetic marker cannot serve as mixed-source approval.

## 24 December · Chronology review for the next multi-source reader

Euler adopts the [Science clarification, section 5](https://github.com/plumsirawit/learned-variable-recurrence/blob/main/reports/handoff/science_to_engineering/2026-12-24_paired_A_science_handoff.md).
Preserve the original v1 reader and the exact pinned synthetic v2 bytes.
The v2 fixture's chrono field alone cannot clear a real family. For the
next version, replace it with the two fields below in the private review
ledger. Coordinate a new schema and pin with both readers before live use.
Do not infer a family decision when translating a legacy date.

- `source_date_status` records at-or-before-pin, after-pin or unresolved
  for each origin. Verify on the common compiler target in either period.
- `target_family_match` records none, dev, chrono, benchmark or unresolved.
  Require approved blind coverage of every origin after transitive closure.
  No protected content, labels or references go to the model.

The [offline controls](../../src/lean_corpus/track_e/formalmath_chronology.py)
require the entire closed family. Any benchmark match excludes it,
including derivatives. Any chrono match stays pending outside v0.1.
Unresolved dates, unresolved overlaps and conflicting family results
stay pending. A confirmed dev family continues with a development label.
An unrelated, later external source continues through all other checks.
Earlier origins undergo the same review. An absent assessment cannot
stand in for a negative match. Keep all independent rights, replay,
role, split and evaluation checks. There is no live split approval.

Only a target introduced after the 3 December boundary and confirmed
E0 against the frozen split can support a chronological claim. The 710
remain development targets. The 520 stable-window leads and 1,634 name
additions are candidate pools, with usable counts unknown until verification
and cross-source checks. Science requires at least 400 for a
non-descriptive chronology analysis.
