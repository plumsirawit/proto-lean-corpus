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
