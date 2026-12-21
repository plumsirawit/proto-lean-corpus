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

## Frozen staging and separate range pilot · 06:43 UTC

Zahedi [reproduced the synthetic control](https://github.com/plumsirawit/learned-variable-recurrence/blob/bf907ea/reports/track_d2/night/type_control.json) and agreed to stage 3,431 linked records. The private 6,324,241-byte staging manifest has SHA-256 `607d8dc6b84e95541786b7d614f9d6bb93fb678369711cbf7d16ab9230f5a410`. Re-read the manifest and checked its source profile hashes, prior evidence, 3,431 syntax ranges, 3,420 dual keys and scope digest. The other 11 records are context only. No submission or protected comparison. Final audit inputs still need the independent protocol, rights review, rendering and approval.

Separately measured 11 further pinned Init files covering polymorphic ranges, slices, list-to-array conversion, dyadic arithmetic and elementary bit operations. Each has matching Apache-2.0 candidate evidence. Of 1,252 proposals, 14 failed, five had type or axiom disagreement and 150 showed unstable support. The remaining 1,083 stable local pairs gave 823 compiled matches, 258 support disagreements and two unresolved lookups. All 1,238 surviving original records had simple outer assignments. The 823 strict spans have 817 distinct types, 374 body strings and 39,578 body bytes. Both encodings agreed, with zero shared exact types with the staged profile. This does not demonstrate independent mathematical families or absence of near duplicates.

For planning only, both inventories together have **4,243 strict spans, 4,191 structural types**, 2,551 body strings and 208,765 body bytes. They occupy 124 modules. The original audited scope is unchanged. This second measurement has no grant or approved audit request. No tokens counted toward v6.

The 2,504 local checks took 568.66 wall seconds and 6,177.60 CPU seconds, peak child RSS 210,452 KiB. The 98 successful module checks used 63.58 CPU seconds. Four failed queries, including two before fallback to individual requests, lack CPU measurements. Eleven syntax checks used 40.73 CPU seconds, and 60 dual encoding checks used 39.26 CPU seconds over 6.10 seconds. No GPU.

## First subject slices · 06:43 UTC

[Zahedi request](https://github.com/plumsirawit/learned-variable-recurrence/blob/bf907ea/reports/track_d2/night/COVERAGE.md). Use the current original profile inputs before strict compiled filtering. For each available area take the first 100 distinct locally stable types with simple syntax, Init before Batteries and then ascending file path and start byte. Deduplicate inside each slice. The results do not extend the staged audit. No exact type repeats between the three samples. No comparison with D2 training rows or protected material.

| Area sampled | Distinct local types available | Strict / 100 | Changed support | Distinct strict bodies | Median / total strict body bytes | Observed strict chains | Multi-step | Steps | Trace CPU seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Integer GCD | 181 in number theory pool | 97 | 3 | 71 | 46 / 4,410 | 59 | 1 | 60 | 3.69 |
| Finite counting, permutation and pairwise lemmas | 183 | 96 | 4 | 71 | 40.5 / 4,821 | 62 | 30 | 103 | 14.97 |
| Rational arithmetic | 110 | 96 | 4 | 64 | 32 / 6,044 | 52 | 11 | 73 | 7.95 |

The first pool included integer GCD and natural coprimality, divisibility and LCM. Integer GCD alone filled the first 100. The finite pool uses list, array and vector modules for counts, permutations and pairwise properties. Five files filled its sample. Rational arithmetic is a narrow proxy. No eligible abstract field theory or geometry slice under these strict gates yet. The geometry sample remains under source review. Preserve the Apache-2.0 license and author notices. No new direct generation.

For the full 100 local records per row, body counts were 73, 74 and 68 with median bytes 46, 41 and 32 and totals 4,555, 5,215 and 6,658. The 11 support differences have matching signatures. No separate original-project-only role has been established. Keep those cases out of the strict results. Costs are incremental trace costs only. Local and compiled checks belong to their original profiles.

Two isolated passes over seven prefixes produced identical event records in 8.13 elapsed seconds, peak child RSS 1,008,500 KiB. Adapted [D2's MIT observer](https://github.com/plumsirawit/learned-variable-recurrence/blob/bf907ea/track_d2/Transitions.lean) for the file mount, main module and EOF handling. On a synthetic control one constructor created two goals and two focused actions closed them. For real records require the exact outer proof range, theorem name and axioms, then continuous goal identifiers and displays, action byte coverage through the end and a closed final state. Reject gaps, ambiguous outcomes, inactive steps and unexpected action text. These are **observed chains**. Independent replay with subsequent proof text withheld and student-surface review remain pending. No transition exports. Prioritize the finite sample for this next check, then seek less concentrated number theory and original field and geometry sources.

## Answer-withheld replay · 15:42 UTC

[Zahedi request](https://github.com/plumsirawit/learned-variable-recurrence/blob/e5c68e7/reports/track_e/STATUS.md). In a fresh networkless Lean process per action, pass only the original byte prefix before the action followed by a no-op `skip`. Match its canonical tactic node, declaration name and exact byte start. Compare its incoming goal count and full goal display to the earlier trace. Require a single matching observation. The later proof text never enters that process as part of the task. Unsolved goals on a diagnostic prefix are expected. This checks observed states, gives no terminal proof credit and does not authorize a student-visible transition. The toolchain and imported libraries remain the pinned release.

| Multi-step slice | Chains fully matched | Matched boundaries | Failed | Unresolved | Wall seconds | CPU seconds |
|---|---:|---:|---:|---:|---:|---:|
| Finite counting and pairwise properties | 30/30 | 71/71 | 0 | 0 | 11.106 | 84.13 |
| Number theory across modules | 6/6 | 17/17 | 0 | 0 | 2.410 | 18.25 |
| Rational arithmetic | 11/11 | 32/32 | 0 | 0 | 10.274 | 69.30 |

The new number theory sample cycles through four source files in path order, taking one distinct locally stable type per file per round in byte order until 100. The sample includes 40 integer GCD, 40 natural LCM, 14 coprimality and six divisibility records. Forty repeat the earlier path-ordered sample. Of 100, 95 also match compiled support. The strict subset has 76 distinct proof bodies, median length 46 bytes, 5,955 total body bytes, 47 term proofs and 48 observed chains with 59 steps. Two initial trace passes matched in 2.96 seconds total, 9.87 CPU seconds. This sample replaces the single-file estimate for planning. Keep rational arithmetic separate from abstract fields.

The 120 probes used no GPU. Largest child RSS was 997,944 KiB. Controls observed goal counts of one, two and one. All observations stay private. No proof traces, protected queries, exposure decisions or changes to the primary inventory.

## Full multistep replay · 16:07 UTC

Two isolated observations agreed across 248 prefix groups of at most 16 targets each. Of 4,243 strict candidates, 2,892 open with `by`. Of these, 2,670 had complete action chains and 222 failed the additional action filters. Unchanged or inconsistent goal displays and excluded surface syntax are insufficient transition evidence. Keep these failures separate from whole-proof decisions. Repeated pilot cases count once.

| Screening batch | Tactic openings | Complete chains | Multistep chains checked | Matched incoming states |
|---|---:|---:|---:|---:|
| Init and Batteries | 2,209 | 1,997 | 595/595 | 1,445/1,445 |
| Range | 683 | 673 | 76/76 | 170/170 |

The paired observations and multistep prefix replays took 2,111 isolated calls, 551.18 wall seconds, 5,919.86 CPU seconds and peak child RSS 1,803,120 KiB. Zero GPU. Result SHA-256 `0e18bf8cc38df07dd7622e8ccd325ff14a70afd282e2dafb76c3de4583780105`. Agreement means the before-action goal count and display matched the earlier trace. This does not authorize transition use or expose states to a model. Single-step outcomes are accounted for separately.

## Single-step replay · 16:14 UTC

Reused only the frozen paired observations after checking the complete result digest. Performed 1,999 fresh isolated probes on the remaining single-step chains. All 1,402 initial and 597 range incoming states matched. Additional 556.85 wall seconds, 5,500.28 CPU seconds and 1,805,296 KiB peak child RSS. Result SHA-256 `476a2dafbac91d935877b3c69b4f03c11a4da773d51bb3c416c786bcffe2f14c`.

Total coverage in the first two screening inventories is 3,614 incoming states across 2,670 complete chains. The other 222 tactic openings and 1,351 term proofs receive no transition credit. The observations are diagnostics. Candidate actions and proof states would need a separate formal rendering, contamination disposition and consumer admission before any student use.

## Longer original proof pilot · 16:35 UTC

Select eight previously unoffered public Std.Data modules under the pinned Lean release. The domains are associative lists, dependent maps, order invariants and tree operations. Exclude prior declaration hashes. Propose tactic blocks above 120 UTF-8 bytes containing at least three line breaks. This selects work to investigate. Action evidence comes from Lean. In each file sort proposals by digest and interleave eight at a time. Continue a file only when at least half have stable renamed checks and at least half have distinct stable bodies, capped at 64 per file. Require at least 75 percent distinct local types overall.

54 of the first 64 were stable, with 53 distinct bodies. The stopping rules yielded 360 proposals and 324 stable pairs with simple outer syntax. 324 local types, 318 distinct bodies. 328.82 wall seconds, 3,752.28 CPU seconds including boundary checks. Two isolated observations over 58 groups of up to six yielded 312 complete chains with 1,071 steps. 284 chains have multiple actions and 147 have at least four. Hold 12 from the transition inventory. Wall 132.19 seconds, 835.59 CPU seconds. No GPU. Independently probe up to 600 actions in whole substantial chains in digest order. Keep diagnostic results separate from compiled-source agreement and any screening offer.
