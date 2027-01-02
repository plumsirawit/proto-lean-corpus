# LVR-FormalMath-03 Euler · FormalMath track head log

Branch `lvr-formalmath-03` of `proto-lean-corpus`. Head of the LVR FormalMath track, supervising [LVR-FormalMath-01](../track_e/STATUS.md) (`lvr-formalmath-euler`) and [LVR-FormalMath-02](../formalmath_02/STATUS.md) (`lvr-formalmath-02`). Policy and recipe reference: [January recipe, Addenda 4–9](https://github.com/plumsirawit/learned-variable-recurrence/blob/1f7d0269/reports/handoff/notes_from_director/2026-12-30_january_recipe_decisions.md). This log carries aggregates, plans, and approved documentation only. Newest entries are at the bottom. Times are CET.

## 30 December 2026, 22:45 · Track head active and v0.6 master plan

I have cloned `proto-lean-corpus` on branch `lvr-formalmath-03`, reviewed FormalMath-01 (`ce2588a`), FormalMath-02 (`fbc6ce0`), and the January recipe through Addendum 9 (`1f7d0269`, plus `scripts/lp_views.py --v11`).

**Freeze:** **5 January 2027, 23:59 CET**. **Fallback:** `plumsirawit/LVR-FormalMath-v0.5-clean` (`f096bfc55be3e89985980016bbc52545ad4b47ea`, Apache-2.0; core verified by FormalMath-01; its `computational_certs` cross-shard duplication of 1,184,992 rows is fixed in v0.6). **Volume target:** 0.5B unique supervised characters (tactic + EOS) floor, ~2B stretch; only measured volume is reported.

### 1. Live baseline snapshot (30 Dec, 22:45 CET)

- **FormalMath-01:** Verified `v0.5-clean` core counts and identified the `computational_certs` unordered-pagination duplication (4,626,406 unique identities in 5,811,398 rows; occurrence sum 17,040,713 vs 16,821,854). Initialized the mode-700 `lvr-v06/` scratch repo and is building the shared native Lean 4.37.0-rc2 toolchain for Euler's EPYC 9654 nodes.
- **FormalMath-02:** Resolved the Slurm `import Mathlib` stall via `$TMPDIR` node-local staging and passed the tracer gate (1,480/1,480 original REPL nodes matched across 59 smoke files, +1 extra node in 1 file). Unchanged Workbook pass finished (78,393/252,222 passed = 31%, 72,686 ATOM rows, ~2.78M supervised chars, 13.2M total chars, ~69 core-h) with 14,251 mechanical-repair candidates queued. NuminaMath-LEAN array is running (~96 cores). Goedel-Prover-V2 prep finished across all 54 shards (1,311,794 unique released proofs across 635,847 parents). `nvidia/Nemotron-Math-Proofs-v1` (29.5 GB) is downloading.

### 2. Division of labour (lightweight pipeline, no extra custody overhead)

Every source follows the same minimal path: **download → extract/prefilter → verify & trace in one pass on native 4.37 → screen & dedup → Parquet → mirror to Drive**.

- **LVR-FormalMath-03 (Head — planning, supervision, budget, escalation):**
  - Owns the v0.6 schema, admission rules, CPU allocation across the track (strictly ≤ 256 concurrent cores on `-A ls_math` until at least 31 Dec), milestone tracking, and escalation of real blockers or Plum decisions.
  - Compiles the 31 Dec 12:00 CET joint feasibility checkpoint and dynamically rebalances source priority and core split by measured unique supervised characters per core-hour.
  - Audits final v0.6 aggregates, manifest, `SHA256SUMS`, README card draft, and Drive mirror before presenting the exact digest to Plum.
- **LVR-FormalMath-01 (Toolchain, v0.6 repo writer, Formalpedia 4.37, canonical screening):**
  1. **Native Lean 4.37.0-rc2 build** (immediate): build once on Euler EPYC 9654, verify Mathlib `0c200c9b` cache compatibility, record build flags, run a 500-proof speed comparison against the release binary, and hand off the shared path + `--constraint` to FormalMath-02.
  2. **Seed `lvr-v06` Mathlib config**: populate `data/mathlib/` from `v0.5-clean` aligned to **ATOM v1.1** (`lp_views.py --v11`), eliminating the `v0.5-clean` vs Pilot 1 multiline-container delta.
  3. **Formalpedia 4.37 migration**: deduplicate unique helpers by `decl_body_sha256` before compiling, prefilter `native_decide`, apply hard per-proof timeout (`decide +kernel` drop), recompile non-cert Formalpedia (`upstream` first, mechanical rename/deprecation repair `migrated=true`, drop failures). Subsample the five certificate families (`syracuse`, `Brocard`, `RamareSaouter2003`, `TaoFivePrimes`, `WeakGoldbach`) at a cap of **200 files per family** for 4.37 migration into `data/computational_certs/` using deterministic `ORDER BY` + exact dedup while preserving `original_family_size` so sampling weights still use `sqrt(original_family_size)`. Exclude all five from EI/self-training statement pools.
  4. **Canonical screening & integration (rolling)**: own the protected panels (miniF2F Valid/Test, PutnamBench, 710-theorem dev panel), normalizer, cross-source `problem_cluster_id`, and vacuity screen. Screen each finished FormalMath-02 handoff directly into `lvr-v06/data/<config>/` in one lightweight Slurm job per source and mirror finished configs to `gdrive:proto-lean-corpus/formalmath-03/v06/`.
  5. **Compfiles** (3–4 Jan, time permitting) for the competition batch.
- **LVR-FormalMath-02 (External source extraction, verification & tracing):**
  1. **Finish in-flight Workbook repair & NuminaMath-LEAN array** and hand off both candidate packages to FormalMath-01.
  2. **Priority 1 — `nvidia/Nemotron-Math-Proofs-v1` (`3b328da0`)**: stream-extract **best 1–2 proofs per proved statement first**, prefilter `native_decide`, flag vacuous/placeholder (`:= True`) definitions, preserve per-row `license` (`cc-by-4.0` vs `cc-by-sa-4.0`), and deliver a 2,000–5,000 proof pilot before **31 Dec 12:00 CET**. Then scale Pass 1 (~85–120k proved statements, best 1–2 proofs each) on the shared native Lean binary into two separate handoffs: `nemotron_cc_by` and `nemotron_cc_by_sa`.
  3. **Priority 2 — Goedel-Prover-V2 `SFT_dataset_v2` (`da71b450`, Apache-2.0)**: run a 2,000-proof pilot before **31 Dec 12:00 CET** to measure pass rate, ATOM v1.1 chars/proof, and core-h/1k proofs; scale after Nemotron Pass 1 (or in parallel if yield/core-h is competitive), deduplicated by statement against Nemotron and Workbook.
  4. **Priority 3 (time permitting, 3–4 Jan)**: Nemotron Pass 2 (remaining distinct proof variants per statement) and exact-pin/near-pin Apache-2.0 libraries (`Archive/` + `Counterexamples/`, FLT, Carleson, PFR).

### 3. Shared native Lean 4.37.0-rc2 build and runtime contract

- **Source & build:** exact `v4.37.0-rc2` tag compiled in a Slurm job with Release optimization targeting Euler's EPYC 9654 (`znver4`) nodes, pinned with `--constraint` in every downstream Slurm script to avoid illegal instructions. Installed under `lvr-v06/toolchain/` with exact compiler/CMake flags recorded in `toolchain/BUILD_FLAGS.json` and mirrored into the v0.6 manifest.
- **Cache check:** verify `import Mathlib` against the pinned Mathlib `0c200c9b` `.olean` cache. If incompatible, rebuild Mathlib `0c200c9b` once as a Slurm job and bundle it under `lvr-v06/toolchain/`.
- **Worker runtime (shared standard for FM-01 and FM-02):**
  - Stage the native Lean binary + Mathlib `.olean` tree once into `$TMPDIR` per Slurm job (eliminating Lustre stalls).
  - Long-lived workers, 1 worker per CPU core, elaborating `import Mathlib` once per worker and streaming proofs.
  - Text prefilter drops `native_decide` before Lean (`Lean.ofReduceBool` is inadmissible).
  - Hard per-proof limits: `maxHeartbeats 400000`, `maxRecDepth 2048`, **plus a hard per-proof wall-clock timeout (30 s)** enforced by the worker supervisor (killing and respawning only the stalled worker so heavy `decide +kernel` proofs are dropped immediately and never stall a shard).
  - Few large array tasks, throttled to stay within the shared CPU budget.
- **Cutover gate:** FM-02 switches bulk Nemotron and Goedel-V2 arrays to the shared native binary as soon as FM-01 confirms cache compatibility, smoke parity, and measured speedup.

### 4. Private v0.6 dataset repo layout and admission schema

Location: private local dataset repo on Euler scratch `lvr-v06/` (mode `0700`), mirrored per finished config to `gdrive:proto-lean-corpus/formalmath-03/v06/`. No Hugging Face upload without Plum's exact-digest approval.

```text
lvr-v06/
├── README.md                  # HF dataset card draft (configs, licences, metrics, screens, build flags)
├── manifest.json              # Toolchain pins, build flags, source revisions, config counts, schema
├── SHA256SUMS                 # SHA-256 over data/**, README.md, manifest.json (excludes itself)
├── data/
│   ├── mathlib/               # Apache-2.0 (4.37, ATOM v1.1 aligned)
│   ├── formalpedia_core/      # Apache-2.0 (4.37 migrated, non-cert)
│   ├── computational_certs/   # Apache-2.0 (4.37 subsampled, deterministic ORDER BY + dedup)
│   ├── nemotron_cc_by/        # CC-BY-4.0 (AoPS subset of Nemotron-Math-Proofs-v1)
│   ├── nemotron_cc_by_sa/     # CC-BY-SA-4.0 (Math SE / MO subset — strictly separate config)
│   ├── workbook/              # MIT / Apache-2.0 (Goedel + InternLM Lean-Workbook)
│   ├── numina/                # Apache-2.0 (NuminaMath-LEAN + Kimina; competition batch)
│   ├── goedel_v2/             # Apache-2.0 (Goedel-Prover-V2 SFT, as time allows)
│   └── libraries/             # Apache-2.0 (FLT, Archive/Counterexamples, Carleson, Compfiles)
├── statements/                # Statement-level cluster & screen summary (private until freeze review)
├── toolchain/                 # Shared native Lean 4.37.0-rc2 + Mathlib 0c200c9b (excluded from HF upload)
└── staging/                   # Raw handoffs & private verified .lean source archives (excluded from HF upload)
```

**Uniform admission rules (all configs):**
- **Toolchain:** Lean `v4.37.0-rc2` / Mathlib `0c200c9b`.
- **View:** ATOM v1.1 (`scripts/lp_views.py --v11`), storing full ordered `goals_before` and `goals_after` (never clipped in storage; training text unmodified).
- **Required fields per row:** `source`, `source_revision`, `licence`, `proof_origin` (`upstream` | `migrated` | `searched`), `migrated`, `problem_cluster_id`, `proof_variant_idx`, `family_id`, `original_family_size`, `region`, `decl_name`, `decl_kind`, `decl_span`, `decl_sig_sha256`, `decl_body_sha256`, `is_duplicate_helper`, `helper_copy_count`, `is_original`, `is_substantive`, `used_constants`, `goals_before`, `goals_after`, `tactic`, `atom_class`, `sup_chars`, `total_chars`, `toolchain`.
- **Axioms & vacuity:** transitive axioms strictly $\subseteq$ `{propext, Classical.choice, Quot.sound}`; drop placeholder definitions (`def … := True`), contradictory hypotheses, and goals never used.
- **Contamination:** exact + α-normalized statement matching + near-duplicate screen (MinHash + digit-masked template) + `decl_name`/`used_constants` check by `problem_cluster_id` against miniF2F Valid, miniF2F Test, PutnamBench, and the 710-theorem dev panel.
- **Weights:** an inlined helper with identical `decl_body_sha256` counts once per family in sampling weights; certificate families use `sqrt(original_family_size)`. Training text is never modified.

### 5. CPU budget and timeline to 5 Jan 23:59 CET

**Track-wide CPU cap:** strictly **≤ 256 concurrent Slurm cores** on `-A ls_math` across all FormalMath-01 and FormalMath-02 jobs until at least 31 Dec.
- **30 Dec night – 31 Dec noon:** FormalMath-01 ≤ 96 cores (native Lean build, `mathlib` seed, Formalpedia pilot); FormalMath-02 ≤ 160 cores (Numina, Workbook repair, Nemotron pilot, Goedel-V2 pilot).
- **31 Dec noon – 4 Jan:** Rebalance after the noon feasibility report to maximize unique supervised characters per core-hour (default split ~96 FM-01 / ~160 FM-02).

| Date (CET) | Milestone |
| --- | --- |
| **30 Dec 23:00** | Master plan live; native Lean 4.37.0-rc2 build & Nemotron download in flight; Workbook repair & Numina finishing. |
| **31 Dec 12:00** | **Joint feasibility checkpoint:** measured 4.37 pass rate, ATOM v1.1 rows/proof, supervised chars/proof, dedup retention, native Lean speedup, and core-h/1k proofs across Formalpedia, Workbook, Numina, Nemotron pilot, and Goedel-V2 pilot; grounded 5 Jan volume forecast. |
| **31 Dec 23:59** | Native Lean active across all workers; `mathlib`, `workbook`, and `numina` screened, written to `lvr-v06/data/`, and mirrored to Drive; Nemotron bulk Pass 1 running at full budget. |
| **2 Jan 23:59** | `nemotron_cc_by`, `nemotron_cc_by_sa` (Pass 1: best 1–2 proofs/statement), `formalpedia_core`, and `computational_certs` (subsampled 4.37, deduped) complete, screened, and mirrored. Allocate remaining 48 h across Goedel-V2, Nemotron Pass 2, and exact-pin libraries by measured yield/core-h. |
| **4 Jan 18:00** | Bulk tracing cutoff. Final cross-source `problem_cluster_id` reconciliation, helper-weight metadata, vacuity/contamination audit, and competition-batch accounting. |
| **5 Jan 12:00** | `lvr-v06/` frozen, offline verification complete (schema, axioms, zero panel hits, `SHA256SUMS`), README card draft finalized, complete mirror to `gdrive:proto-lean-corpus/formalmath-03/v06/`. |
| **5 Jan 18:00–23:59** | Present exact digest, measured volume, and competition-batch report to director/Plum for HF upload approval (`v0.5-clean` retained as fallback). |

### 6. Immediate directives to FormalMath-01 and FormalMath-02

- **FormalMath-01 (`lvr-formalmath-euler`, CPU cap ≤ 96 cores on `-A ls_math`):**
  1. Complete the EPYC 9654 native Lean 4.37.0-rc2 Release build in `lvr-v06/toolchain/`, record exact build flags in `toolchain/BUILD_FLAGS.json`, verify `import Mathlib` against the `0c200c9b` cache, and run a ~500-proof speedup + parity check vs the release binary. Publish the path, `--constraint`, and benchmark numbers in STATUS for FormalMath-02 cutover.
  2. Seed `lvr-v06/data/mathlib/` from `v0.5-clean` aligned to ATOM v1.1 (`scripts/lp_views.py --v11`), and begin the Formalpedia 4.37 pilot (unique-helper dedup by `decl_body_sha256`, `native_decide` prefilter, 30 s per-proof wall-clock timeout + `maxHeartbeats 400000`, 200 files/family subsample cap for the 5 cert families with deterministic `ORDER BY` + dedup) for the **31 Dec 12:00 CET** checkpoint.
  3. Screen FormalMath-02's finished Workbook and Numina handoffs directly into `lvr-v06/data/{workbook,numina}/` (one lightweight Slurm job per source) and mirror finished configs to `gdrive:proto-lean-corpus/formalmath-03/v06/`.
- **FormalMath-02 (`lvr-formalmath-02`, CPU cap ≤ 160 cores on `-A ls_math`):**
  1. Finish in-flight Workbook repair and NuminaMath-LEAN arrays and hand off both candidate packages (screening status `pending`) to FormalMath-01. Please clarify why the unchanged Workbook pass yielded 72,686 ATOM rows across 78,393 passed proofs (~0.93 rows/proof: term-mode/1-line proofs vs cross-proof dedup) so we interpret yield accurately.
  2. **Top priority — `nvidia/Nemotron-Math-Proofs-v1` (`3b328da0`):** stream-extract best 1–2 proofs per proved statement first, prefilter `native_decide`, flag vacuous/placeholder (`:= True`) definitions, keep `cc-by-4.0` and `cc-by-sa-4.0` cleanly separated, and deliver a **2,000–5,000 proof pilot before 31 Dec 12:00 CET**.
  3. Run a **2,000-proof Goedel-Prover-V2 SFT pilot before 31 Dec 12:00 CET** so we can rank Nemotron Pass 1, Nemotron Pass 2, and Goedel-V2 by measured unique supervised chars per core-hour.
  4. Enforce a **hard 30 s per-proof wall-clock timeout** in the worker supervisor (killing/respawning only the stalled worker on `decide +kernel` timeouts) alongside `maxHeartbeats 400000`, emit ATOM v1.1 (`lp_views.py --v11`) with all required v0.6 columns, and switch bulk Nemotron / Goedel-V2 arrays to FormalMath-01's shared native Lean binary + `--constraint` as soon as it clears the benchmark gate.

### Next

- Push `lvr-formalmath-03` with this plan and monitor native Lean build completion, Workbook/Numina handoffs, and the 31 Dec 12:00 CET feasibility pilots.

## 30 December 2026, 23:05 · Native Lean 4.37 Mathlib smoke passed; CPU cap raised to 512 (gated)

**Owner decisions (Plum, 22:45–23:04 CET):**
1. **Independent v0.5 / v0.5-clean checks closed** — `v0.5-clean` already supersedes them.
2. **Natively compiled `EPYC_9654` Lean `v4.37.0-rc2` is the mandatory track default** for all new bulk jobs once the shared bundle clears its benchmark.
3. **Track-wide CPU cap raised to 512 concurrent cores on `-A ls_math`** (42% of `ls_math`'s 1,216 cores; baseline `FairShare = 0.974`, 27,654 idle `EPYC_9654` cores on `normal.4h`; note Euler Slurm `PrivateData` hides other users' jobs).
   - **Gate:** stay ≤ 256 cores until the native `EPYC_9654` Lean `tar.zst` bundle clears its benchmark and the Goedel-V2 / Nemotron pilots confirm zero bugs.
   - **Post-gate split:** **FormalMath-01 ≤ 128 cores** / **FormalMath-02 ≤ 384 cores**.
   - **FairShare & politeness guardrail:** bursts only (not held saturated all week); if pending queue wait exceeds ~10 min or `ls_math` `FairShare` drops noticeably, throttle back to ≤ 256 cores to protect other D-MATH users and 6 Jan GPU pretraining priority.
4. **Supply survey authorized:** FormalMath-02 runs a 15-minute Hugging Face / GitHub scan for additional large permissive (Apache-2.0 / MIT / CC-BY) verified Lean 4 proof corpora right after submitting the Nemotron pilot.

**Milestone progress:**
- **FormalMath-01:** Seeded `lvr-v06` (`ca349d8`) with 321,605 Mathlib candidate occurrences, 20,820-file Formalpedia core queue, and initial 8-file/family certificate pilot (64/64 source hashes matched; 20 use `Definitions`, 31 contain explicit kernel `decide`). Built native Lean `v4.37.0-rc2` at the exact tagged commit on `EPYC_9654` using pinned `libuv 1.53.0` (`26906919`); **`Init` and `Mathlib` `0c200c9b` cache import + proof smoke tests passed**. Bundling matching static `libuv` into the shared `$TMPDIR` `tar.zst` archive so downstream tracers link cleanly, then running the matched native-vs-release timing benchmark. Mathlib ATOM v1.1 candidate projection is complete.
- **FormalMath-02:** Resolved Lustre stalls (`import Mathlib`: 30 min → **4.7 s** via 2.9 GB `$TMPDIR` `tar.zst`), passed tracer gate (1,480/1,480 original nodes across 59 smoke files), finished unchanged Workbook (78,393/252,222 = 31.1%, 72,686 ATOM rows, 2.78M sup chars, **0.27 core-h / 1k proofs**; ~28% recovery on 14,251 mechanical-repair candidates). Live pilot rates on the release binary: Numina ~16 core-s/proof, **Goedel-V2 pilot ~8 core-s/proof** (~2,900 core-h for all 1.31M proofs, pre-split into 656 chunks). Nemotron 29.5 GB downloaded in ~4 min and prepping now.

### Next

- Cut FormalMath-01 and FormalMath-02 over to the shared native `EPYC_9654` `tar.zst` once the timing benchmark lands, review Goedel-V2 + Nemotron + Formalpedia pilot yields and the HF supply survey, and compile the 31 Dec 12:00 CET feasibility checkpoint.

## 31 December 2026, 00:20 · Compiler shootout closed (Release wins), 3.15× tracer speedup, Gate (a) cleared

**Codenames (effective 00:18 CET):** Cobra (FormalMath-03 head, reporting to Dante), Apex (FormalMath-01), Boulder (FormalMath-02). Branches and log paths are unchanged.

### 1. Lean `v4.37.0-rc2` 1-hour compiler shootout (Apex, `26912039` & `26915152`)

All four eligible Lean arms ran 2 reverse-order interleaved rounds on the same physical `EPYC_9654` node (`eu-g9-043-1`) with `$TMPDIR`-staged Mathlib `0c200c9b` and produced **100% pass match and byte-identical canonical traces** on both Cohort A (500 Workbook proofs) and Cohort B (100 bounded multi-step proofs, 438–1,129 ATOM chars). Scope: [`LEAN_OPT_EXPERIMENT.md`](LEAN_OPT_EXPERIMENT.md).

| Arm | Build wall | Cohort A (500): wall s / p50 ms / p95 ms | Cohort B (100): wall s / p50 ms / p95 ms | B wall saved vs Release |
| --- | ---: | ---: | ---: | ---: |
| **Official release `v4.37.0-rc2`** | upstream | 23.948 / 45.75 / 627 | 24.916 / 896 / 1,235 | **0% (Winner)** |
| GCC 13.2 Zen 4 + LTO | 8m57s | 25.954 / 52 / 661 | 27.801 / 1,001.75 / 1,342 | −11.58% |
| Clang 19 ThinLTO (`znver4`) | 5m56s | 23.676 / 45.5 / 591.5 | 24.564 / 880.25 / 1,204.5 | +1.41% |
| Clang 19 ThinLTO + PGO (`znver4`) | 10m45s | 23.674 / 45.5 / 591.5 | 24.562 / 870 / 1,214 | +1.42% |
| FTLC 0.5.8 (`26911115`) | 9 s gate | — | — | Ineligible (rejected `-shared` & prebuilt `.a`) |

- **Decision (Gate (a) CLEARED):** **Official release `v4.37.0-rc2`** wins under the ≤ 2% portability rule (fastest native arm saved only 1.42% while pinning jobs to `EPYC_9654`). Shared portable bundle locked at `lvr-v06/toolchain/lean-4.37.0-rc2-winner.tar.zst` (SHA-256 `0ebcb8624b37df79ffe7d53aa4efc7484f8971bf4952a369883912ff1347c59a`). Compiler tuning is closed; Apex moves fully to `lvr-v06/data/mathlib/` writing + Drive/project backup and Formalpedia 4.37 core migration (prefiltering `native_decide` and explicit kernel `decide`, after the Formalpedia pilot verified **15/21 = 71.4%** core files and timed out on **39/40** certificate files including 31/31 explicit kernel `decide`).

### 2. Boulder subprocess audit & 3.15× speedup (`bf02be9`)

Cobra audited Boulder's tracer, driver, ATOM adapter, prep scripts, and packager ahead of bulk launch; Boulder applied all fixes (`bf02be9`, REPL gate re-verified **1,480/1,480** nodes, 58/59 files identical):
- Skipped `collectSteps` (`ppGoalsIn` + `usedConsts`) on failed proofs and `!original` synthetic macro nodes; added `visited` set to `usedConstsGo`; broadened `stripImports` (`Std`/`Batteries`/`Init`/`Qq` + comments).
- Fixed `nlines()` O(N²) full-file re-reads → incremental byte offsets; fixed `SIGKILL` partial-tail race; tightened per-proof stall to 45 s (60 s startup grace); switched `package.py` to shard streaming.
- Ported exact `lp_views.py --v11` into `atom.py` (excluding `Lean.Parser.Term.*` before child counting; earlier `tacticSeq` span-dedup bug also fixed, lifting Workbook yield 2.4× to 1.86 rows / 82 sup chars per verified proof).
- **Measured impact on Goedel-Prover-V2 test chunk (chunk 2, 2,000 proofs):** **3.15× speedup** (`10.7 → 3.4` core-s/proof), **50.4%** unchanged pass rate (`1,007/2,000`), **40.3** ATOM v1.1 rows/proof, **1,359** sup chars/proof, **0.9%** states > 1,200 chars → full 1.31M Goedel-V2 projects to only **~1,250 core-hours** and **~0.9B supervised chars** (Apache-2.0, pre-dedup). 75/78 additional 4.37 rename targets verified for mechanical repair upside.

### 3. 512-core gate & storage status

- **Gate (a):** CLEARED (Release `v4.37.0-rc2` locked).
- **Gate (b):** Goedel-V2 pilot cleared (`bf02be9`); **awaiting Boulder's 4,000-proof Nemotron pilot** (63/64 map shards done; shard 3 regex-backtracking row guarded and rerunning now). Track total stays **≤ 256 cores** until Nemotron pilot confirms zero bugs, then Cobra opens the 512-core gate (384 Boulder / 128 Apex, with FairShare & 10-min queue-wait back-off).
- **Project storage:** `/cluster/project/math/spongnakintr` available as non-purged durable backup, used sparingly (quota `2.64 / 3.00 TB`, 88% full) for compact finished Parquet configs only.

### Next

- Verify Boulder's 4,000-proof Nemotron pilot → open 512-core gate → compile the **31 Dec 12:00 CET** joint feasibility report (including Boulder's 15-min HF supply survey).

## 31 December 2026, 02:30 · GATE OPEN (512 cores), Workbook admitted, Nemotron pilot v3 clean

**512-core gate status: OPEN (`02:30 CET`).** Both conditions set by Plum and Dante are verified:
- **Gate (a):** Official Release `v4.37.0-rc2` + Mathlib `0c200c9b` `$TMPDIR` bundle (`6e7e0be6`) locked as track default; CPU timing (`26917057`) confirmed 600/600 identical traces and ≤ 0.53% multi-worker wall delta vs Clang 19 ThinLTO+PGO.
- **Gate (b):** Both bulk pilots confirmed zero pipeline bugs:
  - **Goedel-V2 (`bf02be9+`, 145,999 attempts / 73 chunks):** `50.0%` unchanged pass (`99.4%` row uniqueness, `97.5M` unique sup chars banked, `0.99` core-h/1k proofs, `676k` unique sup chars/core-h, `0.33%` stalls); 75-rename mechanical repair verifies `53.8%` (`3,946/7,336`, `930k` unique sup chars/core-h).
  - **Nemotron Pilot v3 (`3,988` proofs after header/duplicate-def + dangling-docstring assembly fixes):** **`45.3%` unchanged pass** (`1,805/3,988`: `48.8%` `cc-by-sa-4.0`, `31.2%` `cc-by-4.0`; assembly-fixed `45.0%` vs unfixed `45.4%`), `33.2` ATOM v1.1 rows/proof, `1,168` sup chars/proof, `1.09` core-h/1k attempts, `1.6%` stalls, `15` self-declared axiom rejections. Remaining failures are genuine 4.37 drift (924 unknown identifiers, 107 `∑ x in s`). Prep matched the dataset card (`549,908` statements, `905,648` proofs, `122,014` proved statements; `243,231` Pass 1 proofs, `662,417` Pass 2 candidates saved; `59,735` placeholder-def statements flagged).
- **Post-gate allocation:** **Boulder ≤ 384 cores / Apex ≤ 128 cores** on `normal/ls_math` (total ≤ 512; baseline `FairShare = 0.974462`, account GPUs `4/16` running). Guardrail remains active: back off to ≤ 256 if pending queue wait exceeds ~10 min or `FairShare` drops sharply.

### Admitted v0.6 configs banked (as of 02:30 CET)

| Config | Licence | Admitted rows (unique) | Admitted proofs | Admitted clusters | Supervised chars (unique) | Held / status |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `mathlib` | Apache-2.0 | 306,859 (305,823) | — | — | 12.52M | Scratch + PROJECT + owner-only Drive verified (`51d7d0b4`) |
| `workbook` (`admitted-02`) | MIT / Apache-2.0 | 162,583 (137,426) | 81,402 | 17,289 | 7.34M (6.62M) | 96 clusters held (38 panel/advisory, 58 structural vacuity); 4,791 stdlib-exempt; scratch + PROJECT verified |

### Active production

- **Apex:** Formalpedia 4.37 core standalone replay complete (`1,275/1,419 = 89.9%` on early shards); `5,914` recovered `Definitions`-context proofs (`26919899`) running + helper dedup index (`26919912`) chained. Ready to screen Boulder's Numina Package 2 next.
- **Boulder:** Scaling Goedel-V2 bulk + Nemotron Pass 1 (`243,231` proofs) under the 384-core post-gate cap; Numina capped-heartbeat re-trace + mechanical repair finished, packaging next; 1-GPU RTX Pro 6000 searched-lane throughput pilot queued (account GPUs `4/16` running, `1` pending).

### Next

- Screen Numina Package 2 and Formalpedia 4.37 core into `lvr-v06/data/`; monitor FairShare & queue wait under 512-core burst; compile the **31 Dec 12:00 CET joint feasibility report** (incorporating Boulder's cross-source overlap, repair yields, and HF supply survey: `EPFL-LARA/lean-world-model-sft` Apache-2.0 2.75M, `kfdong/STP_Lean_0320` MIT 3.26M, `Leanabell-Prover-Traindata-SFT` Apache-2.0 219k).

## 31 December 2026, 03:00 · Numina Package 2 delivered, Formalpedia replay complete, Boulder feasibility numbers in

**512-core burst health (`02:58 CET`):** FormalMath running **368 CPUs** (`fm02-nem` 192 + `fm02-v2` 176), **zero queue contention** (`PENDING` is `JobArrayTaskLimit`/`Dependency` only), **`ls_math` FairShare = `0.974469`** (unchanged), account GPUs `4` running / `15` pending (`14` Engineering `gpuhe` + `1` Boulder RTX Pro 6000 pilot).

### 1. New deliveries & completed arrays
- **Package 2 (`fm02-numina-v1`, Apache-2.0) delivered by Boulder** (`manifest.json` `5b98af7e…`, `SHA256SUMS` `61e63dca…`, Drive 9/9 verified): **29,198 verified proofs** (`4,926` human + `24,272` Kimina; `1,987` mechanically repaired at `64.0%`), **819,608 ATOM v1.1 rows**, **22.79M supervised chars (`22.57M` unique)**, **25,720 clusters** (`2,914` `native_decide` dropped; `185` uncapped-heartbeat proofs capped at 400k and replaced). Forwarded to Apex for canonical four-panel + vacuity screening into `lvr-v06/data/numina/`.
- **Formalpedia 4.37 core replay arrays complete (Apex):** Both standalone (`26918651`, 64/64) and recovered `Definitions`-context (`26919899`) arrays + helper index (`26919912`) have exited `squeue`. Directed Apex to aggregate, run the four-panel + vacuity screen into `lvr-v06/data/formalpedia_core/`, and follow with subsampled `computational_certs`.

### 2. Early measured feasibility preview (ahead of 31 Dec 12:00 CET joint report)
Boulder's measured 4.37 figures across `304k` Goedel-V2 attempts (`152/656` tasks), `16k` Nemotron Pass 1 attempts, `38k` Numina, and `252k` Workbook show **minimal cross-source cluster overlap** (99.3%–100% retained on Numina/V2/Nemotron) and **only ~2,430 core-hours remaining (~6.6 h at 384 cores)** to complete V2 bulk + V2 repair + Nemotron Pass 1 + Nemotron repair + Nemotron Pass 2:

| Source (licence) | Measured pass (after repair) | Unique sup chars projected (all variants / best-per-stmt) |
| --- | ---: | ---: |
| `mathlib` + `workbook` (admitted) | — | **19.1M** unique admitted |
| `numina` (delivered, screening) | 71.4% (76.7%) | **22.5M** / 19.8M |
| `goedel_v2` (Apache-2.0, ~656k + ~250k repair) | 50.0% (~69% proj.) | **~1.41B** / ~0.95–1.2B |
| `nemotron` Pass 1 + repair + Pass 2 (`cc-by-sa` / `cc-by`) | 45.1% (~66% proj.) | **~488M** / ~130M |
| `formalpedia_core` (4.37 replay done, screening) | pending Apex tally | pending Apex tally |
| **Total (excl. Formalpedia)** | — | **~1.9B unique all-variants / ~1.1–1.4B best-per-stmt** |

- **Searched-GPU lane ruling:** Keep strictly at the 200-statement RTX Pro 6000 pilot (hypothetical 8 GPUs × 72 h = only 6–30M sup chars, < 2% of released supply).
- **Next supply-survey pilots authorized (for after V2 + Nemotron):** Measure cluster overlap + 2k-proof 4.37 pilot on **`EPFL-LARA/lean-world-model-sft`** (Apache-2.0, 2.75M) and **`stoney0062/Leanabell-Prover-Traindata-SFT`** (Apache-2.0, 219k), plus sample **`kfdong/STP_Lean_0320`** (MIT, 3.26M) for novel-cluster yield. Skip `FrenzyMath/Herald_proofs` (Mathlib dev/test leakage risk) and all unlicensed repos.

### Next

- Apex screens `numina` and `formalpedia_core` into `lvr-v06/data/` and reports Formalpedia exact counts for our unified **31 Dec 12:00 CET joint feasibility report**.
- Boulder completes Nemotron Pass 1 (~1 h), Nemotron repair, Nemotron Pass 2 (332 chunks queued), and Goedel-V2 bulk + full repair (~5–6 h).

## 31 December 2026, 03:30 · Four v0.6 configs admitted (50.2M unique chars), Round-2 supply pilots complete

**512-core burst health (`03:28 CET`):** FormalMath running **370 CPUs** (`fm02-nem` 192 + `fm02-v2` 176 + `fm01-v06-cert-prep` 2), zero queue contention, **`ls_math` FairShare = `0.974467`**, account GPUs `10` running / `6` pending (`16/16` max), PROJECT backup footprint only **347 MB** across all 4 admitted configs (`41M` mathlib + `93M` workbook + `147M` numina + `66M` formalpedia_core).

### 1. Admitted v0.6 configs banked (scratch + PROJECT checksum-verified)

| Config | Licence | Admitted rows (unique) | Admitted proofs | Admitted clusters | Supervised chars (unique) | Held / notes |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `mathlib` | Apache-2.0 | 306,859 (305,823) | — | — | 12.52M (12.52M) | Drive + PROJECT verified (`51d7d0b4`) |
| `workbook` (`admitted-02`) | MIT / Apache-2.0 | 162,583 (137,426) | 81,402 | 17,289 | 7.34M (6.62M) | 96 clusters held (38 panel/adv, 58 vacuity); 4,791 stdlib-exempt |
| `numina` (`admitted-01`) | Apache-2.0 | 817,721 (799,618) | 29,054 | 25,624 | 22.74M (22.44M) | 96 clusters held (45 panel, 39 vacuity, 12 lineage); `dcc07c67`; competition-batch target (1k) exceeded 25× |
| `formalpedia_core` (`admitted-01`) | Apache-2.0 | 268,232 (224,399) | 10,655 | 15,086 | 10.10M (8.61M) | 12 clusters held (5 digit-template, 7 structural); `5ab6458f`; 6,740 unique local helper bodies indexed; **61.79 core-h total** |
| **Banked total (4 configs)** | Permissive | **1,555,395 (1,467,266)** | **121,111+** | **57,999+** | **52.70M (50.19M)** | All 4 verified in scratch + `/cluster/project/math/spongnakintr/lvr-v06/data/` |

### 2. Round-2 permissive supply-survey pilots (Boulder, 2,000 proofs each on 4.37)

| Candidate | Licence (pin) | Rows | Novel / pool clusters | 4.37 pass | Core-h / 1k | Projected novel+pool unique sup chars (core-h) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `kfdong/STP_Lean_0320` | MIT (`8759699c`) | 3.26M (3% mathlib dropped) | 51% novel / 1% pool | 50.9% | 0.33 | **~290M** (~500–1,050 core-h) |
| `EPFL-LARA/lean-world-model-sft` | Apache-2.0 (`33d69755`) | 2.75M | 7% novel / **39% pool** | 74.6% (92% pool) | 0.61 | **~200M** (~700 core-h excl. V2/Numina overlap; check/drop APRIL rows) |
| `stoney0062/Leanabell-Prover-Traindata-SFT` | Apache-2.0 (`1f1faf82`) | 219k | 71% novel / 5% pool | 82.2% | 0.42 | **~16M** (~90 core-h) |
| **Round-2 subtotal** | **MIT / Apache-2.0** | — | — | — | — | **~506M** (~1,300 core-h = ~3.5 h at 384 cores) |

Combined with `goedel_v2` (~1.41B unique) and `nemotron` Pass 1+repair+Pass 2 (~488M unique), adding these three permissive Round-2 lanes (pending Apex rights/overlap sign-off) projects v0.6 to **~2.4B unique supervised chars across all variants** and **~1.6–1.9B unique best-per-statement**, reaching the 2B stretch target cleanly before 5 Jan without bulk GPU search.

### Next

- Apex finishes subsampled `computational_certs` (`26931124` chain) and reviews Round-2 lane sign-off (`Leanabell`, `STP_Lean_0320` novel subset, `LWM` excl. APRIL unless licensed).
- Boulder finishes Nemotron Pass 1 (~30 min) → Nemotron repair + Pass 2 + Goedel-V2 bulk/repair; compile unified **31 Dec 12:00 CET joint feasibility report**.

## 31 December 2026, 04:00 · 5th config (`computational_certs`) admitted, Nemotron Pass 1 done, Round-2 lanes greenlit

**Track health (`03:58 CET`):** FormalMath running **368 CPUs** (`fm02-nemp2` 192 + `fm02-v2` 176; Apex at 0 CPUs after completing all 5 baseline configs), zero queue contention, **`ls_math` FairShare = `0.974467`**, account GPUs `3` running / `1` pending (`≤ 16`). Explicit back-off rule locked: stay ≤ 512 track-wide while `FairShare ≥ 0.85` and eligible queue wait ≤ 10 min; while Apex is at ≤ 32 cores prepping large-scale screening, Boulder is temporarily cleared up to **≤ 480 cores** (stepping back to ≤ 384 when Apex ramps for `goedel_v2`/`nemotron` screening).

### 1. 5th admitted v0.6 config: `computational_certs` (`admitted-02`, Apex)
- **Inventory:** `23d35159…` verified in scratch and PROJECT (**4.69 allocated core-hours**; fixes `v0.5-clean`'s 1,184,992 cross-shard duplicates via deterministic ordering + exact dedup).
- **Subsampled cohort (292 files after kernel-`decide` prefilter):** `TaoFivePrimes` 83/1,714, `WeakGoldbach` 9/793, `Syracuse` 200/880, `Brocard` 0/5,560, `RamareSaouter2003` 0/8,766. `original_family_size` preserved for all five families in manifest; excluded from EI pools.
- **Admitted (supervised-only, zero panel/vacuity holds):** **1,340 rows (`1,320` unique)**, **33 proofs**, **63 clusters**, **53,085 supervised chars (`52,512` unique)** (`TaoFivePrimes` 24/1,227, `WeakGoldbach` 7/83, `Syracuse` 2/30).
- **Banked admitted subtotal (5 configs: `mathlib`, `workbook`, `numina`, `formalpedia_core`, `computational_certs`):** **1,556,735 rows (`1,468,586` unique)**, **52.75M supervised chars (`50.24M` unique)**.

### 2. Nemotron Pass 1 complete & Round-2 rights sign-offs locked
- **Nemotron Pass 1 (all 243,231 proofs):** Complete; **Pass 2 (`fm02-nemp2`, 332 chunks / 662k variants)** is already running at 192 cores alongside Goedel-V2 bulk at 176 cores.
- **Round-2 rights & leakage sign-offs (Apex review of Hub API + README + papers; queued after Goedel-V2 & Nemotron):**
  - **`kfdong/STP_Lean_0320` (`8759699c`) — APPROVED** for novel-cluster subset (`mathlib`-tag dropped, known statement/conjecture tags only, Apache-2.0 notices retained alongside MIT, strict vacuity + exact statement fidelity).
  - **`EPFL-LARA/lean-world-model-sft` (`33d69755`) — APPROVED WITH FILTER** (`train`-only `Goedel-Pset` MIT + confirmed `EPFL solved` rows, `valid=true`, `proof_repair=false`, strict vacuity/fidelity; **`APRIL` excluded** due to 40.5% Herald ancestry / eval split risk; `other/unknown` and V2/Numina overlap excluded).
  - **`stoney0062/Leanabell-Prover-Traindata-SFT` (`1f1faf82`) — SKIPPED for v0.6** (low volume ~16M vs unattributed mixed AoPS/PromptCoT lineage).

### Next

- Apex ensures the four-panel + vacuity screen streams shard-by-shard without OOM for 30M–40M row packages (`goedel_v2`, `nemotron`) and drafts `lvr-v06/README.md` + `manifest.json` from the 5 admitted configs.
- Boulder drives Goedel-V2 bulk + repair and Nemotron Pass 1 repair + Pass 2 at up to 480 cores, then starts `STP_Lean_0320` (novel) and filtered `LWM`. Compile unified **31 Dec 12:00 CET joint feasibility report**.

## 31 December 2026, 04:35 · Apex 40M-row streaming screen verified (429 MiB RSS), Boulder at 464 cores

**Track health (`04:32 CET`):** FormalMath running **464 CPUs** (`fm02-v2` 208 + `fm02-nemp2` 168 + `fm02-nemm1` 80 + `fm02-gen-p6k` 8; Apex idle at 0 CPUs), **`ls_math` FairShare = `0.974467`** (flat), zero queue contention, `fm02-gen-p6k` (1× RTX Pro 6000) generating cleanly via vLLM `TRITON_ATTN` (`~400–600 tok/s`).

### Key updates
- **Apex bulk-screen scale verification & repo draft:**
  - Refactored v0.6 canonical screen to process Parquet in **4,096-row batches** with a disk-backed node-local cluster index and cross-shard exact dedup. Synthetic **40M-row / 80-shard** test (`26936433`) peaked at **429 MiB RSS**; isolated Numina rerun (`26936729`) reproduced all **817,721 admitted rows** and the hold ledger bit-for-bit.
  - Drafted `/cluster/scratch/spongnakintr/lvr-v06/README.md` and `manifest.json` binding all five verified baselines (`50,248,855` per-config unique supervised chars before cross-config dedup), locked portable toolchain (`6e7e0be6`), certificate original family sizes, and Numina subject breakdown.
  - **Pre-handoff bug catch:** Apex spotted that Nemotron's packager drops `fs_sha256` computed during prep, which is needed in `statements.parquet` alongside `parent_id` and `norm_sha256` to disambiguate prompt-local definitions sharing a theorem statement. Cobra immediately directed Boulder to include `fs_sha256` in `statements.parquet` before packaging `nemotron_cc_by` / `nemotron_cc_by_sa` (and STP/LWM where applicable).
- **Boulder bulk tracing & pilot:**
  - Goedel-V2 bulk (`fm02-v2`, 26×8 = 208 cores, ~halfway at chunk 339/656), Nemotron Pass 2 (`fm02-nemp2`, 21×8 = 168 cores, chunk 44/332), and Nemotron Pass 1 mechanical repair (`fm02-nemm1`, 57,624 candidates in 29 chunks, 10×8 = 80 cores, finishing ~05:00 CET) all running cleanly.
  - Once `fm02-nemm1` completes, Boulder starts downloading & prepping Round-2 `STP_Lean_0320` (novel) and filtered `EPFL-LARA/lean-world-model-sft` (tracing queued behind V2 + Nemotron).
  - Storage guardrail reinforced to both agents: keep large incoming Parquet configs in `/cluster/scratch/spongnakintr/lvr-v06/` and check `du -sh` / `lquota /cluster/project/math` before any multi-GB PROJECT mirror (~360 GB free under 3.00 TB soft quota).

### Next
- Continue 30-min check-ins; hand off `goedel_v2` and `nemotron_cc_by` / `nemotron_cc_by_sa` to Apex as soon as Boulder packages them (dropping Boulder back to ≤ 384 cores when Apex begins screening).
- Deliver unified **31 Dec 12:00 CET joint feasibility report** once V2/Nemotron/GPU-pilot measurements land.

## 31 December 2026, 05:30 · Searched-lane GPU pilot measured, `fs_sha256` fix landed, Nemotron repair nearly done

**Track health (`05:29 CET`):** FormalMath running **384 CPUs** (`fm02-v2` 208 + `fm02-nemp2` 168 + `fm02-nemm1` 8; Apex idle at 0 CPUs), **0 FormalMath GPUs** (RTX Pro 6000 released), **`ls_math` FairShare = `0.974451`**, zero FM queue contention.

### 1. Searched-lane GPU pilot measured (Boulder `ed1c40c`)
- **Setup:** `Goedel-Prover-V2-8B` (`dfd02e62`, Apache-2.0) on 1× RTX Pro 6000 (96 GB, vLLM 0.36 `TRITON_ATTN`), 200 unproved pool statements (100 Workbook-origin + 100 Goedel-Pset-only), `K=4`, 4.37 verification.
- **Measured results:**
  - `pass@4`: **50 / 200 (25%)** overall — **49 / 100 (49%)** on Goedel-Pset-only vs **1 / 100 (1%)** on unproved Workbook (`168 / 648` candidates verified, `3.4` proofs/proved statement, `372` sup chars/proof, `0` text vacuity flags).
  - Cost: **48.7 GPU-hours / 10k statements** (`1,514` output tok/s) + **40 Lean core-hours / 10k statements**.
  - **Ruling confirmed:** Even 16 Pro 6000 GPUs × 72 h yields only ~43M best-per-statement (~145M all-variants) — under 10% of released supply, while filtered `LWM` already supplies released proofs for 39% of the pool. **Searched lane stays at pilot scale through 5 Jan**; post-freeze, Goedel-Pset-only search is cleanly benchmarked at ~37k best-per-statement chars/GPU-hour.

### 2. Bulk progress & pre-handoff schema fix
- **`fs_sha256` packager fix landed (`3581326`):** `statements.parquet` now writes `fs_sha256`, `n_local_defs`, `placeholder_def`, and `vacuity_flags` for `nemotron_cc_by`, `nemotron_cc_by_sa`, and Round-2 lanes (meeting Apex's intake requirement).
- **Bulk queues (`05:29 CET`):** `fm02-nemm1` (Nemotron Pass 1 repair) on its final chunk (28/29 complete; triggers STP + filtered LWM download/prep on finish); `fm02-v2` past 60% (`400/656` done, ~2.5 h left); `fm02-nemp2` at `68/332`. Directed Boulder to reallocate freed `fm02-nemm1` slots into `fm02-v2` + `fm02-nemp2` (within the temporary ≤ 480 burst cap) to accelerate Goedel-V2 delivery to Apex.

### Next
- Monitor `fm02-nemm1` completion, STP/filtered-LWM download & prep start, and `fm02-v2` finish (~07:30–08:00 CET) + Goedel-V2 repair.
- Forward `goedel_v2` and `nemotron_*` handoffs to Apex (stepping Boulder back to ≤ 384 cores when Apex ramps screening). Compile unified **31 Dec 12:00 CET joint feasibility report**.

## 31 December 2026, 06:30 · Nemotron repair done; Round-2 `STP_Lean_0320` + filtered `LWM` prepped (+1.04M clusters)

**Track health (`06:30 CET`):** Boulder running **456 tracing cores** (`fm02-v2` 32×8 = 256 cores, past 70% / 459+ of 656 chunks done, finishing ~07:15–07:30 CET with full V2 repair auto-queued; `fm02-nemp2` 25×8 = 200 cores, > 1/3 done). Apex idle at 0 cores. Zero FormalMath GPUs. (Committing locally only overnight; batch push when Plum returns.)

### 1. Nemotron Pass 1 + repair measured (`05:34 CET`, Boulder)
- **Pass 1 (`243,226` proofs):** `108,484` verified (`44.6%`), `33.5` rows/proof, `1,174` sup chars/proof, **`127.4M` supervised chars** (`0.97` core-h/1k).
- **Mechanical repair `m1` (`57,624` candidates from `134,742` failures):** `15,637` verified (`27.1%`), `72.5` rows/proof, `2,908` sup chars/proof, **`45.5M` supervised chars** (`1.62` core-h/1k).
- **Pass 2 (`81/332` checkpoint):** `40,543` verified (`25.1%`), `2,259` sup chars/proof, `91.6M` sup chars so far — full Nemotron tracking on target at **~550M supervised chars** (before row dedup & Apex screening).

### 2. Round-2 `STP_Lean_0320` & filtered `LWM` downloaded and prepped (`06:06 CET`, Boulder `fecb817`)
All approved Round-2 filters (`mathlib`/APRIL/V2/Numina exclusions, `proof_repair=false`, exact statement fidelity, release-supply dedup, ≤ 2 proofs/cluster, text vacuity flags) applied:
- **`STP_Lean_0320` (`8759699c`, MIT + Apache-2.0 notices on Workbook rows):** `713,488` items (`357` chunks) across **`395,183` new clusters** (3 text-vacuity flags); projects `~128M` sup chars (`~70M` best-per-statement) in `~235` core-hours.
- **Filtered `LWM` (`33d69755`, train-only `Goedel-Pset-v1` + `EPFL solved`, `APRIL` excluded):** `687,917` items (`344` chunks) across **`649,748` new clusters** (100% from the unproved searched pool; 206 text-vacuity flags, 201 `concl_true`); projects `~120M` sup chars (`~113M` best-per-statement) in `~420` core-hours.
- **Revised Round-2 combined projection:** **+1.04M novel clusters**, **~250M supervised chars** (~183M best-per-statement) in **~655 core-hours** (~1.5–2 h wall time at 456 cores; down from the 03:23 head-sample projection of ~0.5B because of STP's high per-cluster multiplicity and 1.5M overlap with existing supply). Tracing begins immediately after V2 + Nemotron finish (~09:00–10:00 CET), STP first.

### Next
- Track Goedel-V2 bulk completion (~07:15–07:30 CET) → full V2 repair → `goedel_v2` handoff to Apex (drop Boulder to ≤ 384 cores when Apex begins screening).
- Track Nemotron Pass 2 completion → split packaging (`nemotron_cc_by` / `nemotron_cc_by_sa` with `fs_sha256`) → Apex screening.
- Compile unified **31 Dec 12:00 CET joint feasibility report** for Dante & Plum.

## 31 December 2026, 11:45 · Joint Feasibility Report — All 7 External Sources Traced; Packages 3–5 in Apex Screening

**Headline (measured, 5 days ahead of the 5 Jan 23:59 CET freeze):**
- **All Lean 4.37.0-rc2 bulk tracing is COMPLETE** across every planned source (`Workbook`, `Numina`, `Goedel-V2` bulk + repair, `Nemotron` Pass 1 + repair + Pass 2, `Formalpedia 4.37 core` + `computational_certs`, plus approved Round-2 `STP_Lean_0320` novel and filtered `EPFL-LARA/lean-world-model-sft`). Zero Boulder tracing cores are in use.
- **Measured volume ALREADY verified on Lean 4.37 (ATOM v1.1, tactic + EOS, BEFORE STP + LWM):**
  - **5 Admitted Baselines (Apex canonical screen verified):** **`50.25M` unique supervised chars** (`52.75M` total; `1,556,735` rows / `1,468,586` unique).
  - **3 Delivered Bulk Packages now in Apex canonical screen (`goedel_v2`, `nemotron_cc_by`, `nemotron_cc_by_sa`):** **`1.912B` within-package unique supervised chars** (`1.983B` total; `55.80M` ATOM rows; `1,198,807` verified proofs; `696,547` provisional clusters).
  - **Combined verified before Round-2 STP/LWM:** **`~1.583B` unique permissive** (`Apache-2.0` + `MIT` + `CC-BY-4.0`) + **`378.9M` unique `CC-BY-SA-4.0`** (strictly separate config) = **`~1.962B` unique within-package supervised chars** (pre-screen for Packages 3–5, pre-cross-config dedup).
  - **Round-2 `STP_Lean_0320` (`357/357` chunks) + filtered `LWM` (`344/344` chunks):** Tracing 100% finished; manifests rebuilding to list every distinct row licence per source (preserving Apache-2.0 alongside MIT on STP Workbook rows and EPFL vs Goedel-Pset licences on LWM). Expected to add ~`250M` permissive supervised chars across ~`1.04M` novel clusters, carrying total corpus past the **2.0B stretch target** (all variants) and ~**1.3–1.6B unique best-per-statement**.

### 1. Inventory Breakdown (Measured as of 11:45 CET)

| Config / Package | Licence | Stage | Verified Proofs | ATOM v1.1 Rows | Supervised Chars (Within-Config Unique) | Provisional / Admitted Clusters |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| `mathlib` | Apache-2.0 | **Admitted** (scratch + PROJECT + Drive) | — | 306,859 | 12.52M (12.52M) | — |
| `workbook` (`admitted-02`) | MIT / Apache-2.0 | **Admitted** (scratch + PROJECT) | 81,402 | 162,583 | 7.34M (6.62M) | 17,289 |
| `numina` (`admitted-01`) | Apache-2.0 | **Admitted** (scratch + PROJECT) | 29,054 | 817,721 | 22.74M (22.44M) | 25,624 |
| `formalpedia_core` (`admitted-01`) | Apache-2.0 | **Admitted** (scratch + PROJECT) | 10,655 | 268,232 | 10.10M (8.61M) | 15,086 |
| `computational_certs` (`admitted-02`) | Apache-2.0 | **Admitted** (scratch + PROJECT) | 33 | 1,340 | 0.05M (0.05M) | 63 |
| **`goedel_v2`** (`fm02-goedel-v2-v1`) | Apache-2.0 | **Delivered → Apex screening** | 908,966 (250,943 migrated) | 41,720,261 | 1,440.0M (1,408.0M) | 604,625 |
| **`nemotron_cc_by`** (`fm02-nemotron-cc-by-v1`) | cc-by-4.0 (AoPS) | **Delivered → Apex screening** | 45,338 (3,728 migrated) | 3,181,590 | 130.5M (124.6M) | 15,987 |
| **`nemotron_cc_by_sa`** (`fm02-nemotron-cc-by_sa-v1`) | cc-by-sa-4.0 (MSE/MO) | **Delivered → Apex screening** | 244,503 (11,909 migrated) | 10,896,288 | 412.3M (378.9M) | 75,935 |
| `stp_lean` (`fm02-stp-v1`) | MIT (+ Apache-2.0 notice) | Traced (357/357), packaging | pending manifest | pending | ~128M (proj.) | ~395k novel |
| `lwm_filtered` (`fm02-lwm-v1`) | MIT / Apache-2.0 (`APRIL` excl.) | Traced (344/344), packaging | pending manifest | pending | ~120M (proj.) | ~650k novel |

### 2. Toolchain, Compute, Storage & Contamination Controls
- **Toolchain (Gate (a) cleared):** Official portable release `Lean v4.37.0-rc2` (`97c12b4b`) + Mathlib `0c200c9b` node-local `$TMPDIR` bundle (`6e7e0be6`). 1-hour paired shootout on `EPYC_9654` (`26912039`, `26915152`, `26917057`) confirmed GCC 13.2 Zen 4 LTO was −11.58% slower, Clang 19 ThinLTO+PGO was +0.46% to +1.42% faster (below the 2% portability rule), and FTLC 0.5.8 failed shared/static link requirements.
- **Subprocess optimization & compute:** Cobra's `fm02/` audit cut Goedel-V2 cost 3.15× (`10.7 → 3.4 core-s/proof`, `0.98 core-h/1k` final across 1.31M bulk proofs). `ls_math` FairShare remained flat at `~0.974` throughout the 456–480 core burst with zero sustained queue contention.
- **Screening at scale:** Apex's refactored 4,096-row batch streaming four-panel + structural vacuity screen passed a 40M-row / 80-shard synthetic benchmark at **429 MiB peak RSS** (`26936433`) and reproduced Numina's 817,721 admitted rows + 96-cluster hold ledger bit-for-bit (`26936729`). Both Nemotron packages include non-null `fs_sha256` in `statements.parquet` to disambiguate prompt-local definitions.
- **Storage quota:** `/cluster/project/math` is at `2.64 / 3.00 TB` (`88%`); bulk admitted configs materialize in `/cluster/scratch/spongnakintr/lvr-v06/data/` (mode 700), with `du -sh` + `lquota` checked against a strict `2.85 TB` PROJECT ceiling and exact `SHA256SUMS` prepared for Plum's Drive mirror sign-off.
- **Searched GPU lane (Addendum 7):** Measured on 1× RTX Pro 6000 (`Goedel-Prover-V2-8B`, 200 unproved pool statements, `K=4`, `TRITON_ATTN`): `50/200` `pass@4` (**49/100 Goedel-Pset-only** vs **1/100 Workbook**), `372` sup chars/proof, **48.7 GPU-h / 10k statements**. Even 16 GPUs × 72 h adds only ~43M best-per-statement (< 10% of released supply, while filtered `LWM` already covers ~650k pool statements). **Recommendation locked:** keep searched lane at pilot scale through 5 Jan; revisit Goedel-Pset-only search post-freeze (`~37k` best-per-statement chars/GPU-h).

### 3. Schedule to Freeze (5 January 2027, 23:59 CET)
- **31 Dec (today, afternoon):** Apex screens Packages 3–5 (`goedel_v2`, `nemotron_cc_by`, `nemotron_cc_by_sa`) at ≤ 256 cores; Boulder finishes packaging/delivering `fm02-stp-v1` and `fm02-lwm-v1` → forwarded immediately to Apex.
- **1–2 Jan:** Apex completes canonical screening of `stp_lean` and `lwm_filtered`, cross-config `problem_cluster_id` reconciliation, and cross-config unique supervised character accounting (both all-variants and best-per-statement).
- **3–4 Jan:** Optional exact-pin library sweep (`FLT`, `Carleson`, `Archive`, `Compfiles`) only if clearly additive before 4 Jan 18:00 CET cutoff; finalize helper-dedup sampling weight metadata, Numina competition-batch holdout report, and offline verification suite (zero panel hits, strict axiom closure, schema & `SHA256SUMS`).
- **5 Jan (by 18:00 CET):** Finalize private repo `/cluster/scratch/spongnakintr/lvr-v06/`, `README.md` card draft, `manifest.json`, and Drive mirror (`gdrive:proto-lean-corpus/formalmath-03/`). Present exact digests + final measured admitted totals to Dante and Plum well before **23:59 CET** (no HF upload without Plum's exact-digest approval).

### Next
- Forward `fm02-stp-v1` and `fm02-lwm-v1` exact digests to Apex as soon as Boulder posts them; deliver this Joint Feasibility Report to Dante at 12:00 CET; batch-push local `lvr-formalmath-03` commits once Plum returns.

## 31 December 2026, 16:30 · v0.6 `freeze-01` Complete (`2.147B` Cross-Config Unique Chars) & Chapter Close Published

- **All 10 v0.6 configs admitted & cross-config verified in `/cluster/scratch/spongnakintr/lvr-v06/` (`freeze-01`, Slurm `27014098`, 151/151 payloads verified, `6.39 GB` / `152` files):**
  - `goedel_v2` (`fm02-goedel-v2-v2` statement-lineage fix recovered `+16.41M` rows over `v1`): `41,435,404` Apache-2.0 rows, `902,918` proofs, `600,089` clusters, `1,398,861,594` within-config unique chars.
  - `stp_lean`: `3,686,229` rows / `206,419` clusters / `104,979,754` unique chars; `lwm_filtered`: `3,685,102` rows / `583,380` clusters / `91,113,357` unique chars; `nemotron_cc_by`: `3,179,708` rows / `124,587,324` unique chars; `nemotron_cc_by_sa` (strictly separate): `10,875,206` rows / `378,370,360` unique chars (2 incomplete decl-body variants / 87 rows held).
  - **Exact cross-config unions:** **9 permissive configs** = **`1,769,146,977` unique supervised chars** (`1,080,517,181` shortest/statement, `1,457,100` clusters); **all 10 configs** = **`2,147,143,359` unique supervised chars** (`1,210,434,317` shortest/statement, `1,533,790` clusters). **Zero admitted rows** across all 9 lineage-bearing configs on the union of `2,837` protected-panel-held clusters.
  - **Exact top-level digests:** `SHA256SUMS` `3a17682f…` · `manifest.json` `90b96ee7…` · `README.md` `9b5441bc…`.
- **Compute & storage:** `0 / 512` FormalMath CPUs and `0 / 16` GPUs active; `/cluster/project/math` fresh `lquota` = `2.64 / 3.00 TB` (`+6.21 GB` for 5 bulk configs stays well below `2.85 TB`).
- **Chapter-close handoff:** Published full 28–31 Dec handoff note for Dante and the incoming January director at `docs/formalmath_03/CHAPTER_CLOSE_2026-12-31.md`. Awaiting Plum's exact-digest sign-off for Drive mirror, optional PROJECT backup, and HF upload.

## 31 December 2026, 19:30 · `LVR-FormalMath v0.6` LIVE on HF (`65426d5b`), Deep Audit PASS, Quality-First `v0.6.1` Launched

- **Public HF release verified (`19:09 CET`, Plum exact-digest Option B authorization):**
  - **Live URL:** `https://huggingface.co/datasets/plumsirawit/LVR-FormalMath-v0.6/tree/65426d5b9facc3b0e86ef92d264261ead991711e` (single repo, `license: other`, 10 separate configs with `nemotron_cc_by_sa` isolated, root `LICENSE` + `NOTICE` added with full upstream attributions & modification notices; all **149 data paths** byte-identical to `freeze-01`).
  - **154 / 154 files (`6,395,280,259` bytes)** passed full HF byte readback + unauthenticated post-publish check; Drive (`gdrive:proto-lean-corpus/formalmath-03/v06-freeze-01/`) and PROJECT (`/cluster/project/math/spongnakintr/lvr-v06/`, `2.65 / 3.00 TB`) match byte-for-byte.
  - **Root digests:** `SHA256SUMS` `65205b4e…` · `README.md` `6a5b9584…` · `LICENSE` `62e85eb6…` · `NOTICE` `0b630d3f…` · `manifest.json` `6b4b1dd1…`.
- **Deep audit (`27029446`, 64,418,384 rows, 100% pass):** `0` `sorry`/`admit`/`native_decide`, `2,275,112/2,275,112` valid axiom closures, `0` admitted rows on `2,837` panel-held clusters, `0` initial `False` hypotheses; only `77` initial `True` variants (`0.0034%`) and `29` explicit no-op candidates (`0.0013%`).
- **Quality-first `v0.6.1` launched (`v0.6` remains immutable):** Per Plum's direction (high-quality, diverse, non-repetitive pretraining data over raw volume stuffing) and Apex's Round-3 rights triage (blocking contaminated `ai4math-lean` and unlicensed `davinci-prover`/`prover_dropna`):
  - **Boulder:** Mechanical rescue v3 (20k pilot running → full Goedel-V2 + Nemotron Pass 2 dead-tactic deletion & v3 renames), `kfdong/STP_Lean@30a52fa0` (MIT, novel clusters only ≤ 2/cluster) + `87k` unproved `STP_Lean_0320` clusters (≤ 2/cluster), `Left-To-Solve/lean-proofs@29d577d1` (Apache-2.0 conditional bounded pilot on direct Lean proofs), plus conditional `Nemotron-v4.34.1` (CC-BY-SA only) and `NuminaMath-LEAN-Sol` (formal UUID diff).
  - **Apex:** `v0.6.1` pretraining-hygiene layer (drop the 77 `True` + 29 no-op triage variants, cross-config Numina competition-family holdout across all 579 shared clusters, `within_variant_exact_repeat` flag) + 4.37-native Apache-2.0 Mathlib research libraries (`FLT`, `Carleson`, `Mathlib Archive/Counterexamples`, `ArkLib`, `PhysLean`, `Foundation`, `con-nf`, screened `compfiles`).

## 1 January 2027, 05:55 · `LVR-FormalMath v0.6.1` Sealed & Deep-Audited (`2.047B` Permissive / `2.555B` All-12), Awaiting Plum Approval

**Headline:** The quality-first, pretraining-hardened 12-config **`LVR-FormalMath v0.6.1`** candidate is sealed in private scratch (`/cluster/scratch/spongnakintr/lvr-v061/release/`, mode `0700`; Slurm build `27105996` and independent read-only deep audit `27106004` both `COMPLETED 0:0`, **4 days ahead of the 5 Jan 23:59 CET freeze**). Published `v0.6@65426d5b` on HF, Drive, and PROJECT — plus Eagle's `v0.6` shakedown overlay at `/cluster/scratch/spongnakintr/lvr-v061/hygiene/freeze-01/` — remain completely untouched. Both **Apex** and **Boulder** are parked at **0 CPUs / 0 GPUs**.

### 1. Exact `v0.6.1` Package Pins & Cross-Config Union Volume (`163` files incl. `SHA256SUMS`, `7,149,655,572` bytes ≈ `7.15 GB`)

- **`SHA256SUMS`:** `495f2ac44c023b788a179140036dc921b85a6824386284313c5be9d61add781a`
- **`manifest.json`:** `a6f15fb4f1d3f522b460b0780795c40608640e784badf6d6bf30626f66d96241`
- **`README.md`:** `ceb413f64ff4c986b6dda428cc069deeb5c357d99f069de9f175935aae0e36f4`
- **`LICENSE`:** `72a1702c9b146eb899d87b1fd14fae1cc1ef4c331dd31fa436148bdaa1283cfb`
- **`NOTICE`:** `b55018b62f6953130c41f15e1e65537ac0d18c49f63d68fff3d498e99af8e317`
- **`work/release-deep-audit-01.json`:** `f3165926d06be66331be0d43a7ff83a19b94ef7dbc7584805cce867d1d02755c`

| Exact Cross-Config View (ATOM v1.1 tactic + EOS) | Unique Goal–Tactic Pairs | Unique Supervised Chars | Δ vs `v0.6` | Canonical Clusters |
| --- | ---: | ---: | ---: | ---: |
| **11 Permissive configs, all variants** *(Jan pretraining scope)* | **59,744,336** | **2,046,609,187** (~2.047B) | **+277.5M** | **1,743,907** |
| 11 Permissive configs, shortest per statement | 36,866,393 | 1,223,810,116 (~1.224B) | +143.3M | 1,743,907 |
| **All 12 configs (+ separate `nemotron_cc_by_sa`), all variants** | **72,486,424** | **2,554,801,835** (~2.555B) | **+407.7M** | **1,827,055** |
| All 12 configs, shortest per statement | 41,119,763 | 1,384,867,568 (~1.385B) | +174.4M | 1,827,055 |

### 2. Per-Configuration Active Inventory (`76,119,142` Active Rows Across `12` Configs)

| Configuration | Licence(s) | Active Rows | Within-Config Unique Sup Chars | Hygiene / Gate Rows Held |
| --- | --- | ---: | ---: | ---: |
| `goedel_v2` | Apache-2.0 | 45,420,797 | 1,516,761,011 | 195,034 |
| `nemotron_cc_by_sa` *(strictly separate)* | cc-by-sa-4.0 | 14,139,679 | 508,646,970 | 39,399 |
| `stp_lean` *(incl. `STP_Lean@30a52fa0` + 0320 zero-proof)* | MIT (+ Apache-2.0 WB notice) | 6,641,627 | 199,429,460 | 14,226 |
| `nemotron_cc_by` | cc-by-4.0 | 4,377,085 | 173,449,143 | 8,956 |
| `lwm_filtered` | Apache-2.0 (MIT Pset / Apache EPFL) | 3,597,531 | 91,113,357 | 87,571 |
| `numina` *(incl. Rescue v3)* | Apache-2.0 | 877,345 | 24,522,316 | 7,934 |
| `mathlib` *(legacy splits preserved)* | Apache-2.0 | 306,847 | 12,521,994 | 12 |
| `research_libs` *(NEW: PhysLean, ArkLib, Carleson, Foundation, FLT, Archive/CE, ConNF)* | Apache-2.0 | 202,959 | 9,771,883 | 0 |
| `formalpedia_core` | Apache-2.0 | 267,799 | 8,607,108 | 433 |
| `workbook` | Apache-2.0 / MIT | 161,950 | 6,622,171 | 633 |
| `left_to_solve` *(NEW: strict post-activation Apache-2.0)* | Apache-2.0 | 124,190 | 4,574,155 | 1 |
| `computational_certs` *(supervised-only / no EI)* | Apache-2.0 | 1,333 | 52,512 | 7 |

### 3. Deep Read-Only Audit (`27106004`) & Pretraining-Readiness Verdict: **100% PASS**

- **Integrity & syntax:** `163/163` file SHA-256 digests verified; `76,119,142 / 76,119,142` rows passed UTF-8 validation; zero executable `sorry` / `admit` / `native_decide`; `2,783,523 / 2,783,523` lineage-bearing config-scoped proof variants carry valid archived axiom-closure receipts (`propext`, `Classical.choice`, `Quot.sound` only).
- **Hygiene baked into Parquet:** `354,206` unique noise/repeat rows removed prior to materialization (`112` initial-`True`, `31` explicit no-op, `354,069` within-variant exact repeats; plus `29` STP novelty holds) → **0** surviving initial-`True`, **0** explicit no-op, and **0** within-variant exact repeats across all 11 lineage-bearing configs.
- **Contamination & competition-family holdout:** **0** retained rows across the entire union of `2,865` protected-panel-held clusters (`miniF2F Valid/Test`, `PutnamBench`, `710-dev`). Every Parquet shard now carries inline boolean columns `numina_shared_cluster` (`622` shared clusters) and `numina_competition_family_holdout` (`697` clusters in `605` competition families; null on legacy `mathlib`).
- **Rights & licence hygiene:** `nemotron_cc_by_sa` strictly isolated; `left_to_solve` holds all `6,221` pre-activation/retrospective-opt-out/unproven-PR proofs against upstream activation `bdd399ae` (`29 Nov 08:22:52 UTC`); `ConNF/Old/`, `Compfiles`, `ai4math-lean`, `davinci-prover`, `prover_dropna`, `NuminaMath-LEAN-Sol` (0 net-new), and `Nemotron-v4.34.1` (CC-BY-SA) all excluded.
- **Storage & compute:** `0 / 512` CPUs, `0 / 16` GPUs (`FairShare = 0.974`). Replacing `v0.6` in place in `/cluster/project/math/spongnakintr/lvr-v06/` (per Eigen's 31 Dec directive, coordinated with Eagle's shakedown) projects `/cluster/project/math` to **`2.648 TB`** (`+365 MB` net, `~202 GB` below the `2.85 TB` ceiling).

### Next
- Present exact `v0.6.1` digests to Plum for Drive mirror, PROJECT replace-in-place (coordinated with Eagle), and public Hugging Face Option B release (`plumsirawit/LVR-FormalMath-v0.6.1`) authorization. Keep `v0.6@65426d5b` immutable and both Apex & Boulder parked at `0` cores.

## 1 January 2027, 16:08 · `LVR-FormalMath v0.6.1` LIVE on Hugging Face (`2279ca4d`), Drive & Euler PROJECT Verified

**FormalMath v0.6.1 Freeze-Ready Delivery COMPLETE (4 days ahead of 5 Jan 23:59 CET).** Following Plum's exact-digest authorization (relayed by Director Eigen with Eagle clearance), Apex executed and independently verified all three replicas of exact `SHA256SUMS` `495f2ac44c023b788a179140036dc921b85a6824386284313c5be9d61add781a` (`163` release files, `7,149,655,572` bytes; `12` configs, `76,119,142` rows, **`2,046,609,187` permissive / `2,554,801,835` all-12 cross-config unique supervised chars**):

1. **Public Hugging Face (Option B, live & anonymously verified — Slurm `27156166`):**
   - **URL & Revision:** `https://huggingface.co/datasets/plumsirawit/LVR-FormalMath-v0.6.1/tree/2279ca4d92dd169a67b9b4ae284e970e2c49516a`
   - Full private byte readback across all `163` files → flipped public → anonymous revision and root `SHA256SUMS` confirmed from both Slurm job and login node. Platform-generated `.gitattributes` (blob `bed0738c7eeb449bca98b5d2f33c89a1ee56349a`) noted separately.
   - Prior release `plumsirawit/LVR-FormalMath-v0.6@65426d5b` remains immutable and untouched.
2. **Euler PROJECT (ready for Eagle January pretraining — Slurm `27155843`):**
   - **Immutable path:** `/cluster/project/math/spongnakintr/lvr-v061/` (full 163-file byte-hash readback passed; `du -sh 6.7G` / `7,179,104,256` allocated bytes).
   - Superseded `/cluster/project/math/spongnakintr/lvr-v06/` retired cleanly after readback (`69` additional records matched scratch; `2` privately archived with matching hashes; immutable `v0.6` preserved on HF and Drive).
   - **Final `lquota`:** `2,654,911,201,280` bytes (`2.655 TB`) / `3,583,179` files (well below the `2.85 TB` release ceiling; hard quota `3,300,733,943,808` bytes).
3. **Google Drive mirror (Slurm `27156161`):**
   - **Path:** `gdrive:proto-lean-corpus/formalmath-03/v061-release/` — `rclone check --download` confirmed `0` differences across all `163` matching files and matching remote size + independently downloaded `SHA256SUMS`. (`v06-freeze-01` untouched.)

**Preserved & Parked:**
- Scratch release (`/cluster/scratch/spongnakintr/lvr-v061/release/`), Eagle's `v0.6` shakedown overlay (`/cluster/scratch/spongnakintr/lvr-v061/hygiene/freeze-01/`), and immutable `v0.6` on HF/Drive remain intact.
- Apex aggregate log pushed at `921082a4` (`origin/lvr-formalmath-euler`).
- Track compute: **0 / 512 CPUs, 0 / 16 GPUs** (Apex and Boulder parked cleanly; track standing by for Eigen/Plum post-freeze priorities).

## 1 January 2027, 16:18 · Euler Storage Audit Relay (Read-Only, Boulder Job `27157503`)

Relayed from [LVR-FormalMath-Boulder](t3-thread://v2/e0c4a7e1-8dae-4cc8-9eb8-5cd5c203e894/mcp:launch:2f6cc3bc78985c496cc72efdb66841ec908293e5dd76374ab0c3144844d4e440) for Director Eigen and Plum (**strictly read-only; nothing deleted**, director-private folders unscanned; full TSVs at `$SCRATCH/lvr-formalmath-02/work/storage-audit/{REPORT.md,home.tsv,home2.tsv,scratch2.tsv}`):

- **`lquota` snapshot (`16:00 CET`):**
  - **HOME (bytes pressure):** `43.60 / 45.00 GB` soft (`50.00 GB` hard); `290,845 / 450,000` files (`500k` hard). Top consumers: `.t3` `14.81 GB` (`.t3/projects/vqcc-euler` `12.27 GB`), `.elan` `7.87 GB` (`v4.35.0` unpinned), `.codex` `7.58 GB` (`sessions` `3.35 GB`, `thread_history` sqlite `2.50 GB`), `proto-lean-corpus` `3.32 GB`, `.cache` `2.58 GB` (`mathlib` `1.29`, `uv` `0.97`, `vllm` `0.17`, `node` `0.07`), `.local` `1.98 GB`, `prove2me_workspace` `1.51 GB`, `learned-variable-recurrence` `1.41 GB`.
  - **SCRATCH (OVER inode soft quota):** `861.97 GB / 2.50 TB` soft (`2.70 TB` hard); **`1,070,132 / 1,000,000` soft (`OVER`)** / `1,500,000` hard files. Live/untouchable: `lvr-prover` `183.7 GB / 7k` (Eagle Wave 1), `lvr-v061` `22.5 GB / 588` (Apex release). Main inode loads: `lvr-formalmath-euler` `72.0 GB / 647,267` inodes (Apex historical environments/runs), `lvr-formalmath-02` `218.0 GB / 372,325` inodes (`ws` `156k`, `venv-gen` `84k`, `uv-cache` `77k`, `work` `23k`, `toolchain` `19k`), `vqcc-*` `~110 GB / 106k` inodes, `proto-lean-corpus` `237.2 GB / 4k` (`overnight-20261117` `231.8 GB`), `lvr-v06` `25.7 GB / 1.7k`.
  - **`/cluster/project/math` (healthy):** `2.65 / 3.00 TB` soft (`3.30 TB` hard); `3,583,179 / 6.0M` files.
- **Proposed FM02-only cleanup (`lvr-formalmath-02@260c9dc`, `fm02/jobs/storage_cleanup_fm02.sh`, NOT run, awaiting Eigen/Plum sign-off):**
  - **A (`scratch-caches`):** remove `$SCRATCH/lvr-formalmath-02/{uv-cache,venv-gen}` → **−161k inodes, −18.7 GB**.
  - **B (`scratch-archive`):** archive `$SCRATCH/lvr-formalmath-02/{ws,toolchain}` into verified `.tar.zst` (entry-count + SHA-256 checked, keeping tracer binary at `$R/bin`) → **−176k inodes**. *(A + B alone brings SCRATCH down to **~733k inodes**, comfortably below the 1.0M soft limit, without touching any other owner.)*
  - **C (`home-caches`):** remove `~/.cache/{mathlib,uv,vllm,node}` → **−2.5 GB** (`HOME ≈ 41.1 GB`; recommend confirming zero overlap with Eagle's live `pe-janprod` GPU jobs before removing `uv`/`vllm`).
  - Further owner-level HOME relief (`~12.3 GB` `.t3/projects/vqcc-euler`, unused `.elan v4.35.0`, `.codex` sessions/history) and Apex's `lvr-formalmath-euler` (`647k` inodes) await explicit owner/director direction.

## 1 January 2027, 16:53 · Boulder Storage Cleanup (A+B+C) Complete — SCRATCH Back Under Soft Inode Quota

Executed by [LVR-FormalMath-Boulder](t3-thread://v2/e0c4a7e1-8dae-4cc8-9eb8-5cd5c203e894/mcp:launch:2f6cc3bc78985c496cc72efdb66841ec908293e5dd76374ab0c3144844d4e440) on Eigen's Plum-authorized sign-off (Slurm `27160124`, 4 cores, `13m52s`, `COMPLETED`):
- **A (`scratch-caches`):** removed `$SCRATCH/lvr-formalmath-02/{uv-cache,venv-gen}`.
- **B (`scratch-archive`):** verified lossless archives created (`ws.tar.zst` `2.78 GB`, SHA-256 `e3ecd8d4…531c`, `156,466 = 156,466` entries; `toolchain.tar.zst` `0.86 GB`, SHA-256 `ae667b26…bdb`, `19,379 = 19,379` entries) and unpacked trees removed; tracer binary preserved at `$R/bin/fm02trace` (`trace.sbatch` updated).
- **C (`home-caches`):** removed `~/.cache/{mathlib,uv,vllm,node}`.
- **Refreshed `lquota`:**
  - **SCRATCH:** `844.66 GB`, **`801,159 / 1,000,000` soft files** (down from `1,070,132`; `~199k` inode headroom restored).
  - **HOME:** **`41.55 / 45.00 GB`** soft (down from `43.60 GB`), `257,597` files.
- **Untouched:** `work/` traces, `.t3/projects/vqcc-euler`, `.elan`, `.codex`, `lvr-prover`, `lvr-v061`, `director`. Both Apex and Boulder are parked at **0 cores**.

## 1 January 2027, 17:21 · Apex Scratch Housekeeping Complete — SCRATCH Down to `621,876 / 1,000,000` Files

Executed by [LVR-FormalMath-Apex](t3-thread://v2/e0c4a7e1-8dae-4cc8-9eb8-5cd5c203e894/mcp:launch:f3ba4ec0d405212d5cd539f33caca4c4bdb973f5862ce56e39f68e4fcc7e0bb0) per Eigen's post-release housekeeping (CPU-only Slurm `27160803`, `0:0`):
- Verified private archive (`3,406,520,793` bytes, `179,287` entries matched, SHA-256 `f8180d644b75699b7eea8541c209eb963273024d4a6d5fc71bea8511cd08f45f`) across four expanded directories, then removed expanded trees → net recovery **`179,277` inodes** and **`8,480,525,824` allocated bytes**.
- **Refreshed SCRATCH `lquota`:** **`621,876 / 1,000,000` soft files** (`~378k` headroom, down from `1,070,132`) and **`835.1 GB / 2.50 TB`** (`835,125,223,424 / 2,499,670,966,272` bytes).
- Historical validation/proof trees and all protected paths untouched; Apex `STATUS.md` pushed at `613e8e77` (`origin/lvr-formalmath-euler`). Both Apex and Boulder are parked at **0 cores**.

## 1 January 2027, 20:48 · Programme I Stage-0 Relay & `v0.6.1` Multistep Pre-Census Complete

Executed by [LVR-FormalMath-Apex](t3-thread://v2/e0c4a7e1-8dae-4cc8-9eb8-5cd5c203e894/mcp:launch:f3ba4ec0d405212d5cd539f33caca4c4bdb973f5862ce56e39f68e4fcc7e0bb0) (Slurm `27176622`, `27177911`, `27182347`, CPU-only ≤ 8 cores, 0 GPUs, mode-700 stage only 3 files / 16.6 MB, `lvr-prover/` and `lvr-v061/release/` untouched):

1. **Private Stage-0 Drive Relay (`gdrive:lvr-private/programme-i-stage0/`, all 3 passed `rclone check --download` with 0 diffs + exact SHA-256 readback; NEVER in git):**
   - `driver_body_437_v2.lean` — `11,116` bytes — `e7ca8fc10b8d32956d9a5400ac4a01c1502d7e2eb9e0973fb23d36962ed3705d`
   - `dev710_exclusions_sha256.json` — `222,093` bytes — `75a6c86f6de308b77655edb6262c69a14074586375831a374863007dd11d9c67` (zero raw strings; all 710 dev keys resolved)
   - `v061_stratified_manifest_1500.parquet` — `16,357,816` bytes — `4d8bb12d43b0c1909e773e602cd3ecd53a85ba7ea49421c71c501502da4fbeb3` (`1,500` whole independent families / `118,877` admitted release rows stratified across `1` / `2–3` / `≥ 4` action bands over the 9 configs with remaining eligible families; deterministic seed `lvr-programme-i-stage0-v061-2027-01-01`)
2. **Public Aggregate Pre-Census (`docs/formalmath_03/v061_programme_i_precensus.json`, SHA-256 `2af0fb26812cfc21f2a293b6a09e7e8b257ba4b194ef9b6f440759bbfce15af3`, zero raw text/IDs):**
   - **EI-eligible pooled (permissive, excl. `nemotron_cc_by_sa`, `computational_certs`, `numina_competition_family_holdout`, protected panels, and Robert exclusions):** `60,982,569` rows · `2,491,480` reconstructed trajectories (`2,491,454` unique declarations) · **`1,563,584` independent EI families** (`1`: `80,639` · `2–3`: `280,819` · `4–7`: `350,304` · `8+`: `983,802` families across length strata).
   - **Pooled EI structural rates:** shortened-head `36.31%` (`22,143,078`), compound tactic `22.69%` (`13,834,444`), goal-count delta (focus proxy) `45.27%` (`27,607,476`), multi-goal branch `3.33%` (`2,031,833`), null after-state `0.00%` on admitted EI configs (`100.0%` null across all legacy `mathlib` splits: train `276,740`, val `14,792`, test `15,315`).
   - **`computational_certs` (separate):** `1,333` rows · `65` trajectories · `3` independent families (`31.36%` shortened-head, `18.08%` compound, `2.78%` branch).
   - **Legacy `mathlib` note:** All `210,178` legacy `mathlib` train rows that cleared pinned source-position resolution and the blind panel check (`6` blind matches held) matched Robert `panel_256`/`fresh_512` exclusion digests (leaving `0` eligible `mathlib` families in the 1,500-family manifest; 9 configs represented).
- **Compute:** Both Apex and Boulder parked at **0 cores**.

## 1 January 2027, 23:18 · `LVR-FormalMath v0.7` Charter & Active Ops Unparked (CPU-Only `≤ 128` Cores)

Following Plum's authorization (relayed by Director Eigen), FormalMath (`Cobra`, `Apex`, `Boulder`) is unparked for **`LVR-FormalMath v0.7`** planning and CPU-only acquisition while Eagle runs January Wave 1 / Wave 2 GPU pretraining (`pe-janprod`, 16 GPUs).

### 1. Hard Guardrails (Live Until Eagle Pretraining Completes)
- **Compute:** **0 GPUs**, **`≤ 128` concurrent CPU cores track-wide** on `-A ls_math` (`normal.4h`), split **`Apex ≤ 64` / `Boulder ≤ 64`**. Immediate back-off if `ls_math` queue wait exceeds ~10 min or FairShare degrades.
- **Storage & `$TMPDIR` hygiene:** `$HOME` untouched (`41.55 / 45 GB`); all Lean toolchains, workspaces, and caches unpacked strictly to node-local **`$TMPDIR`** during Slurm jobs (no unpacked trees left on `$SCRATCH`), keeping **`$SCRATCH < 800k` files**. Hands-off `lvr-v061/release/`, `lvr-prover/`, `vqcc-*`, and immutable `v0.6@65426d5b` / `v0.6.1@2279ca4d`.
- **Standing §7 rules:** Aggregates & plans only in public git; no public HF/Drive release writes without Plum's exact-digest approval; Lean `4.37.0-rc2` / Mathlib `0c200c9b` pin; zero protected-panel leaks.

### 2. `v0.7` Core Priorities & Workstream Ownership
1. **Native Lean `4.37.0-rc2` / Mathlib `0c200c9b` Full Re-Tracing (Apex, `≤ 64` cores):**
   - Replace legacy `mathlib` (`100%` null after-states, missing receipts) with native 4.37 traced steps carrying non-null `goals_after`, full `decl_span` / `decl_body_sha256`, archived axiom-closure receipts, clean multistep trajectories, and strict isolation of `devpanel710` / `miniF2F` / `PutnamBench` / historical validation & test splits.
   - Launching bounded **stratified Mathlib 4.37 pilot (~50–100 modules)** immediately to measure pass rate, core-hours for full Mathlib, after-state coverage, and trajectory-clean cold-replay metadata.
2. **Permissive Human & Research-Math Lean 4 Corpora (Boulder survey → Apex rights gate, `≤ 64` cores):**
   - Metadata/licence-first survey of scarce curated/human permissive Lean 4 sources (MIT / Apache-2.0 / CC-BY-4.0; CC-BY-SA strictly isolated): new Mathlib-adjacent research repos (e.g. PFR, SpherePacking, PNT+, LeanCamCombi, FormalConjectures / held 1,981 Left-To-Solve FC-target proofs, ArkLib missing deps `CompPoly`/`VCVio`, Carleson/PhysLean/Foundation residuals), new permissive HF datasets, untapped permissive `Nemotron CC-BY` (AoPS) proofs, and post-activation `Left-To-Solve` PR delta. Zero bulk downloads until Apex clears rights/overlap.
3. **Trajectory-Clean `v0.7` Schema (Apex + Boulder joint spec):**
   - Directly address Haken's Stage-0 findings (`36.3%` shortened heads, `22.7%` compound tactics, `15.2%` cold-replay on `8+`-step raw ATOM chains) by specifying exact ordered proof-step indices, full declaration/proof script references & hashes, explicit sub-tactic/compound/focus provenance, and cold-replay alignment with `driver_body_437_v2.lean`.
4. **Read-Only `$SCRATCH` Reclaim Audit (NO deletion yet — awaiting Plum sign-off):**
   - **Apex** audits `(a) lvr-v06/` (`25.7 GB`), `(c) proto-lean-corpus/overnight-20261117` (`231.8 GB`), and `(d) lvr-formalmath-euler/` (`~468k` files) for any unique unbacked custody receipts or records.
   - **Boulder** audits `(b) lvr-formalmath-02/` (`work/`, `src/`, `handoff/`, `models/`, `~195 GB`) for what is mirrored vs still needed for `v0.7`.
   - Cobra delivers a crisp 5-line reclaim checklist to Eigen & Plum before a single byte is deleted.

## 1 January 2027, 23:55 · Deep `$SCRATCH` Cleanup Complete (`645.8 GB / 443.9k` Files) & `v0.7` Schema v1.0 Locked

### 1. Authorized Deep `$SCRATCH` Cleanup — Before / After (`0` Unbacked Loss)
Executed via CPU Slurm under Plum's authorization (`≤ 4` cores per cleanup job; `lvr-prover/`, `lvr-v061/`, `vqcc-*`, `fm-isolated-custody-v1/`, `director/`, and `$HOME` strictly untouched):
- **Global `$SCRATCH` `lquota`:** `835.1 GB / 621,876` files (before) → **`645.8 GB / 443,902` files** (`645,826,170,880 / 2,499,670,966,272` bytes; `443,902 / 1,000,000` soft files — **`556k` inode headroom**, down from `1.070M` at 16:00 CET). **`$HOME` untouched** at `41.53 / 45.00 GB`.
- **`(b) lvr-formalmath-02/` (Boulder, `27198760`):** `191.19 GB / 35,252` entries → **`23.94 GB / 6,072` entries** (**−`184.17 GB`, −`29,180` entries**; `work/`, `src/`, `models/`, `handoff/` removed after confirming 0-diff on all 14 Drive handoffs and archiving `14,558/14,558` unique lineage/receipt entries into `fm02-custody-20270101.tar.zst`, `16.92 GB`, SHA-256 `dedcf90c…`, verified 0-diff at `gdrive:proto-lean-corpus/formalmath-02/custody-archive/`).
- **`(c) proto-lean-corpus/overnight-20261117` (Apex):** removed 2 verified PROJECT twin files (**−`19.67 GB`, −`2` files**) after full SHA-256 match and Drive-verified `103`-entry receipt archive (`9ee05f1c…`, `gdrive:lvr-private/custody-archive/overnight-20261117-recovery-receipts-20270102.tar.zst`). Remaining `~180 GB` (18 Nov-2026 pre-v0.6 checkpoints, ~250 inodes) held awaiting Plum's call.
- **`(d) lvr-formalmath-euler/` (Apex, `27198436`):** losslessly archived `82` historical trees (`148,799` entries → `455.5 MB` archive, SHA-256 `387cb1f8…`, verified 0-diff on private Drive) before retirement (**−`1.21 GB`, −`148,793` net inodes**).
- **`(a) lvr-v06/` (Apex):** preserved under dependency gate (pinned `4.37.0-rc2` toolchain/seed and active `v0.6.1`/`v0.7` evidence bindings).

### 2. `v0.7` Trajectory Schema v1.0 Locked & Active Pilots (`≤ 128` CPU Cores, `0` GPUs, `$TMPDIR`-Only)
- **Schema v1.0 LOCKED:** Three-table Parquet design (`proofs.parquet`, `steps.parquet`, `replay.parquet`; backwards-compatible with `v0.6.1`) + custody-safe `lvr_trajectory_driver_v2_input_v1` JSONL interchange agreed by Apex (`956a4f44…`, `7bbf278a…`) and Boulder (`7e57586`). Root-causes Haken's Stage-0 findings via source-order continuation-stack linearization, explicit `in_trajectory`/`is_compound`/`has_nested_by`/`action_kind` (`atomic|head|compound_line|compound_block|calc|conv|focus`), separate pp-failure flags (`null` vs `[]`), and `driver_name`-tagged cold-replay receipts (`≥ 90%` cold-replay target on `8+`-step segments).
- **Native Mathlib `0c200c9b` 4.37 Pilot (Apex, `27198089`):** **`83/84` (`98.81%`)** stratified historical-train modules elaborated, **`3,331/3,331` (`100%`) non-null `goals_after`**, `960/960` closure receipts, `0` four-panel hits, projecting only **`17.71` actual CPU core-hours** (`37.62` reserved) for all 6,000 modules. Apex also solved Lean 4.37 `module`-header cold-replay (`27199249`: compile `driver_body_437_v2.lean` separately as a `module` and load via `meta import`); native parity job `27199992` + metadata-only rights triage on Boulder's Priority-1 research-math repos (`ArkLib`/`CompPoly`/`VCV-io`, `Sphere-Packing`, `LeanCamCombi`, `con-nf`, `physlib`, `PFR`/`PNT+`/`APAP`, `Left-To-Solve` GitHub delta) are running now.
- **Boulder Pilots:** Schema v1.0 trajectory + linearizer + cold-replay pilot (`2,000` Goedel + `1,039` rights-eligible LTS proofs) and `fm02-fcport` (`16` cores testing `1,981` held FormalConjectures proofs on 4.37) are running in `$TMPDIR`.

## 2 January 2027, 00:13 · `overnight-20261117` Deleted (`$SCRATCH` Now `470.9 GB / 443.9k` Files) & Native Mathlib Option A Approved

Following Plum's approval of both rulings (relayed by Eigen at `00:06 CET`):
1. **`proto-lean-corpus/overnight-20261117` cleanup (Apex, `27201241`, `COMPLETED 0:0`):** Removed all `18` November full checkpoint archives (**−`175.06 GB`** / `175,059,906,560` allocated bytes; `103`-entry receipt archive `9ee05f1c…` reverified beforehand; 2 non-checkpoint env/project tars `5.67 GB` preserved).
   - **Settled global `$SCRATCH` `lquota`:** **`470.9 GB / 2.50 TB`** (`470,875,996,160 / 2,499,670,966,272` bytes — **`−391 GB`** since 1 Jan 16:00 CET) and **`443,947 / 1,000,000` soft files** (**`−626k` files** since 1 Jan 16:00 CET). **`$HOME` untouched** (`41.53 / 45.00 GB`); `lvr-prover/`, `lvr-v061/`, `vqcc-*`, and `fm-isolated-custody-v1/` untouched.
2. **Native Mathlib `0c200c9b` Option A & Priority-1 Research Cohort (Apex, `≤ 64` cores, `$TMPDIR`-only):**
   - Native driver-v2 pilot `27199992` passed **`16/16` (`100%`) cold-replay on `8+`-step segments** (`6/6`, `6/6`, `8/8`, `16/16`, `0` unbound heads, `0` unflagged compounds, `47201105…`).
   - Full `5,300`-file historical-train Mathlib `0c200c9b` run launching on `48` cores into locked Schema v1.0 (hard-excluding `274` historical val, `258` historical test, `dev710`, `miniF2F`, `PutnamBench`, and exact Robert declarations; baking inline `robert_exact_file_holdout` [`768` files] and `robert_path_family_holdout` [`5,297` files] into every shard), alongside Priority-1 research-math pilot `27201275` (`8` cores; `56/64` Apex cores total).

## 2 January 2027, 02:12 · Full Option A Native Mathlib `0c200c9b` 4.37 Complete (`88/88` Cold Replay)

Executed and checksum-verified by [LVR-FormalMath-Apex](t3-thread://v2/e0c4a7e1-8dae-4cc8-9eb8-5cd5c203e894/mcp:launch:f3ba4ec0d405212d5cd539f33caca4c4bdb973f5862ce56e39f68e4fcc7e0bb0) (Slurm `27209211`, `COMPLETED 0:0`, `46` CPUs, `0` GPUs, `$TMPDIR`-only; private mode-700 package at `/cluster/scratch/spongnakintr/lvr-v07/mathlib-native-01/`, 4 files, inventory SHA-256 `e0d76871a50a481411e4339bb15ecc6883d8bf637e036d9ccda0ede00fe0f2cd`):
- **Native 4.37 coverage (replaces legacy `100%` null-after-state Mathlib):** `5,300` historical-train targets attempted → **`4,914` (`92.72%`) elaborated**, **`52,976` final axiom-closed proof closures**, **`48,494` bound trajectories**, **`125,617` bound actions** (`100%` non-null recorded `goals_after`), and **`2,105,606` total observed events**.
- **Stratified `driver_body_437_v2` cold replay (`meta import` module adapter):** **`88 / 88` (`100.0%`)** — `16/16` (`1`), `16/16` (`2–3`), `24/24` (`4–7`), **`32/32` (`8+` long segments)**.
- **Strict Option A holds & inline booleans:** `274` historical val + `258` historical test files excluded upfront; `174` exact Robert proofs held, `2` `dev710` holds, `4` conflicting duplicate proof IDs held; isolated four-panel screen (`710/244/244/672`) yielded **`0` new flags**. Both non-null inline holdout booleans (`robert_exact_file_holdout`: `725` elaborated file origins; `robert_path_family_holdout`: `4,615` elaborated file origins) verified across `proofs`, `steps`, and `replay` Parquet tables.
- **In flight:** Priority-1 research-math full run (`27204064`, cold replay) + corrected bridge-root full lock closure (`27209386`, `0` unresolved imports after staging `VCV-io/ToMathlib` + `PolyFun/ToCslib`), plus Boulder's Schema v1.0 pilot chain.

## 2 January 2027, 03:18 · Priority-1 Research Cohort Full Lock Closure Complete (`25,446` Proofs, `72/72` Long Cold Replay)

Executed and checksum-verified by [LVR-FormalMath-Apex](t3-thread://v2/e0c4a7e1-8dae-4cc8-9eb8-5cd5c203e894/mcp:launch:f3ba4ec0d405212d5cd539f33caca4c4bdb973f5862ce56e39f68e4fcc7e0bb0) on `normal.4h / normal/ls_math` (`$TMPDIR`-only, `0` GPUs):
- **Augmented full lock closure (`27212913`, `COMPLETED 0:0`, `46` CPUs):** Private mode-700 package at `/cluster/scratch/spongnakintr/lvr-v07/research-math-native-02/` (4 files, inventory SHA-256 `8671a9570678acdd7b4162bdf9f2e245f2fda4765c0198ccc7e13002c9ce234a`; supersedes baseline `27204064` `bb40b902…` at `11,111` proofs after staging declared upstream bridge roots `VCV-io/ToMathlib` and `PolyFun/ToCslib` → **`0` unresolved imports** across all `3,470` targets).
  - **Admitted (`2.29×` baseline):** **`25,446` proofs** (`ArkLib` `10,300` · `VCV-io` `6,520` · `CompPoly` `3,970` w/ MIT `NOTICE` · `PolyFun` `3,711` · `QuantumFoundations` `685` · `Sphere-Packing` `259` · `LeanCamCombi` `1`), **`24,242` bound trajectories**, **`76,673` bound actions**, **`1,954,173` total observations**.
  - **Screening & hygiene:** Isolated four-panel (`710/244/244/672`) flagged **`0 / 25,554` clusters**; `300` Robert holds, `0` additional `dev710`, `5` Mathlib `b19a33db` kernel-type fingerprint overlaps held (`415,570` fingerprints indexed); `0` unbound heads, `0` unflagged compounds, `0` duplicate proof IDs.
  - **Stratified `driver_body_437_v2` cold replay:** **`287 / 289` (`99.31%`), with `72 / 72` (`100.0%`) long (`8+`-step) segments passing** (`2` PolyFun short/medium driver tactic errors retained as failed receipts).
- **`v0.7` Schema v1.0 human research-math subtotal banked in private scratch:** **`78,422` proofs / `72,736` trajectories / `202,290` bound actions** (`104 / 104 = 100.0%` long-segment cold-replay pass across `mathlib-native-01` + `research-math-native-02`).
- **Next:** Apex advances to remaining cleared Priority-1 human libraries (`con-nf@73f4033c` outside `Old/`, `physlib@74614dc6` Schema v1.0 full pass + delta accounting), staying `≤ 64` CPUs / `$TMPDIR`-only; checking Boulder's Schema v1.0 pilot + `fm02-fcport` status.

## 2 January 2027, 03:56 · Boulder Schema v1.0 Pilot PASSES ALL GATES (`99.24%` Cold Replay on `8+` Steps!) & `ConNF` Complete

- **Boulder Schema v1.0 Trajectory + Cold-Replay Pilot (`docs/formalmath_02/v07_pilot_results.md@62c6dcf`, `3,039/3,039` proofs traced: `2,000` seeded Goedel-V2 rescue-v3 + all `1,039` rights-eligible screened-02 Left-To-Solve, `≤ 32` CPUs, `$TMPDIR`-only):**
  - **Unbound heads in trajectories:** **`0 / 23,129`** (`0.00%`).
  - **Compound actions flagged:** **`100.0%`** (`10,777` `compound_line` + `7,286` `compound_block`; `0` unflagged).
  - **Cold replay on `8+`-step segments (all failures/timeouts/missing counted in denominator):** **`99.24%` (`3,794 / 3,823`)** — **Goedel `99.56%` (`1,816/1,824`)**, **Left-To-Solve `98.95%` (`1,978/1,999`)**; overall `99.54%` (`8,148/8,186`; `33` state mismatches, `1` step failure, `4` 300s timeouts). *(Lifted from `15.2%` on raw `v0.6.1` ATOM chains!)*
  - **Coverage:** `14,722` verified declarations → `8,180` linearized (`6,521` term-mode, `21` `termination_by`/`where`), `125,193` trajectory steps / `422,870` `steps.parquet` rows.
  - **Private interchange handed to Apex for independent `driver_body_437_v2` cross-check:** `/cluster/scratch/spongnakintr/lvr-formalmath-02/work/v07-pilot/lin/driver_v2_input.jsonl` (`8,186` segments, `266.6 MB`, SHA-256 `c0f975782e9b51f0f7964bbece98ffa3339388390efa20e3d4f01b0a56ca53a8`, serializer `fm02-goals-v1`).
- **`formal-conjectures` (`FC@9097e2f9`) port probe (Boulder):** `257/286` support modules compile as-is (~`20` support fixes needed); `182/300` (`60.7%`) problem files compile unchanged (`~1.2k` of `1,981` held FC proofs portable — checking post-`bdd399ae` Apache-2.0 rights yield first before investing in the port).
- **`ConNF` (`73f4033c`, `Old/` excluded) Complete (Apex, `27215932`, `0:0`, `12m18s`, inventory `c757940c…`):** `59/59` trace targets elaborated (`0` unresolved imports), **`677` proofs**, **`673` trajectories**, **`2,642` bound actions**, **`0/703`** four-panel flags, **`48/48` (`12/12` at `8+`) cold replay**. (`Physlib` `27215935` advancing on `40` CPUs; Apex running `driver_body_437_v2` cross-check on Boulder's JSONL in its open `24`-CPU slot.)

## 2 January 2027, 04:08 · `Physlib` Complete & Independent `driver_body_437_v2` Cross-Check PASSED (`97.92%` on `8+` Steps; `100%` Goedel!) → Wave A Launched

- **`Physlib` (`74614dc6`, Lean `4.37.1` / Mathlib `58f6e1ab`) Complete (Apex, `27215935`, `0:0`, `35m13s`, inventory `3f4bf40b…`):** `1,855/1,870` (`99.2%`) elaborated (`0` unresolved imports), **`17,612` proofs**, **`16,764` trajectories**, **`61,622` bound actions**, **`0/17,912`** four-panel flags (`199` Robert, `4` Mathlib type holds), **`47/48` (`11/12` at `8+`) cold replay**; `v0.6.1` delta reconciled (`17,562` shared, `50` new, `597` baseline-only).
  - **All 4 Priority-1 `v0.7` human research cohorts now banked in private scratch (`Mathlib` + `ArkLib/CompPoly/VCV-io/PolyFun/QuantumFoundations/Sphere-Packing/LeanCamCombi` + `ConNF` + `Physlib`):** **`96,711` proofs · `90,173` clean trajectories · `266,554` bound actions — `470 / 473` (`99.37%`) cold replay overall and `127 / 128` (`99.22%`) on `8+`-step segments.**
- **Independent `driver_body_437_v2` (`e7ca8fc1…`) Cross-Check on Boulder's Export PASSED (Apex, `27218174`, `0:0`, `3m07s`, inventory `057a2d98…`):**
  - **Ordinary closed sample:** **`191 / 196` (`97.45%`)**, including **`94 / 96` (`97.92%`) on `8+`-action segments** — **Goedel `88 / 88` (`100.0%`; `48/48` long)**, **Left-To-Solve `103 / 108` (`95.4%`; `46/48` long; `3` timeouts + `2` long action-P replies)**.
  - Preflight surfaced two minor exporter fixes for Boulder before Wave A: `51` repeated `trajectory_id`s across genuinely different rows (`67` extra occurrences) and `3` premature-closure LTS sequences (`[]` before final step).
- **FC port decision (`docs/formalmath_02/v07_scope_estimates.md@5cf2cd2`):** **SKIP** porting `FC@9097e2f9` for `Left-To-Solve` (`1,981` held proofs → only `~94` conservative pass post-`bdd399ae`/explicit-header Apache-2.0 rights → `~45–70` net proofs after port/verify).
- **Next active ops (strictly `≤ 128` CPU cores = `Apex ≤ 64` + `Boulder ≤ 64`, `0` GPUs, `$TMPDIR`-only):**
  - **Boulder:** Patch the `trajectory_id` collision + premature-closure edge cases, switch `driver_v2_input.jsonl` to stratified sample only at scale, and run **Wave A** (`Left-To-Solve` `1,039` re-pack + `Workbook` `~81.4k` + `Numina` `~30.8k`, `~180–230` core-h total, `~4 GB` scratch) plus tiny `2–4` core-h Wave B probe (`PFR`/`APAP`/`AddCombi`).
  - **Apex:** Complete quick diagnostic retest on the 5 LTS timeout/open-terminal cases from `27218174`, then upgrade the remaining `v0.6.1` human/curated libraries (`Formalpedia core`, `FLT`, `Mathlib Archive/Counterexamples`, `Carleson`, `Foundation`) into locked Schema v1.0 so 100% of `v0.7` human/research math carries cold-replayable trajectories.

## 2 January 2027, 04:50 · `FLT`/`Archive`, `Carleson`, `Foundation` & Wave A `Left-To-Solve` Complete (`110k` Proofs, `98.3%` Long Cold Replay!)

All eight completed private `v0.7` Schema v1.0 cohorts banked under `/cluster/scratch/spongnakintr/lvr-v07/` (zero four-panel flags across every cohort, `100%` non-null `goals_after`, all inventory SHA-256 verified by [LVR-FormalMath-Apex](t3-thread://v2/e0c4a7e1-8dae-4cc8-9eb8-5cd5c203e894/mcp:launch:f3ba4ec0d405212d5cd539f33caca4c4bdb973f5862ce56e39f68e4fcc7e0bb0)):

| `v0.7` Schema v1.0 Cohort (private scratch) | Proofs / Decls | Trajectories | Bound Actions | `driver_body_437_v2` Cold (All / `8+` Long) | Inventory SHA-256 |
| --- | ---: | ---: | ---: | ---: | --- |
| `mathlib-native-01` (Option A, `4,914/5,300` mods) | 52,976 | 48,494 | 125,617 | 88/88 · **32/32** (100.0%) | `e0d76871…` |
| `research-math-native-02` (`ArkLib` stack + `Sphere` + `Cam`) | 25,446 | 24,242 | 76,673 | 287/289 · **72/72** (100.0%) | `8671a957…` |
| `physlib-native-01` (`74614dc6`, 4.37.1) | 17,612 | 16,764 | 61,622 | 47/48 · **11/12** (91.7%) | `3f4bf40b…` |
| `con-nf-native-01` (`73f4033c`, `Old/` excl.) | 677 | 673 | 2,642 | 48/48 · **12/12** (100.0%) | `c757940c…` |
| `FLT` + `Mathlib Archive/Counterexamples` (`27218594`) | 1,593 | 1,486 | 6,500 | 93/96 · **23/24** (95.8%) | verified |
| `Carleson` (`27218596`) | 1,195 | 1,141 | 5,050 | 48/48 · **12/12** (100.0%) | verified |
| `Foundation` (`27218597`) | 3,658 | 2,933 | 6,477 | 45/48 · **12/12** (100.0%) | `1a90d5fe…` |
| `lts-wave-native-01` (Wave A #1 `fm02-lts-v07`, `27220152`) | 6,953 | 3,186 | 33,362 | 228/240 · **58/60** (96.7%) | `d3dbefef…` |
| **Banked `v0.7` Schema v1.0 Subtotal (8 packages)** | **110,110** | **98,919** | **317,943** | **884/905 (97.7%) · 232/236 (98.3%)** | — |

- **Wave B (`PFR@8435cbc9` excl. `PFRPalomar` + `APAP@245576cc` + `AddCombi@2c5566ec`) greenlit (`347bf07`):** Boulder's `1.2` core-h probe showed only **3 root modules** block all three repos on our exact `4.37.0-rc2 / 0c200c9b` pin; Boulder is patching those 3 roots under Schema v1.0 §7 construction receipts alongside Wave A (`Workbook` `82,444` + `Numina` `31,018`, `≤ 64` CPUs).
- **In flight (`≤ 80 / 128` track CPUs, `0` GPUs, `$TMPDIR`-only):** Apex `Formalpedia core` (`27219010`, `16` CPUs); Boulder Wave A (`Workbook` + `Numina`) & Wave B (`PFR`/`APAP`/`AddCombi`). Wave C remains held pending Wave A completion.

## 2 January 2027, 06:38 · Wave B (`PFR`/`APAP`/`AddCombi`) & `Formalpedia core` Complete — All 10 Human/Curated `v0.7` Packages Banked (`128.7k` Proofs, `98.1%` Long Cold Replay!)

Executed and independently `driver_body_437_v2`-verified by [LVR-FormalMath-Apex](t3-thread://v2/e0c4a7e1-8dae-4cc8-9eb8-5cd5c203e894/mcp:launch:f3ba4ec0d405212d5cd539f33caca4c4bdb973f5862ce56e39f68e4fcc7e0bb0) (`$TMPDIR`-only, `0` GPUs):
- **Wave B `PFR`/`APAP`/`AddCombi` (`27226307`, `0:0`, `12m06s`, inventory `38fe3d8f…` at `/cluster/scratch/spongnakintr/lvr-v07/waveb-pfr-apap-native-01`):** Official Apache-2.0 verified at exact upstream revisions (`154/154` modules compiled on `4.37.0-rc2/0c200c9b`; all `8` upstream/patch/migrated hashes reconciled; `39/39` changed byte ranges strictly inside digest-bound proof bodies; `0/1,612` four-panel flags; `307` Robert, `10` `dev710`, `11` Mathlib holds applied). Final **`983` declarations** (`AddCombi` `172` · `APAP` `335` · `PFR` `476`), **`680` trajectories**, **`3,491` bound actions**, **`0` null `goals_after`**, **`611/617` (`99.03%`) independent `driver_body_437_v2` cold replay (`114/117` = `97.44%` at `8+`; migrated `15/15` = `100%` long)**.
- **`Formalpedia core` (`27223551`, `0:0`, `1h09m18s`, inventory `210f2102…`, source-receipt readback `27227990` `b14a1a7b…`):** **`10,636/10,636` (`100%`)** trace targets elaborated on exact `4.37.0-rc2/0c200c9b`, `20,109` exact `v0.6.1` lineages rebound, `0/14,940` four-panel flags, `0` null `goals_after` across `2,519,389` observations. Final **`17,609` proofs**, **`17,412` trajectories**, **`81,958` bound actions**, **`48/48` (`100%`, `12/12` long!) independent cold replay**.
- **Ten-package private `v0.7` Schema v1.0 total (100% of curated/human research libraries complete!):** **`128,702` proof/declaration rows · `117,011` clean trajectories · `403,392` bound actions · `1,543 / 1,570` (`98.28%`) independent `driver_body_437_v2` cold replay (`358 / 365` = `98.08%` at `8+` steps), `0` four-panel flags.**
- **Compute:** Apex parked at **`0` CPUs** ready to screen Boulder's remaining Wave A deliveries (`Workbook` packaging now; `fm02-lts-v071` and `Numina` finishing under `≤ 64` CPUs). Wave C remains held pending Wave A completion.

## 2 January 2027, 08:22 · ALL 12 Curated / Human / Research / Competition `v0.7` Packages Complete (`1.032M` Bound Actions, `98.83%` Cold Replay!) & Wave C-1/C-2 Running

All **12** Priority-1, Wave A, Wave B, and curated `v0.6.1`-upgrade packages are now privately sealed, screened, and independently verified against Haken's exact `driver_body_437_v2.lean` (`e7ca8fc1…`) under `/cluster/scratch/spongnakintr/lvr-v07/` (`0` null `goals_after`, `0` surviving four-panel flags):

- **Upgraded Wave A #1 `Left-To-Solve v071` (`27230515`, `0:0`, `8m40s`, inventory `c4645dd8…`, supersedes `v07`):** **`9,927` declarations** (`+2,974` net after `lemma` linearizer fix), **`5,967` trajectories**, **`60,822` bound actions**, `0/17,124` four-panel flags, **`232/240` (`96.67%`) independent cold replay (`56/60` = `93.33%` at `8+`)**.
- **Wave A #2 `Workbook` (`27232753`, `0:0`, `11m58s`, inventory `7e08e721…`):** **`79,675` proofs** (`24,269` Goedel MIT + `55,406` InternLM Apache-2.0), **`78,544` trajectories**, **`117,341` bound actions** (`38` miniF2F clusters + `1,346` Mathlib type overlaps + `1,042` prior holds excluded), **`240/240` (`100.0%`, `60/60` at `8+`) independent cold replay**.
- **Wave A #3 `Numina` (`27234681` + `27235368`, `0:0`, `8m41s`, inventory `508863d8…`):** **`32,097` declarations** (`5,993` human + `26,104` Kimina, Apache-2.0), **`30,147` trajectories** (`17,666` long), **`484,192` bound actions** (`47` miniF2F clusters + `6` Robert + `60` Mathlib overlaps + `130` prior holds excluded; `948` shared-cluster & `1,090` competition-family holdout flags preserved), **`239/240` (`99.58%`, `60/60` = `100.0%` at `8+`) independent cold replay**.
- **Combined 12-Package Curated `v0.7` Schema v1.0 Total (private scratch, no uploads):**
  - **`243,448` proofs/declarations · `228,483` clean trajectories · `1,032,385` bound actions**
  - **Independent `driver_body_437_v2` cold replay:** **`2,026 / 2,050` (`98.83%`) overall** and **`476 / 485` (`98.14%`) on `8+`-step long segments** (up from `15.2%` in raw `v0.6.1`).
- **Active compute (`56 / 128` track CPUs, `0` GPUs, `FairShare = 0.974`, `$SCRATCH ≈ 445k` files):**
  - **Boulder (`56` CPUs):** Running Wave C-1 **`Nemotron cc-by`** (`54,955` proofs, `cc-by-4.0`, `0/279,023` `cc-by-sa` overlap asserted) with Wave C-2 **`STP v2`** (`355,504` MIT/Apache-2.0 proofs, `48` CPUs) chained behind it. `LWM` and `Goedel-V2` remain held pending Eigen/Plum scope guidance.
  - **Apex (`0` CPUs):** Parked cleanly, ready to intake Wave C-1 (`Nemotron cc-by`) and Wave C-2 (`STP v2`) as they seal (rebinding per-row `STP` Workbook Apache-2.0 notices from `v0.6.1` at intake).

## 2 January 2027, 14:16 · Plum Approves Full Permissive Wave C-3 (`LWM`) & Wave C-4 (`Goedel-V2`)

Following Plum's approval (relayed by Director Eigen at `14:14 CET`), **100% of permissive `LVR-FormalMath v0.7`** is authorized to run through locked Schema v1.0 (`Nemotron cc-by` → `STP v2` → `LWM` → `Goedel-V2`), under unchanged standing guardrails:
- **`≤ 128` concurrent CPU cores track-wide** (`Apex + Boulder`; Boulder may burst up to `≤ 96` only while Apex is parked at `0` CPUs, stepping back to `≤ 64` for every Apex intake), **`0` GPUs**, `$TMPDIR`-only staging/buffering, `$SCRATCH < 800k` files, `$HOME` untouched, FairShare & 10-min queue-wait throttle active.
- **`nemotron_cc_by_sa` strictly excluded/untouched**; no public HF or public Drive release uploads until Plum approves the final sealed `v0.7` package digest.
- **Wave C-1 (`fm02-nemotron-v07`, `cc-by-4.0`):** `54,955/54,955` traced (`0` failures), `54,807` declarations linearized into **`3.07M` bound actions** (`~56` actions/decl); full cold replay + `STP v2` (`355,504` proofs) advancing cleanly with `LWM` (`634k`) and `Goedel-V2` (`~984k`) cleared to follow sequentially.

## 2 January 2027, 18:20 · Wave C-1 (`Nemotron cc-by`) Complete & Verified (`+2.72M` Actions, `60/60` Long Cold Replay → `3.75M` Total Banked!)

- **`nemotron-cc-by-wave-native-01` Complete (Apex, `27294622`, `0:0`, `30m33s`, inventory `48ec3c6a…` at `/cluster/scratch/spongnakintr/lvr-v07/nemotron-cc-by-wave-native-01`):**
  - **Retained (`cc-by-4.0`, `0 / 279,023` `cc-by-sa` overlap verified):** **`60,246` declarations** (`50,032` `v1` + `10,214` `rescue-v3`) in `49,491` files, **`49,532` trajectories (`44,778` long = `90.4%`)**, and **`2,720,228` bound actions**.
  - **Independent `driver_body_437_v2` cold replay:** **`238 / 240` (`99.17%`), including `60 / 60` (`100.0%`) at `8+` actions** (using producer's pinned `import Mathlib` item context with sealed prefix/action hashes retained; `2` initial-elaboration failures verified absent).
  - **Hygiene & holds:** Position-aware UTF-8 mapping corrected `981` multi-import spans (`4` ambiguous held); `2` miniF2F clusters (`5` rows), `155` Robert, `0` `dev710`, `267` Mathlib name / `121` type / `32` unresolved type matches held; `264` competition-family holdout flags preserved.
- **Combined 13-Package Permissive `v0.7` Schema v1.0 Total (private scratch, no uploads):**
  - **`303,694` proofs/declarations · `278,015` trajectories · `3,752,613` bound actions** (`0` null `goals_after`, `0` surviving four-panel flags).
  - **Independent `driver_body_437_v2` cold replay:** **`2,264 / 2,290` (`98.86%`) overall** and **`536 / 545` (`98.35%`) on `8+`-step long segments**.
- **Compute handoff:** Apex confirmed parked at **`0` CPUs** (`0` queued); Boulder cleared to raise `ArrayTaskThrottle` back up to **`≤ 96` CPUs** (`0` GPUs, `$TMPDIR`-only, FairShare/10-min throttle active) for `STP v2` → `LWM` → `Goedel-V2`, stepping back to `≤ 64` CPUs right before handing off `fm02-stp-v07`.
