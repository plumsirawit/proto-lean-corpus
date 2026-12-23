# E0 and E1 · 21 December 2026

## Historical inputs and recovery

Drive metadata confirms 7,310,530,560 bytes for Numina, 15,587,430,400 for Workbook and 82,752,276,480 for Goedel Pset. The three sizes match the [retired acquisition report](https://github.com/plumsirawit/learned-variable-recurrence/blob/c580c75/reports/track_d2/ACQUISITION.md). An inventory and two recovery metadata objects are also visible. No archive restore, full hash assertion, Euler operation or access to protected contents. Prefer the upstream Pset training shards totaling 827,462,610 bytes over the archive for statement work. Pset's placeholders confer zero proof credit.

The historic Numina and Workbook results cover 36,148 and 219,940 valid attempts under older Lean versions. Their screened combined one-per-key baseline was 40,372. Those are historical counts. Private reuse needs immutable checksums, the original three-table joins, exact environment and proof provenance, training exclusions, teacher and underlying problem rights, and fresh cold replay for current supervision. Keep the incomplete SFT and Nemotron checkpoints out.

The original adapters preserve attempts and complete prefixes. They cannot establish exact eligibility via fallback parsing, guessed imports or upstream success flags. Exact content IDs include the environment and full context. They neither collapse changed names nor separate related families across splits. The original verification cache lacks Track E's independent fresh-name and F2 gates. Keep working sets bounded because deduplication is in memory. Snapshot hashes, incomplete-stage markers, original row selections and integrity-checked caches support recovery. Do not depend on mutable project builds or reuse valid flags across code, policy or environment changes. Use fresh private directories for intake, quarantine, compiler builds, receipts and immutable offers. Rebuild from a pin and compare checksums before restoring interrupted work. Local scratch is not durable backup.

## New source measurements

Reproduce using the [range lock](../../configs/track_e_survey.json) and [survey](../../src/lean_corpus/track_e/survey.py). From the repository root use `python -m lean_corpus.track_e.survey "$QUARANTINE" --fetch` with an existing private directory and the locked environment. Omit `--fetch` for offline recomputation. Budget 256 MiB network, 8 GiB address space, two CPU hours and zero GPU. Verify every range and full index. Keep all rows outside training. Exact compressed ranges and 128 KiB tails total 242,152,240 bytes across both collections. Footer padding may include trailing non-formal bytes. Only two OProofs formal columns were decoded. Never treat lexical filters as F2 validation or blind exclusion.

[OProofs](https://huggingface.co/datasets/OProver/OProofs/tree/3bae0c06157639c0a673679635c669d19c99e906) has 73 training shards. Sample every 18th shard from 0 to 72. This covers different positions and sizes, with no assumption of random order. Of 388,193 records, 78 triggered coarse benchmark-label quarantine before counting pairs. Among the remaining 388,115 there were 208,453 exact statement strings and 387,764 distinct statement-response pairs. 387,414 responses contained declaration markers, 1,323 had possible admission markers and 203,032 were at least 2,048 UTF-8 bytes. Only 207 were shorter than 128 bytes. No raw response began with the characters `by` after leading whitespace removal. A body-only adapter would be unsafe. Parse complete declarations, align the unchanged target, audit supporting commands and compare teacher terms before considering any promotion. The Apache-2.0 card supplies insufficient per-row origin, version, teacher and exposure evidence. Zero approved.

[MathCorpus lean-source](https://huggingface.co/datasets/MathCorpus/lean-source/tree/d59c6aa1bd923f1c7479c1bba09058f3f1cfefb6) contains 11,365 repository revisions across 11,363 repository URLs in the index. License hints place 10,821 revisions in candidate GREEN categories and 544 in review. No automatic approval. Joined five fixed revisions to complete manifest path and hash inventories. 48,191 paths represent 48,190 distinct file hashes across these projects. This measures content equality only. No history expansion or blob corpus download.

| Project and revision | Paths | Lean pin |
|---|---:|---|
| [Ray](https://github.com/girving/ray/tree/53f17081c44a88a16e0d2e1876451beb38653bed) | 114 | 4.35.0 |
| [FLT](https://github.com/imperialcollegelondon/flt/tree/019805815d7da565ed1e9f427b6fbd0cbc9d00d3) | 277 | 4.35.0 |
| [Sphere eversion](https://github.com/leanprover-community/sphere-eversion/tree/33ab3d626854a0f0f04ed5772e3102d652e96475) | 68 | 4.35.0 |
| [PFR](https://github.com/teorth/pfr/tree/1899ce8ed95fc310cce53d4c7ecfa2beb20ebec4) | 77 | 4.37.0-rc1 |
| [Tau Ceti](https://github.com/taucetiproject/tauceti/tree/dde09e0dcec0e44e75739723bb2ba5baae6ae417) | 47,655 | 4.37.0-rc1 |

Retrieved each project license, README, Lean pin and Lake lock directly at the given revision. All five roots carry Apache-2.0. Per-file rights, dependency review, overlap, AI provenance where applicable and authorized exclusions remain open. No D2-compatible replay asserted. Prioritize the small PFR dependency graph over a bulk Tau Ceti port pending clearance. Independently review [Formal Papers](https://github.com/google-deepmind/formal-papers) for reusable library contributions, subject to paper-level terms, fidelity and exposure.

Other pins inspected via public metadata and cards

| Dataset | Revision | Disposition |
|---|---|---|
| project-numina/NuminaMath-LEAN | `51fa67f1f647ae1ecd81eef9f19306aa8a7b3a94` | Historical revision confirmed. Separate human and generated attempts, competition ancestry unresolved |
| internlm/Lean-Workbook | `2e066e310b2c6d2c27616927ae131f82901c8f1c` | Historical revision confirmed. Heavy multiplicity and legacy environment |
| Goedel-LM/Goedel-Pset-v1 | `79fc4fbe87b4c694a941bc63ad92dc38d39d41db` | Historical revision, statement route only |
| Goedel-LM/SFT_dataset_v2 | `da71b450f771880ea314a8860532ee26bf494753` | Historical revision. Keep prompts private, proof origin review outstanding |
| nvidia/Nemotron-Math-Proofs-v1 | `3b328da00f8d4884d350fb13ef55750426e990d1` | CC BY-SA, YELLOW |
| m-a-p/FineLeanCorpus | `e32e721f08698ffc2821af8b8248000b0464318e` | Card reports Apache-2.0 and expressly requires attention to underlying terms. Mixed origins unresolved |

## Offline formalization decision

[Paper2Lean](https://arxiv.org/abs/2611.26272) motivates a dependency graph, independent semantic checks and frozen statement interfaces. [AutoformBot](https://arxiv.org/abs/2605.29955) motivates dependency scheduling for textbooks. Use a single offline pipeline. Do not launch agents. Keep the original LaTeX, version, authors, rights record, definitions, notation and assumptions private. Resolve prerequisites before translation. Measure meaning against the source before freezing each statement, then attempt proofs and cold checks. Never use kernel success as a fidelity label.

[Kimina](https://huggingface.co/project-numina/Kimina-Autoformalizer-7B), [Goedel](https://huggingface.co/Goedel-LM/Goedel-Formalizer-V2-8B) and [StepFun](https://huggingface.co/stepfun-ai/StepFun-Formalizer-7B) show Apache-2.0 card labels. No teacher approved. Check pinned weights, base model, output terms and training provenance separately. For [arXiv](https://info.arxiv.org/help/bulk_data/index.html) start with official metadata, explicit versions and source-specific consent or grants. Standard distribution permissions stay YELLOW. No paper bulk acquisition or model execution in this stage.

## 03:23 UTC · Wider source review

Twelve pinned repository roots, terms and notices. Colors below apply to the named **root grant** only. Zero authorization for training. The private ledger binds retrieved documents to each revision. Do not pull excluded corpora. No repository-level decision clears nested sources, models, proof content, benchmark overlap or author objections.

| Root classification | Work and evidence | Next decision |
|---|---|---|
| GREEN candidate | [Carleson](https://github.com/fpvandoorn/carleson/tree/1424949aa8a324f12a35c8a8540bcdd4adae1fce), Apache-2.0 | Same Lean version as D2, different Mathlib. 124 in-scope modules. Eight sampled blobs, 231,144 bytes and 162 theorem markers. Six insufficient notices, two origin flags. Hold all eight and defer compilation. |
| GREEN candidate | [Mathematics in Lean](https://github.com/leanprover-community/mathematics_in_lean/tree/cff01285931648054c4fe6817baed0ccd45c0372) and [Theorem Proving in Lean](https://github.com/leanprover/theorem_proving_in_lean4/tree/4d0b254baf648ec35faaf90aacaf67778848da01), Apache-2.0 | Separate book text, exercise, solution and generated build layers. Inspect Mathlib overlap. |
| GREEN candidate | [Lean math exercises](https://github.com/aimmerwahr/lean-math-exercises/tree/f9b4c85f96a7419b896f373166fc4af16bc317d0), Apache-2.0 | Hold pending interpretation of author guidance on AI, underlying exercise provenance and exposure. |
| GREEN candidate | [Tim Button's Set Theory](https://github.com/OpenLogicProject/set-theory/tree/cc5ee15ea39bc1582c513544ff5534eeefa4f46e), [Peter Selinger's Linear Algebra](https://github.com/selinger/linear-algebra/tree/c10c593d8a96fdbb74d88fe4ce71160f1089caab), CC BY 4.0 | Trace included Open Logic material and earlier adaptations separately. Count shared chapters only once. |
| GREEN root, teacher review | [Formal Papers](https://github.com/google-deepmind/formal-papers/tree/7f25530861ff70bbdf0eaaf1e2710275dd63c378) and [updated FLT](https://github.com/ImperialCollegeLondon/FLT/tree/c507a322670425d83dfe50d92647a4a3a6e35812), Apache-2.0 | Autoformalization and individual paper rights unresolved. Newer FLT revision must have its own teacher audit. Preserve the earlier pilot pin. |
| YELLOW | [IBL Linear Algebra](https://github.com/siefkenj/IBLLinearAlgebra/blob/ff4149ededb4f546f25a825bd16816a387bef627/LICENSE) and [Tea Time Linear Algebra](https://lqbrin.github.io/tea-time-linear/) | CC BY-SA 3.0 and 4.0 respectively. Author site supplies the latter notice. Separate inventory only. |
| RED | [ATLAS](https://github.com/facebookresearch/atlas-lean/blob/696b1189bef69016b9ea711fa068979f635f58c8/LICENSE), [Algebraic Combinatorics](https://github.com/facebookresearch/algebraic-combinatorics/blob/b6022318e986a0c20764569208ba8ebbe1c04dbf/LICENSE) | Explicit objection to ML development and CC BY-NC 4.0 respectively. Metadata only. No source acquisition for training. |

## 03:50 UTC · Candidate CC0 pairs

[Agentic Commons](https://huggingface.co/datasets/AgenticCommons/formal-math-autoformalization/blob/3a620949a937bc4fce36de8e2168aaabafd0361f/README.md) describes a supervised training use. Pinned the card and one explicitly named training shard. Examined the first 128 KiB. All 150 complete sampled rows had CC0-1.0 labels, 150 distinct literal statement strings and 131 distinct proof strings. Five contributor handles in the sample. The reported Lean version is 4.30.0. Every sampled row is synthesized. Separate the semantic critic from the generator. Lack of generator revision and applicable output terms leaves the derived content under review. No affirmative clearance for sealed evaluations, no local replay and no expansion.

## Current source review · 21 December 2026

[Revised decisions](READMISSION.md) supersede origin-only holds. Keep actual restrictions, grant conflicts, educational-use conditions and third-party source reviews. Positive model acknowledgments and publication dates do not change a color. The [composition-algebra pilot](https://github.com/skipgaribaldi/compositionalgebras-lean/tree/0cd3aee5b22129d64c30dda6f476bcf3f395060a) at a pinned MathCorpus revision is an Apache-2.0 candidate. Checked the actual upstream Git blobs, root and three matching notices, dependency closure and isolated pair replays. Preserve attribution to Skip Garibaldi. No general clearance of the mirror, project or new statements.

## Lean 4.36 · 06:28 UTC

[Algebraic automata](https://github.com/reemmelamed/algebraic-automata/tree/d2a8e563ce8c1495b619e62852c0b05f8efb783f) has an Apache-2.0 root grant and matching scoped source notices for Re'em Melamed-Katz. Preserve both. Six upstream blobs were sampled. Four Mathlib-only files supplied 47 proposals. The partial-order references in the file review did not indicate partial functions. Reconstructed the release toolchain and locked [Mathlib](https://github.com/leanprover-community/mathlib4/tree/fc4f59e577feb1a4956671bc04ac18aaaf8cd842) with dependency pins. An offline 22-target build completed 2,109 jobs in 1,006.68 seconds and 1,494.92 CPU seconds. Bound the resulting 13,598 compiler files before and after replay.

Six of the first eight pairs passed, meeting the four-pair gate. Overall 44/47 returned matching printed types and accepted axioms under the original and fresh declaration names. Two unexpected outputs and one unresolved case remain out. The 92 calls cost 97.75 CPU seconds with a largest child of 712,280 KiB. This is candidate evidence only. No assertion of compiled structural identity, exposure clearance, training rights or novelty. Keep separate from the proposed Init and Batteries comparison. The [geometry sample](https://github.com/ishan-1729/hilbert-foundations-lean/tree/3a635a3d94567f3577c1425f7ecca1d6a95ef617) remains held for scoped notices, translation provenance and extra dependencies.

## 22 December 2026 · Ranked source expansion

Six further public repository leads were selected from the previously checked MathCorpus manifest census. Verified pinned upstream commit metadata, root grant files where available, and bounded native subtree metadata. These counts are lexical inventory only. Keep source-specific provenance, dependencies, verification and downstream screening separate.

| Source and exact revision | Root grant indication | Scope and next decision |
|---|---|---|
| [Information geometry](https://github.com/nickgou-nuke/info-geometry-lean/tree/fe24e350b08fdea04f74c0748ef9fd9417c47529) | Apache-2.0, scoped attribution | 16,600 Lean file records (120,537,913 bytes) in lean/InfoGeometry. Exact 48-file sample described below. Review native dependency closure independently. |
| [CFSG](https://github.com/axiommath/cfsg/tree/965a0775e82217494217503621b843e1b0e1e337) | Apache-2.0 candidate | Three root Lean files; large recursive native tree exceeds the metadata cap. Traverse bounded subtrees before content intake. |
| [Stacks formalization](https://github.com/optpku/stacks/tree/e2299cf97f975b08e7b5b59202ed00adc80ff6b7) | Apache-2.0 repository, mixed lineage | 20,817 scoped Lean file records, largely Stacks mapping files. Underlying [Stacks Project terms](https://stacks.math.columbia.edu/contribute) use GNU FDL. YELLOW until source-specific rights and substantive proof availability are resolved. |
| [General Courtade–Kumar](https://github.com/dpwoodru/general-courtade-kumar-lean/tree/68cd46b433a1003f06a5c3ee39df2af1a4a314e1) | Apache-2.0 candidate | 23 scoped Lean files. Review the source mathematical paper and adaptation rights. |
| [RH after Alpoge](https://github.com/antieau/rh-after-alpoge/tree/21f832260404546ee23fb2c38a99bc413c586153) | CC BY 4.0 candidate | Bounded native subtree metadata unavailable. Retry targeted tree discovery and review mathematical source attribution. |
| [ProveIt](https://github.com/vladimirreshetnikov/proveit/tree/a4404ca0247c31b8760589015b7eb6ab4efb6f92) | MIT No Attribution notice at the root | Earlier survey counted 177 Lean file records including geometry and number theory. See the separate SetTheory metadata check below. |

**Information geometry sample.** Independently checked 48 exact upstream Git blobs, selected from native InfoGeometry paths. Found 317 lexical theorem or lemma and 136 definition markers. Four files remain held on initial signals; the remaining 44 yield 292 theorem markers and 122 definition markers. Retain exact author and NOTICE attribution to Nikolay Goutev and Dimitar Tonev, INRNE-BAS, and source-specific citation requirements. The root project declares Lean 4.34.1 and multiple external dependencies, including separately excluded ATLAS. The sampled flag-free native files' direct import lines contain only InfoGeometry, Mathlib and Lean. This warrants a separate exact transitive import analysis and minimal project reconstruction before any wider acquisition or compilation. No student uses.

## 23 December 2026 · ProveIt set theory metadata

The [pinned SetTheory tree](https://github.com/vladimirreshetnikov/proveit/tree/a4404ca0247c31b8760589015b7eb6ab4efb6f92/SetTheory)
can be inventoried through individual directories. The four source roots
below contain 89 regular Lean files, 1,502,846 bytes and 89 distinct Git
blob identities. This measures exact file duplication within this subset.
No cross-source novelty, theorem count or tactic yield follows. Keep these
counts separate from the earlier 177 until the path sets are reconciled.

| Source directory under SetTheory | Lean files |
|---|---:|
| ClosureAxiomatization/Lean | 5 |
| ZF/Lean | 3 |
| BoundedConsistency/Lean | 40 |
| Cardinals, including its Cardinals subdirectory | 41 |

The [root license](https://github.com/vladimirreshetnikov/proveit/blob/a4404ca0247c31b8760589015b7eb6ab4efb6f92/LICENSE)
and [Cardinals license](https://github.com/vladimirreshetnikov/proveit/blob/a4404ca0247c31b8760589015b7eb6ab4efb6f92/SetTheory/Cardinals/LICENSE)
both say MIT No Attribution and identify different contributors. Preserve
both scopes and check file-level notices and underlying mathematical
sources before any rights decision. The [root package](https://github.com/vladimirreshetnikov/proveit/blob/a4404ca0247c31b8760589015b7eb6ab4efb6f92/lakefile.toml)
declares the first three roots. The [Cardinals package](https://github.com/vladimirreshetnikov/proveit/blob/a4404ca0247c31b8760589015b7eb6ab4efb6f92/SetTheory/Cardinals/lakefile.toml)
also references the root by relative path. Both toolchains specify Lean
4.32.0. All nine external dependency URLs and revisions agree between
the [root lock](https://github.com/vladimirreshetnikov/proveit/blob/a4404ca0247c31b8760589015b7eb6ab4efb6f92/lake-manifest.json)
and [Cardinals lock](https://github.com/vladimirreshetnikov/proveit/blob/a4404ca0247c31b8760589015b7eb6ab4efb6f92/SetTheory/Cardinals/lake-manifest.json).

Prioritize ClosureAxiomatization for a small provenance and import review
of Forward, Reverse and Equivalence. Its five-file scope makes it cheaper
to assess than the nested Cardinals package. Separate audit and entry
modules from proof candidates. Check exact overlap against existing
sources before considering a larger batch. Discuss any new upstream
with Sirawit before production. No build, acquisition or admission.

## 23 December 2026 · ProveIt closure dependencies and provenance

At the [same pin](https://github.com/vladimirreshetnikov/proveit/tree/a4404ca0247c31b8760589015b7eb6ab4efb6f92/SetTheory/ClosureAxiomatization/Lean),
the entry module imports three implementation modules. Audit imports
the entry module and inspects declarations and axioms. Exclude both
from the count below.

| Implementation | Theorem or lemma line markers | Explicit imports |
|---|---:|---|
| Forward | 26 | None |
| Reverse | 35 | None |
| Equivalence | 50 | FirstOrder.Completeness, ZF.Zf |

[FirstOrder.Completeness](https://github.com/vladimirreshetnikov/proveit/tree/a4404ca0247c31b8760589015b7eb6ab4efb6f92/Logic/FirstOrder/Lean/FirstOrder)
and [ZF.Zf](https://github.com/vladimirreshetnikov/proveit/blob/a4404ca0247c31b8760589015b7eb6ab4efb6f92/SetTheory/ZF/Lean/ZF/Zf.lean)
both import FirstOrder.Calculus, which imports FirstOrder.Fol. Fol
has no explicit imports. Zf is already in the 89-file inventory.
None of the nine inspected files explicitly imports Mathlib. The
package pin and implicit Lean dependencies still apply.

The seven implementation and dependency files describe ports from
Rocq/Coq. The creation time and repository revision in the Forward
and Reverse headers agree with the corresponding [Coq headers](https://github.com/vladimirreshetnikov/proveit/tree/a4404ca0247c31b8760589015b7eb6ab4efb6f92/SetTheory/ClosureAxiomatization/Coq).
That corroborates the stated lineage only. Keep attribution, rights
and source equivalence open.

Review Forward and Reverse together first. Their small import surface
makes this the cheapest next check. Across all three modules, the 111
line markers give 93 distinct unqualified names. Forward shares five
with Reverse and 13 with Equivalence. Reverse shares two with
Equivalence. Shared names flag related material for statement and
proof comparison. They establish neither duplicates nor eligible
pairs. Keep the three modules together for family review pending
stronger evidence. No build, production intake or rights clearance.

## 24 December 2026 · Formalpedia pilot, first metadata check

The [pinned manifest](https://github.com/prove2me/formalpedia/blob/919d330fa98a790175cff0dde487f3b2602b875f/MANIFEST.json)
uses format 2. Restrict the pilot to its default environment, Lean
4.33.1 and the exact Mathlib revision in the manifest. The reported
1,558,767 solutions are submissions. Several can belong to one theorem.
The [export description](https://github.com/prove2me/formalpedia/blob/919d330fa98a790175cff0dde487f3b2602b875f/README.md)
distinguishes statement placeholders, definitions, proofs and sketches.

The [platform terms](https://prove2.me/terms) apply from 24 September
2026 at 15:55 UTC to authorized public contributions. Earlier material
requires evidence of an applicable grant. The exporter declares an
Apache-only filter and accepts two receipt versions. Retain its
[license](https://github.com/prove2me/formalpedia/blob/919d330fa98a790175cff0dde487f3b2602b875f/LICENSE),
snapshot, per-file credits, URLs and dependency history. The inspected
index rows do not establish individual historical opt-ins, third-party
rights, human-only authorship, evaluation clearance or Lean validity.

**Observed scope.** A six-row schema probe contained only definitions.
A separate contiguous 64-row convenience sample had nine definitions
and 55 distinct theorem identifiers marked proved, with 56 accepted
solutions. One theorem had two solutions. Preserve both submissions.
No estimate of unique statements, usable proofs or corpus yield follows.
Require explicit proof status, complete imports and a statement join.
Hold sketches, missing imports and dependencies on open statements.

**Two preliminary joins.** Select the two proved records in the latter
sample with a single solution and exactly one identical import rewrite
in both lists. Each statement and solution header matched its respective
author and URL. Each statement file contains a placeholder. Both proof
files have separate target declarations. One target is qualified and
one proof file also has helper theorems. Use a structural target and
context check before extracting a term.

- Preserve the full file, including its credit header. In both examples
  the exported digest matched the body after five provenance comment
  lines and one blank line. The whole-file digest differed. Reversing
  only the recorded import line recovered the original digest in both
  cases. Validate the header per file before applying any transformation.
- Following explicit local imports from each statement and solution
  reached identical definition sets within each pair, of sizes six and
  one. This covers seven distinct definition files. The scan stopped
  at Mathlib. It does not prove elaboration or transitive axiom safety.
- Both records remain unverified. The private receipt preserves the
  file, body and original commitments. Next reconcile the definition
  attribution, dependency and notice records, check exclusions and
  overlap, and bind the exact target and helper context in the inventory.
  No reader batch is ready yet.
