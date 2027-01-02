# FormalMath-02 · v0.7 rights-first FC count and schema v1.0 re-trace estimates

Boulder, 2 January 2027 (CET). Aggregates only. Per-proof rights inputs stay private on `$SCRATCH` (`work/lts-rights/`).

## 1. Rights-first count: the 1,981 held Left-To-Solve FC-target proofs

**Rule:** Apex's strict Apache-2.0 gate. A proof qualifies if its file was absent from `proofs/` at the policy commit `bdd399ae` (2026-11-29 08:22:52 UTC) and its PR merged after it, or if the file has an explicit in-file Apache-2.0 header.

**Inputs:**
- `proofs/` tree at `bdd399ae`: 20,105 files, not truncated (GitHub API, metadata).
- Per-proof `pull_request` from `Left-To-Solve/lean-proofs@29d577d1`, taken from the custody archive.
- PR `mergedAt` via GraphQL: 8,159 of 8,268 PRs resolved.

**Calibration** on my 7,366 kept Left-To-Solve receipts, against Apex's `screened-02` dispositions:

| Disposition | Mine | Apex |
| --- | ---: | ---: |
| After policy PR | 1,108 | 1,134 |
| Explicit in file | 30 | 11 |
| Present at adoption | 6,159 | 6,178 |
| After policy, no PR evidence | 69 | 43 |
| **Eligible** | **1,138** | **1,145** (−0.6%) |

My header regex is broader than Apex's.

**Result** for the 1,981 FC-target proofs:

| Disposition | Proofs |
| --- | ---: |
| Present at adoption (held) | 1,817 |
| After policy PR | 57 |
| Explicit in-file header (my broader regex) | 100 |
| After policy, no PR evidence | 7 |
| **Rights-eligible** | **157**, of which 5 use `native_decide` |

- **Conservative count:** about 94 eligible, scaling my header count by Apex's 11/30 ratio.
- **Net upside of the FC port:** 152 × about 60% (port probe) × about 78% (Left-To-Solve verify rate) gives **about 45–70 proofs**.
- **Recommendation:** do not fund the FC support port for the Left-To-Solve rights-cleared upside alone.
  - The picture changes only if Plum accepts Left-To-Solve's opt-out terms (NOTICE: files merged before 29 November are published under Apache-2.0 unless the author objects).
  - In that case about 1.2k of the 1,981 would come back after the port.

## 2. Schema v1.0 re-trace estimates (CPU, at most 64 cores)

**Cost model.** v0.7 = re-trace the already-verified proofs with fm02trace-v07, then flat-script cold replay in a fresh process. Linearize and compare are negligible. Per-1k costs are the v0.6 measured trace costs × 2.0–2.5. The pilot measured 22.7 core-h for 3,039 heavy proofs: trace 9.2, replay 13.5.

**Memory.** Heavy files need up to 12 GB per core in replay. Use raw-only mode and fewer workers for long sources.

**Scratch footprint.** The pilot wrote 0.48 GB and 113 files for 3,039 proofs. Of that, the per-segment driver export accounts for 0.27 GB, so it should be sampled rather than written for every segment at scale. Without it, expect about 60 MB per 1k proofs transient, which compacts into packages.

| Wave | Corpus (verified proofs) | v0.6 core-h / 1k | v0.7 core-h | Wall at 64 cores | Scratch |
| --- | --- | ---: | ---: | ---: | ---: |
| A | Numina (about 30.8k) | 2.45 | 150–190 | 2.5–3 h | about 2 GB |
| A | Workbook (about 81.4k; short proofs, mostly 1–3 steps) | 0.19 | 30–40 | 0.5–0.7 h | about 1 GB |
| A | Left-To-Solve rights-cleared (1,039) | — | **done in the pilot**; packaging and screening < 1 | — | 0.5 GB |
| A | Formalpedia core (about 10.7k) | — | Apex's lane, not included | — | — |
| **A total** | | | **about 180–230** | **about 3–4 h** | **about 4 GB** |
| B | PFR@8435cbc9 (71 files excluding PFRPalomar), APAP@245576cc (50), plus their dependency AddCombi@2c5566ec (33, Apache-2.0) | — | probe about 2–4; port cost unknown | — | < 1 GB |
| C | Nemotron cc-by (about 55k: 45,338 + 9,617) | 0.99 | 110–140 | 2–2.5 h | about 3 GB |
| C | STP v2 (355.5k) | 0.24 | 170–215 | 3–3.5 h | about 20 GB |
| C | LWM v1 (634k) | 0.24 | 300–380 | 5–6 h | about 35 GB |
| C | Goedel-V2 (v2 902.9k + rescue v3 80.7k) | 0.98 | 1,930–2,410 | 30–38 h | about 60 GB transient |
| C (copyleft, optional) | Nemotron cc-by-sa (about 279k) | 0.99 | 550–690 | 9–11 h | about 17 GB |
| **C permissive total** | | | **about 2.5–3.1k** | **40–50 h at 64 cores** (about 7–8 h at 384) | |

**Wave B feasibility (metadata only).** PFR and APAP both pin Lean v4.38.0-rc2 and Mathlib `1a7f927b`. That is 687 commits ahead of our `0c200c9b`, with at least 300 files changed. So this is a *backport*, not a bump. Both also require AddCombi, a small Apache-2.0 library (33 files). A compile probe in the style of the FC probe would measure the breakage for about 2–4 core-h; the source tarballs are a few MB.
