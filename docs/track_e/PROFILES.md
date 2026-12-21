# Current Init and Batteries inventory · 21 December 2026, 05:58 UTC

**Candidate-only inventory.** 3,297 proposed declarations across 92 source files. No new wire offer, benchmark access, tokenizer use, proof adoption or exposure decision. Counts exclude the additional 1,480 arithmetic proposals currently in progress.

## Same-version comparisons

[Init](https://github.com/leanprover/lean4/tree/97c12b4b3a30da846df0acb6ea9bedffa21428ea/src/Init/Data) and [Batteries](https://github.com/leanprover-community/batteries/tree/e8e5cbcdeaa844fd93d3b5cab6b64b05f16d633b/Batteries/Data) under Lean 4.37.0-rc2. Both have Apache-2.0 root grants and matching notices in the selected files. Preserve all author and known assistance metadata. No generation teacher. Source permissions are candidates pending final work-level review. Exact original spans and compiler prefixes retained privately. Fresh names are isolated verification modifications only.

| Cumulative evidence | Init spans | Batteries spans | Init types | Batteries types | Shared types | Union types |
|---|---:|---:|---:|---:|---:|---:|
| Both inspections returned evidence | 2,779 | 504 | 2,741 | 504 | 2 | 3,243 |
| Equal elaborated type, type references and axioms | 2,561 | 478 | 2,524 | 478 | 2 | 3,000 |
| Also stable direct proof references | 2,241 | 319 | 2,208 | 319 | 2 | 2,525 |
| Also agree with compiled owner, type and support | 2,039 | 293 | 2,010 | 293 | 2 | **2,301** |

14 Init error cases are outside the table. Each row is a subset of the preceding row. Never add rows. The paired names are checked in their exact original prefix. Direct constants include generated helpers. The release-module probe independently resolves the declaration, type, references and transitive axioms. Diagnostic restrictions may exclude sound proofs. Earlier display-only or different-version counts do not establish these guarantees. No implicit transfer from a failed proof role to a source or statement role.

## Strict intersection

| Quantity | Init | Batteries | Combined |
|---|---:|---:|---:|
| Modules | 77 | 13 | 90 |
| Whole proof spans | 2,039 | 293 | 2,332 |
| UTF-8 declaration bytes including bodies | 324,656 | 50,141 | 374,797 |
| UTF-8 body bytes | 93,519 | 13,941 | 107,460 |
| Distinct bodies | 1,165 | 231 | 1,385 |
| Distinct type constants | 682 | 303 | 794 |
| Distinct direct proof constants | 2,679 | 843 | 3,072 |
| Internal direct proof links | 913 | 78 | 1,044 |
| Review groups | 1,500 | 213 | 1,703 |

Among the 2,301 strict structural keys, 29 have multiple qualifying members, covering 60 spans. The largest exact group contains three. Looking across the broader inventory adds nine linked lower-confidence members in nine groups. Preserve **2,341 members** together for these keys in any future submission or split, with the nine nonqualifying views ineligible for the strict role. The provisional one-per-type cost is 370,221 declaration bytes including 106,236 body bytes, preferring Init then shorter bodies. This is an accounting view only. Keep all variants and their provenance.

[Accounting code](../../src/lean_corpus/track_e/inventory.py) keeps exact type groups separate from coarser review groups. The latter link identical types or at least 80% Jaccard similarity of type-reference sets transitively. 1,378 combined singletons, largest group 28. Shared constants alone never establish a common origin. The cosmetic surface key ignores the declaration name and normalizes whitespace. It is insufficient for admission. Structural keys include normalized binders and universe parameters, arity and ordered elaborated types. The [proposed independent audit](EXCLUSIONS.md) requires a separately approved snapshot, software and reviewer.

Batteries used 1,008 isolated local calls in 806.41 wall seconds and 2,661.99 CPU seconds. Largest child 450,320 KiB. Another 25 compiled checks used 17.09 CPU seconds. No GPU use. [Producer decisions](STATUS.md) record the earlier Init runs and subsequent additions.

## Expanded current profile · 06:19 UTC

The arithmetic extension covers 1,480 further proposals from 23 disjoint Init modules. 1,223 have stable references locally. 1,088 also agree with the compiled owner. Their 1,074 structural keys share one with the earlier joint inventory. Marginal gain is **1,073 structural keys**. Preserve the earlier numbers above as a separate checkpoint.

| Cumulative evidence | Combined spans | Init types | Batteries types | Shared | Union types | All linked members |
|---|---:|---:|---:|---:|---:|---:|
| Both local checks returned evidence | 4,705 | 4,145 | 504 | 2 | 4,647 | 4,705 |
| Stable local type and axioms | 4,458 | 3,925 | 478 | 2 | 4,401 | 4,459 |
| Also stable local proof references | 3,783 | 3,416 | 319 | 2 | 3,733 | 3,791 |
| Also agree with compiled release | 3,420 | 3,083 | 293 | 2 | **3,374** | **3,431** |

This covers 4,777 proposals in total, including 72 errors outside the comparison. Strict profile members cover 113 modules, 533,831 declaration bytes including 169,187 body bytes, 2,184 distinct body strings, 983 type constants and 4,207 proof constants. 1,871 internal proof links. 44 repeated keys cover 90 qualifying members. The largest exact class has three. Preserve all 11 connected lower-confidence views with their classes and retain their separate use restrictions. The one-per-key accounting view costs 527,240 declaration bytes including 167,349 body bytes. No tokenization has taken place.

**Proposed audit scope.** Use one candidate-side inventory of 3,431 linked records with 3,420 strict roles and 11 context-only members. Keep the remaining records and failed checks outside that request. Do not commit this as a final request until the exposure channels, provenance, authority and snapshot are approved. No protected access. The combined 2,270 broader overlap groups (1,739 singletons, largest 28) provide manual review leads only.

**Runtime.** 2,960 isolated arithmetic inspections took 1,342.85 elapsed seconds, 4,260.05 CPU seconds and peak child RSS 211,092 KiB. Another 78 compiled module queries cost 53.09 CPU seconds. The exact review grouping over all 3,420 strict records took 4.832 seconds under exhaustive pair comparison. The indexed implementation took 0.049–0.059 seconds on five local repetitions with identical sorted membership and digest. This measures the grouping operation only. The index joins identical types and equal reference sets, then scans a shared rare-first token prefix for every distinct reference set. With Jaccard at least 4/5, at most one fifth of each set may be missing from the intersection. Its first shared token must appear in both prefixes of length floor(size/5) + 1. All proposed pairs still undergo the exact comparison. No approximate rejection or lookup truncation.

## Syntax-confirmed profile · 06:28 UTC

The [isolated driver](../../src/lean_corpus/track_e/Boundary.lean) processes the original source through the last selected theorem per file. Read the outer declaration value directly. Unwrap only a scoped `in` command with the same end. A simple value supplies the assignment token range and the proof term. All offsets are half-open UTF-8 byte ranges. Bind statement end to the assignment start, record the token separately, and preserve whitespace between its end and the first proof token. Reject a term that ends before the command. Equations get no simple proof range. Never split on a textual assignment. [Reconciliation](../../src/lean_corpus/track_e/boundary.py) joins the private rows by source span, theorem position, name, declaration and proof bytes.

Across 115 prefixes, 4,702 of 4,705 inspected declarations matched. Three equation-style declarations had a tactic-local assignment. Keep those out of the simple projection. None entered the 3,420 strict rows or their 11 linked views. All 3,431 have syntax-confirmed boundaries. The 3,420 strict proof terms occupy 164,617 bytes, or 169,187 with their leading whitespace. No labels or tokens were generated. The final pass took 67.81 wall seconds and 245.69 CPU seconds with peak child RSS 1,779,868 KiB. Preserve earlier nonmatching runs. [Regression controls](../../tests/test_track_e_boundary.py) include an assignment inside a type, one nested in a proof, a scoped command, UTF-8 names and an equation with no outer assignment.

**Bridge for zahedi.** The current structural keys are local to the [4.37.0-rc2 probe](../../src/lean_corpus/track_e/Inspect.lean), SHA-256 `c622149e8e846afe3650ed6d34ea24722b642c7eb3a55a22e94bb8a540fe5627`. Instantiate universe parameters in order with numeric anonymous names, erase metadata and binder labels, preserve binding flags and de Bruijn indices. Compute SHA-256 on compact UTF-8 JSON of the pair of universe count and Lean `reprStr` of that expression. This representation is version-specific. The consumer's tagged tree has different bytes. Retain exact source spans, file digests, prefixes, imports, toolchain, compiled dependency identities and per-role evidence for independent re-elaboration. Require one pinned comparison serializer for both sides of a future audit. Neither a byte mismatch across formats nor a shared pretty print decides equivalence.

## Dual type audit · 06:32 UTC

[Candidate-side implementation](../../src/lean_corpus/track_e/bridge.py) · [Tagged serializer with MIT notice](../../src/lean_corpus/track_e/Tagged.lean.inc) · [Consumer schema](https://github.com/plumsirawit/learned-variable-recurrence/blob/27795cb/track_d2/Targets.lean) · [Consumer canonical bytes](https://github.com/plumsirawit/learned-variable-recurrence/blob/27795cb/track_d2/release.py)

In one compiled lookup per declaration, validate the owning module, resolved theorem name, permitted transitive axioms, direct type constants, direct proof constants and original producer key. From the same closed type emit the ordered pair of universe arity and tagged tree using D2's constructor encoding. Hash compact JSON in UTF-8 with sorted object keys and no ASCII escaping. Preserve both hashes and the compiled environment privately. Local proof eligibility stays tied to the original fresh-name receipts. A change in the grouping in either direction stops this check.

A synthetic pair varying only binder and universe names agreed. Changing binder visibility or numeric literals produced different keys. With explicitly public declarations the six controls gave five keys. The synthetic constant `True` has D2 digest `3b715ac1f9c94757785a4a071a4e132f39020a804c09fe82d1e61651b0ee8bbb`. Compare only under the pinned environment. [Tests](../../tests/test_track_e_bridge.py) also reject altered local identity, component splits and merges.

**Result.** The full 3,420 strict records retain exactly the same partition into 3,374 classes. 292 isolated calls took 28.73 seconds elapsed, 194.50 CPU seconds and 624,352 KiB peak child RSS. The 11 context-only members keep their lower evidence. This tests D2's serialization format locally. There has been no independent consumer replay of these candidates, no protected comparison and no claim about other Lean versions. Benchmark screening would still require a single approved implementation, both snapshots, independent coverage, provenance and review.
