# MathCorpus original-source recovery assessment

22 December 2026 · Programme C initial evidence

[MathCorpus/lean-source](https://huggingface.co/datasets/MathCorpus/lean-source) is a discovery index and content-addressed file corpus. Index rows and file hashes do not establish independent original mathematical declarations, rights, verified proofs or admission. The existing [scaling inventory](SCALING_PLAN.md) records 11,365 repository/revision rows, approximately 6.09M file records advertised, and 5.78M candidate GREEN-hinted hashes representing 120.36 GB of uncompressed raw bytes. Root hints and per-file rights are separate. Use original exact Git revisions wherever reproducible.

## Stage 1 — measured metadata cohort

Read the pinned complete index (SHA-256 `ba7321ea664447c524545b32eca92353460d9e60ea9c160ad80d3467e93db2d0`). The deterministic plan excluded 21 incomplete revision rows, 543 non-GREEN hints, 151 risk/non-GitHub rows, 34 already named and three empty. Of 10,613 remaining rows, size strata contain 4,172 fewer than 20 files, 3,301 of 20–99, 2,274 of 100–999 and 866 at least 1,000. Selected five distinct roots per size stratum using a fixed hash order balanced by repository-name domain proxies. These are discovery proxies and sometimes misclassify projects. The design is purposive, equally stratified by root size and restricted to positive metadata hints, so raw proportions cannot be extrapolated as file-weighted corpus estimates.

All 20 original commit and root-tree requests succeeded. 15 root Apache-2.0 and five MIT-text grants were detected. 16 had an explicit valid-shaped Lean toolchain and 15 had a root Lake manifest. The root notices and configs totaled 361,217 bytes. No coarse explicit restriction signal in these sampled documents. Individual nested source and dependency grants remain unresolved. The index associated 9,986 file records with the sampled revisions. This measured count is not a count of actual original Lean files.

| Size stratum / original source | Root grant | Exact advertised toolchain | Lock package count |
|---|---|---|---:|
| <20 [unity-theory](https://github.com/jeffgurd888/unity-theory) | MIT | 4.33.0 | 0 |
| <20 [supernatural-numbers](https://github.com/formalfrontier/supernatural-numbers) | Apache | 4.34.0-rc2 | 10 |
| <20 [sum-diff-proof](https://github.com/linhaowei1/sum-diff-proof) | Apache | 4.32.1 | 9 |
| <20 [distance-geometry-lean](https://github.com/lyfar/distance-geometry-lean) | Apache | 4.32.0-rc1 | 9 |
| <20 [quiet-collisions-math](https://github.com/lizzolizard/quiet-collisions-math) | MIT | 4.15.0 | 0 |
| 20–99 [small-height-lacunary-irrationality-exponent](https://github.com/ryzfsu/small-height-lacunary-irrationality-exponent) | Apache | absent | unknown |
| 20–99 [goldbach-numbers-in-short-intervals](https://github.com/anser-software/goldbach-numbers-in-short-intervals) | MIT | absent | unknown |
| 20–99 [complete intersection](https://github.com/grgaakash/moh-p3-set-theoretic-complete-intersection) | Apache | 4.35.0-rc2 | 9 |
| 20–99 [lean-mil-pi-course](https://github.com/tropicalfatfish/lean-mil-pi-course) | Apache | 4.31.0 | 9 |
| 20–99 [burning-path-token-graphs](https://github.com/jjyyy-jjy/burning-path-token-graphs) | Apache | 4.32.0 | 9 |
| 100–999 [lean-ehmx](https://github.com/kadu-v/lean-ehmx) | MIT | 4.34.1 | 9 |
| 100–999 [graphdimension](https://github.com/dishah3241/graphdimension) | Apache | 4.35.0-rc2 | 10 |
| 100–999 [debrief-math-rooms](https://github.com/nervous-machine/debrief-math-rooms) | Apache | absent | unknown |
| 100–999 [lean-dataset](https://github.com/aurasoph/lean-dataset) | MIT | 4.18.0 | 0 |
| 100–999 [maofield](https://github.com/wangziqi0/maofield) | Apache | absent | unknown |
| ≥1000 [z-in-q-lean](https://github.com/nasqret/z-in-q-lean) | Apache | 4.35.0 | 0 |
| ≥1000 [verified-libtommath](https://github.com/basisresearch/verified-libtommath) | Apache | 4.34.0 | 8 |
| ≥1000 [physicslogic](https://github.com/xiyin137/physicslogic) | Apache | 4.29.0-rc1 | 9 |
| ≥1000 [normal-numbers](https://github.com/gotrevor/normal-numbers) | Apache | 4.33.1 | 24 |
| ≥1000 [Euler finite-Lp nonuniqueness](https://github.com/geogleswift-glitch/-euler2d-finite-lp-nonuniqueness-palomar) | Apache | 4.35.0-rc4 | 9 |

The root metadata cohort took under two minutes wall time, 4.868 CPU seconds. Plan commitment `a52170fa87059b3babe15f724831ca7bc0e4d25f2513558de2856b49463fdf40`. The roots span Lean 4.15 to 4.35 release candidates with lock complexity 0 to 24 packages. Missing locks/toolchain, custom build configurations, nested third-party source, unavailable historical releases and old import APIs are distinct reconstruction risks. A detected root grant does not clear file contents or teacher-derived supervision.

## Stage 2 — measured original file sample and subsequent funnel

A capped original-blob assessment completed on nine chosen mathematical roots with explicit toolchains and root grants. It retrieved recursive tree metadata at the exact revision, excludes risk paths and samples up to four original Lean blobs per root across byte-size bands. Counted unique Git blobs, exact bytes, lexical theorem and definition markers, and coarse source-specific restriction/provenance and safety flags. Keep every held case and nested dependency review separate. It executed no upstream code. The next stage will choose eligible independent native closures by exact Lean version, dependency complexity, domain, source family and novelty against the ordinary producer inventory. Use reviewed declarative build inputs, official compiler/cache pins, isolated checks, exact outer declaration value boundaries and compiled-owner match. Report acquisition and build failures separately from proof checking. D2 independently screens and grants roles.

| Funnel stage | Denominator and receipt | Status |
|---|---|---|
| Raw compressed shard bytes / advertised uncompressed bytes | Pinned file index, byte columns, source revision map | 120.36 GB candidate hinted file inventory, not actual fetched corpus |
| Original unique source | Pinned commit/tree and SHA-1/Git blob identity, SHA-256 over downloaded contents, exclude mirrors/vendor | 20/20 root metadata recovery, 36/36 original sample blobs across nine roots, 469,897 exact unique sampled bytes |
| Reconstructable declarations | Native file status, exact toolchain and dependency environment, independently built module | 16/20 toolchain metadata, 429 lexical theorem/lemma and 173 definition markers in sample, no completed reconstruction yet |
| Verified proofs | Parsed exact outer proof span, original/fresh isolated replay, transitive axioms and compiled-owner equality | Zero confirmed for this cohort |
| Screened families | Consumer answer-free structural and family screening with immutable roster | Zero confirmed |
| Admitted dense BPE | Consumer independently packed unique eligible fixed-tokenizer positions | Zero confirmed |

Do not multiply uncertain stage point estimates to claim corpus-scale yield. For a broader representative estimate, sample independently across actual repository-size strata and file-size bands, source domain and dependency complexity, plus origin/attribution flags and toolchain generations. Include unusable origins and unknown rights as observed attrition in a separate all-index estimate, use inclusion weights for each target population and clustered intervals by origin (several files from one project are correlated). Measure unique source bytes after deduplication, exact native checked declarations per original byte and final admission per source. Repeat with matched root-license strata. Six-hour production forecasts must use these end-to-end measurements and observed consumer service rates.

## Stage 2 results

All nine recursive trees were complete. 2,743 native, regular, non-risk Lean paths totaling 33,810,319 bytes were enumerated, compared with the much larger mixed file counts in the original catalogue. All 36 selected original blobs were downloaded with exact Git blob and SHA-256 checks, all 36 distinct by exact content, 469,897 bytes in total. They contain 429 lexical theorem/lemma markers and 173 definition-like markers. Ten had permissive header candidates, 26 had missing/ambiguous per-file notice signals requiring root-grant/source-specific review, and two had source/provenance or unsafe signals. These flags overlap and are not final rights decisions.

| Source | Scoped native files | Scoped native bytes | Sample bytes | Theorem markers | Definition markers | Flagged sample |
|---|---:|---:|---:|---:|---:|---:|
| graphdimension | 91 | 899,928 | 82,201 | 56 | 21 | 0 |
| z-in-q-lean | 32 | 355,992 | 84,343 | 81 | 45 | 0 |
| normal-numbers | 1,267 | 23,123,488 | 135,666 | 67 | 34 | 1 |
| Euler finite-Lp nonuniqueness | 1,254 | 8,656,727 | 37,391 | 50 | 13 | 0 |
| complete intersection | 21 | 189,367 | 33,706 | 62 | 16 | 0 |
| burning-path-token-graphs | 56 | 413,665 | 25,424 | 25 | 11 | 0 |
| supernatural-numbers | 9 | 62,461 | 19,292 | 28 | 6 | 0 |
| sum-diff-proof | 7 | 64,976 | 25,066 | 40 | 23 | 1 |
| distance-geometry-lean | 6 | 43,715 | 26,808 | 20 | 4 | 0 |
| **Total** | **2,743** | **33,810,319** | **469,897** | **429** | **173** | **2** |

Actual original native source volume and declaration density vary substantially by project. This sample produced approximately 913 lexical theorem markers per MB and 368 definition markers per MB. A length-stratified, root-equal, deliberately selected sample cannot justify extrapolation to MathCorpus as a whole. The original-byte to local-verified and local-verified to consumer-admitted conversions remain unmeasured. Stage 2 plan commitment `74b2e28dc8e8893b32517cf725d0052a5f4fad2e84861cb9948e3d0f2b3e1c2a`, completion SHA-256 `135649973c78ea241259f875d439879b9bd8d3eade885b33d3449b12e5952d79`. Stage 1 completion SHA-256 `616b8cfce5e0642f78eef276bcab878dd5952b64081810a6cc75106a28438867`.

## Origin mapping and high-value owner outreach options

| Origin | Independent recovery and next evidence | Potential owner outreach (only if separately authorized) |
|---|---|---|
| [OProofs](https://huggingface.co/datasets/OProver/OProofs) | Join 1.824M exact statement keys to original source IDs, revisions, file offsets or provenance-rich training shards. Overlap of sampled Numina/Workbook/Pset is measured, but exact text is insufficient origin. | Ask maintainers for immutable per-record original-source table, generator/teacher identity and applicable grants, exact environment and verification receipts. |
| [MathCorpus](https://huggingface.co/datasets/MathCorpus/lean-source) | Native repo revision recovery measured above; join content hash to all original source paths, vendor/mirror copies, source inclusion and missing snapshots. | Request documented per-file origin map and license extraction method, versioned index and availability/recovery statistics for unreachable commits. |
| [NuminaMath-LEAN](https://huggingface.co/datasets/project-numina/NuminaMath-LEAN), [Lean Workbook](https://huggingface.co/datasets/internlm/Lean-Workbook) | Reconcile original Drive catalogue and public training-only rows, exact original claims and formal environment, check source problem rights, specific author restrictions and overlap. | Request original problem sources and permission coverage distinguishing natural-language question authors, formalization authors and model teachers. |
| [Goedel-Pset](https://huggingface.co/datasets/Goedel-LM/Goedel-Pset-v1), [Goedel SFT](https://huggingface.co/datasets/Goedel-LM/SFT_dataset_v2) | Exact dataset version and record-level Pset/SFT relation, frozen theorem types, producer code and model versions. Preserve historical receipt and retry isolated replay. | Request positive source/teacher grant map, exact Lean environment and proof/statement alignment. |
| [Nemotron Math Proofs](https://huggingface.co/datasets/nvidia/Nemotron-Math-Proofs-v1), [FineLeanCorpus](https://huggingface.co/datasets/m-a-p/FineLeanCorpus) | Formal subset census and original source recovery, separate mixed prose and teacher outputs. | Request eligible original works, terms and record-level rights map where missing. |

No outreach performed. Existing public metadata and authorized private artifacts remain available for independent analysis. Root metadata and sampled source bodies are private, and only aggregate statistics and digests are published.

## Stage 3 — bounded exact native reconstruction

The original [z-in-q-lean](https://github.com/nasqret/z-in-q-lean) has a 4.35.0 toolchain, explicit root Apache grant and empty external-package lock. Independently recovered all 31 regular source blobs in its native `Lean/Foundations` scope, 176,153 exact source bytes and 208 lexical theorem markers. No coarse source or unsafe holds on those files. Other directories, especially Comparison/Challenge/Solution, are outside the selected scope. The official Lean 4.35.0 release asset (594,481,375 bytes, SHA-256 `7289597a44543246c9227b8cae501767e095ce17f6d448b95fc4a8dc97268f6d`) was independently acquired and hash-verified, unpacked with archive path checks and passed an isolated synthetic check. The native build and parser only use exact original sources, with a reviewed minimal declarative configuration and approved dependency closure. This bounded one-hour successor is active at 17:27 UTC. Compilation, exact declaration boundaries, independent theorem proof replay and downstream screening are still pending.

At 17:29 UTC the isolated original native build had completed all 31 modules in 21.06 seconds wall time and froze 403 library entries. Native ready receipt SHA-256 `3273dc240a3b5aa585c81ee5657e0ad2d8c5418c7d32f564efa2eee19321e215`. Corrected exact outer-boundary parser completed on 31/31 modules and identified 208 proof proposals. Initial parser serialization of a generator failed after the successful build, and the separately recorded successor reused the immutable environment. A bounded proof-length-stratified sample of up to 48 original/fresh and compiled import type/axiom agreements is active. No student grant, distinct-family screening or admitted positions yet. This shows 100% native reconstruction for one deliberately simple no-external-dependency source and 100% exact outer boundary recovery of these lexical theorem markers. Do not extrapolate to projects with many historical dependencies.

The 48-case stratified proof replay finished at 17:31 UTC. The first run produced no full matches because the imported-name report expected a basename while the query was correctly qualified. That original held receipt (`0ae3d6f97fa14ccfc8362bd963d6905b66c8e8ee90176915585723e83ae70bb7`) is preserved. The corrected, entirely repeated run selected the same 16 cases per length stratum (<160, 160–511, ≥512 proof bytes). **34/48** matched independent original, fresh-name and compiled import type/axiom checks, with 34 distinct matched explicit type hashes across 25 modules. Stratum results respectively 13/16, 9/16, 12/16. Fourteen remained held. The corrected run charged 86.04 Lean CPU seconds. The 70.8% descriptive proportion has an illustrative unclustered Wilson 95% interval of 56.8–81.8%; length-stratified and source-correlated cases do not support a general MathCorpus population estimate. Plan `bd1a7dbd4b5fb90cc92fb2f26915670b05910987634229a1b0a0d636847b7128`, completion SHA-256 `f1d15b51cc7cda36e9f42528244a7d2ff9ac7c7a0c379faf315f6e38fdc0c109`. The 34 are preliminary local matches. Full original compiled-owner structural/dependency comparison, source-specific grant registration, formal projection and consumer screening still apply. Zero admission.

## Stage 4 — full small-source recovery and high-volume origin search (19:23 UTC)

Replayed the 160 disjoint ZOverQ proposals remaining after the earlier length-stratified 48-case pilot, using exact original/fresh independent checks and imported compiled type/axiom agreement. The additional assessment found 125/160 matches in 337.36 Lean CPU seconds. Across all 208 exact parsed proposals, 159 matched, with 159 distinct explicit type hashes over 30 modules. Remaining 49 are held. This is a complete preliminary source-level verification census (76.4% matches), with structural compiled-owner/dependency checks, rendering and downstream admission still pending. Additional receipt SHA-256 `9f6dda3b85890add4a410f6201217e2a6ea1c85ed67080fbb1b8d223d57cff21`.

A new purposive high-volume metadata-only cohort selected 20 unvisited ≥1,000-file origins with candidate GREEN index hints, balanced by four repository-name mathematical domain proxies and ranked by raw file counts. All original metadata requests succeeded. Index file counts sum to 294,962, but 150,646 belong to a single unresolved root. Thirteen Apache-text, six MIT-text and one missing/other root grant were detected, with 13 explicit toolchains and 11 lock files. Coarse README/notice restriction signals were absent, but source-specific grant, citation and dependency review are still required. Plan `bb33dbe00bfd566bf6e77e7147c478ee5502a8ba99d88b7e27ad93b8414c9984`, completion `50dde04864869148d62e9c6e2eb72d04920e55f2a6bdaf18bff8099291c91df6`. This intentionally biased root-size sample does not estimate total MathCorpus recovery.

| Original repository | Index file count | Root grant text | Toolchain | Lock packages |
|---|---:|---|---|---:|
| [james-shore/rh-proof-trimmed](https://github.com/james-shore/rh-proof-trimmed) | 150,646 | other/missing | v4.33.1 | 9 |
| [sauersml/group-approximation](https://github.com/sauersml/group-approximation) | 11,697 | Apache-2.0-text | v4.32.0 | 9 |
| [mahdi-jfri/graphminor](https://github.com/mahdi-jfri/graphminor) | 7,681 | Apache-2.0-text | v4.35.0 | 9 |
| [n-yamaguchi-0729/anabeliangeometry](https://github.com/n-yamaguchi-0729/anabeliangeometry) | 5,610 | Apache-2.0-text | v4.36.0 | 9 |
| [peter941221/connes-weil-rh-proof](https://github.com/peter941221/connes-weil-rh-proof) | 28,736 | MIT-text | v4.30.0 | 9 |
| [phyrion1343/1y-well-ordering-lean](https://github.com/phyrion1343/1y-well-ordering-lean) | 11,198 | Apache-2.0-text | absent | — |
| [gregorymorse/dyngraph](https://github.com/gregorymorse/dyngraph) | 7,622 | MIT-text | absent | — |
| [masaakifukasawa/stochastic-analysis-lean](https://github.com/masaakifukasawa/stochastic-analysis-lean) | 3,854 | Apache-2.0-text | v4.34.0 | 9 |
| [open-goat/pequalnp-proofs](https://github.com/open-goat/pequalnp-proofs) | 19,803 | Apache-2.0-text | absent | — |
| [auto-res/conjecturingprovingloop](https://github.com/auto-res/conjecturingprovingloop) | 8,911 | MIT-text | v4.22.0-rc4 | — |
| [jiaoyang/regular-graph-bulk-universality](https://github.com/jiaoyang/regular-graph-bulk-universality) | 2,978 | MIT-text | v4.19.0 | 11 |
| [liao9yuan/differential-geometry](https://github.com/liao9yuan/differential-geometry) | 2,365 | Apache-2.0-text | v4.29.0 | — |
| [elvec1o/erdos634_primes_and_n200](https://github.com/elvec1o/erdos634_primes_and_n200) | 8,547 | MIT-text | absent | — |
| [kts-global/lean-proofs-public](https://github.com/kts-global/lean-proofs-public) | 5,350 | Apache-2.0-text | absent | — |
| [mahdi-jfri/graphisomorphismlog2](https://github.com/mahdi-jfri/graphisomorphismlog2) | 2,426 | Apache-2.0-text | v4.35.0 | 12 |
| [ai-mathphys/renewal-geometry](https://github.com/ai-mathphys/renewal-geometry) | 2,142 | Apache-2.0-text | v4.34.0-rc1 | 9 |
| [kimihiro64/erdos-690-prime-factor-unimodality](https://github.com/kimihiro64/erdos-690-prime-factor-unimodality) | 6,262 | Apache-2.0-text | v4.34.0 | 9 |
| [thisisanameforsure/open_proof_network_graph](https://github.com/thisisanameforsure/open_proof_network_graph) | 5,331 | Apache-2.0-text | absent | — |
| [formalcommons/symplectic-geometry](https://github.com/formalcommons/symplectic-geometry) | 2,114 | Apache-2.0-text | v4.37.0-rc1 | 10 |
| [l46430640-del/static-black-holes-in-finite-domains](https://github.com/l46430640-del/static-black-holes-in-finite-domains) | 1,689 | MIT-text | absent | — |

The observed index size is dominated by potential mirrors and mixed file types. For example, [AnabelianGeometry](https://github.com/n-yamaguchi-0729/anabeliangeometry) has 5,610 index records and 5,378 risk-path-filtered native files totaling 52,799,612 bytes. The exact original Lean 4.36 toolchain and all nine lock revisions match the previously acquired and independently checked geometry Mathlib environment. Thirty-two byte-stratified sampled original blobs all matched their upstream Git hashes, 387,682 distinct bytes, 208 theorem markers and 54 definition markers. Twenty-four explicit permissive-header candidates and eight source/provenance signals, zero coarse unsafe signals. The original NOTICE includes upstream ports and attribution and requires actual per-source review. The 32-file sample receipt SHA-256 `4bdf210ff7a5664e76efe660124205011ba9bcadd8ce6bc175ec7da9fb7adf5f`.

Across the full enumerated Nyll original native tree (5,602 paths before risk filtering), 2,722 file blobs overlap the earlier ClassFieldTheory original acquisition, leaving 2,880 novel-by-Git-blob paths. This is content novelty, not theorem novelty. The bounded acquisition recovered 2,850 risk-filtered, nonprior-held native files (22,800,391 exact bytes) and all named root and three nested notice/config records, with 12,145 theorem and 3,377 definition markers. The explicit-header/source-checked initial candidate subset is 2,395 files, 7,530 theorem markers and 2,388 definition markers. Thirty-two restriction flags, 44 provenance signals, 13 unsafe signals, and zero protected-risk content flags in this selected scope. Mixed flags overlap. The source candidates do not include the already acquired ClassFieldTheory blobs and still require source-specific NOTICE reconciliation and actual import closure. The earlier ClassField acquisition had a coarse provenance flag on every file, including subsequently reviewed eligible source. Exact previously reviewed prior source bytes can be reused as dependencies when the new revision confirms byte identity and new NOTICE adds no unresolved obligation. Root/third-party notices remain separate from proof admission. Acquisition inventory `9bf39c58f77cd109387c28968c9bdb995ada7aa2c82073ac3338d6931fe29024`.

Static source-specific closure after the new original acquisition and prior review rejoin found 2,395 new candidate source files and 1,214 identical, previously reviewed ClassFieldTheory dependency files whose original Git blob and source hash match the new revision and whose path has no unresolved new NOTICE entry. The earlier coarse prior attribution flag was superseded for those independently reviewed exact bytes. Of 2,395 new candidates, 699 have closed static native imports with this reviewed union, and 664 closed files have lexical theorem markers (a conservative closure and rights gate, with independently checked import graphs still required). Selected 96 novel targets across mathematical subdomains, 601 lexical theorem markers in the targets, and their 360-module exact native closure including 249 reviewed identical prior source dependencies. No prior source is a novel target. The exact selected closure commitment is `7164637f36d460f749dacf4c6aa8a77d53b319c9e70300ab2f7fbd9aa41a8561`. A bounded isolated native compilation/outer-boundary pilot has been started with the exact already verified 4.36 compiler and official external dependency cache, a fresh separate writable project, the original package, toolchain and options, and a minimal declarative source-scope configuration. Native reconstruction and proof verification remain in progress.
