# LVR FormalMath Track — Chapter Close (28–31 December 2026)

**Author:** Cobra (`LVR-FormalMath-03 Euler`), covering **Apex** (`LVR-FormalMath-01`) and **Boulder** (`LVR-FormalMath-02`)  
**Timestamp:** 31 December 2026, 16:30 CET · **Branch:** `lvr-formalmath-03` · **Freeze deadline:** 5 January 2027, 23:59 CET  
**Headline:** The verified **`freeze-01` candidate** for **LVR-FormalMath v0.6** is complete in scratch **five days ahead of freeze**, clearing **2.147B cross-config unique supervised characters** (`1.769B` permissive + `378.4M` strictly separate `CC-BY-SA-4.0`) across **10 configs** and **1,533,790 canonical clusters** (`0` admitted rows on the `2,837` protected-panel-held cluster union).

---

## 1. v0.6 Inventory per Configuration (`freeze-01`, Slurm `27014098`, 151/151 verified)

All 10 planned configs are canonically admitted and checksum-verified; **0 configs are pending tracing or screening**. (`mathlib` is the immutable Lean 4.37 `v0.5-clean` carry-forward; the 9 newly traced configs use Lean `v4.37.0-rc2` / Mathlib `0c200c9b` + ATOM v1.1.)

| Config | Licence | Admitted Rows | Held Rows / Clusters | Within-Config Unique Sup Chars | Payload Bytes | Status |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `goedel_v2` | Apache-2.0 | 41,435,404 | 284,857 / 4,536 | 1,398,861,594 | 4,036,997,901 | `freeze-01` verified (`v1` archived fallback) |
| `nemotron_cc_by_sa` | **cc-by-sa-4.0** (separate) | 10,875,206 | 21,082 / 323 (+2 vars) | 378,370,360 | 1,000,147,834 | `freeze-01` verified (strictly separate) |
| `nemotron_cc_by` | cc-by-4.0 | 3,179,708 | 1,882 / 39 | 124,587,324 | 303,253,620 | `freeze-01` verified |
| `stp_lean` | MIT (+ Apache-2.0 WB notice) | 3,686,229 | 78,962 / 4,790 | 104,979,754 | 391,523,873 | `freeze-01` verified |
| `lwm_filtered` | Apache-2.0 (MIT Pset / Apache EPFL) | 3,685,102 | 138,388 / 15,319 | 91,113,357 | 480,165,053 | `freeze-01` verified (`APRIL` excluded) |
| `numina` | Apache-2.0 | 817,721 | 1,887 / 96 | 22,442,949 | 77,279,924 | `freeze-01` verified (+ PROJECT) |
| `mathlib` | Apache-2.0 | 306,859 | 0 / legacy | 12,522,054 | 41,986,284 | `freeze-01` verified (+ PROJECT + Drive) |
| `formalpedia_core` | Apache-2.0 | 268,232 | 79 / 12 | 8,607,155 | 36,463,631 | `freeze-01` verified (+ PROJECT) |
| `workbook` | MIT / Apache-2.0 | 162,583 | 1,476 / 96 | 6,624,185 | 20,821,870 | `freeze-01` verified (+ PROJECT) |
| `computational_certs` | Apache-2.0 (supervised-only) | 1,340 | 0 / 0 (292-file cohort) | 52,512 | 223,571 | `freeze-01` verified (+ PROJECT; no EI) |

**Exact Cross-Configuration Deduplicated Volume (ATOM v1.1 tactic + EOS; `0` rows on `2,837` panel-held clusters):**

| Accounting View | Exact Unique `(goals_before, tactic)` Pairs | Unique Supervised Chars | Canonical Clusters (9 lineage configs) |
| --- | ---: | ---: | ---: |
| **Permissive (9 configs), all variants** | 51,432,669 | **1,769,146,977** (14.2× v0.5-clean) | 1,457,100 |
| **All 10 configs (+ separate CC-BY-SA), all variants** | 61,153,704 | **2,147,143,359** (17.2× v0.5-clean) | 1,533,790 |
| **Permissive (9 configs), shortest proof / statement** | 32,377,784 | **1,080,517,181** | 1,457,100 |
| **All 10 configs, shortest proof / statement** | 35,878,644 | **1,210,434,317** | 1,533,790 |

*Exact top-level digests (`6,388,908,505` bytes across `152` files):* `SHA256SUMS` = `3a17682f6900a97f8551a663a0652f7d1bbdaf4e02ecf01ee80b35e13107c77a` · `manifest.json` = `90b96ee733324ba24636cd63cede8bcdd69b891dad0970c23b4e02992302bb60` · `README.md` = `9b5441bc555ff38564313d6ebe7c5e5498584f48e49911569a63c8476e4d0e32`.

---

## 2. Remaining Path to Freeze (5 Jan 2027, 23:59 CET)

- **31 Dec evening – 1 Jan:** Plum reviews `freeze-01` exact digests and approves Drive mirror + optional PROJECT backup + competition-family holdout policy.
- **1–3 Jan:** Execute approved Drive mirror (`gdrive:proto-lean-corpus/formalmath-03/`) and optional PROJECT backup (`+6.21 GB`). Add the separate Numina competition-family holdout field if requested by the new director/Plum. Optional Round-3 libraries (`FLT`, `Carleson`, `Archive`, `Compfiles`) remain **unscheduled** unless explicitly requested before **4 Jan 18:00 CET** (not needed for volume).
- **4 Jan, 18:00 CET:** Hard freeze cutoff; re-seal `SHA256SUMS` only if any field/config was added.
- **5 Jan, by 18:00 CET (deadline 23:59 CET):** Present final exact digests to Plum for HF upload authorization; upload only upon exact-digest approval. Fallback remains immutable `plumsirawit/LVR-FormalMath-v0.5-clean` (`f096bfc5`).

## 3. Owner Decisions Still Needed from Plum

1. **Drive mirror authorization:** Approve mirroring `freeze-01` (`SHA256SUMS` `3a17682f…`, `6.39 GB` / `152` files) to `gdrive:proto-lean-corpus/formalmath-03/` to protect against Euler scratch purge.
2. **PROJECT backup authorization:** Approve copying the 5 bulk `freeze-01` configs (`+6.21 GB`) to `/cluster/project/math/spongnakintr/lvr-v06/` (moves PROJECT from `2.64 TB` to `~2.65 TB`, well below the `2.85 TB` ceiling).
3. **HF upload authorization & CC-BY-SA packaging:** Approve final exact-digest HF upload and confirm whether `nemotron_cc_by_sa` ships as a clearly labelled separate config in the v0.6 repo or in a separate CC-BY-SA repo.
4. **Minor scope sign-offs:** (a) whether to add the Numina competition-family holdout column before freeze or keep `freeze-01` unchanged; (b) confirm skipping optional Round-3 libraries and keeping the GPU searched lane at pilot scale through 5 Jan.

## 4. Compute & Storage Status

- **Compute (`ls_math` 512-core CPU / 16-GPU cap):** Currently **`0 / 512` FormalMath CPUs** and **`0 / 16` FormalMath GPUs** in use (all tracing, screening, and `freeze-01` integration finished). `ls_math` FairShare held steady at **`0.9744`** throughout the 456–480 core burst with zero queue contention (`≥ 0.85` / `≤ 10 min` backoff guardrail never breached).
- **Storage (`2.85 TB` PROJECT ceiling):** Fresh `lquota /cluster/project/math` reads **`2.64 TB / 3.00 TB` soft limit** (`~210 GB` below the `2.85 TB` ceiling). Existing 5 baselines in PROJECT use `~347 MB`; mirroring the 5 bulk `freeze-01` configs adds only **`6.21 GB`**.

## 5. Artifact Map & Team Roles

- **Scratch active `freeze-01` (mode 700):** `/cluster/scratch/spongnakintr/lvr-v06/` (`data/<config>/freeze-01/`, `README.md`, `manifest.json`, `SHA256SUMS`, `work/freeze-integration-01/signoff.json`). Archived `goedel_v2` `v1` fallback retained separately on scratch.
- **Pinned toolchain bundle (`$TMPDIR`-staged):** `/cluster/scratch/spongnakintr/lvr-v06/toolchain/lean-4.37.0-rc2-mathlib-0c200c9b.tar.zst` (SHA-256 `6e7e0be6…`).
- **PROJECT backups (5 baselines):** `/cluster/project/math/spongnakintr/lvr-v06/data/{mathlib,workbook,numina,formalpedia_core,computational_certs}`.
- **Google Drive:** All 7 Boulder source handoffs verified (`rclone check` 0 diffs) at `gdrive:proto-lean-corpus/formalmath-02/handoff/fm02-*-v{1,2}/`; admitted `mathlib` mirrored at owner-only folder `1UDxXdEBmgFyFFJD0hikO_kmiMqBnjDR_`; target v0.6 mirror `gdrive:proto-lean-corpus/formalmath-03/`.
- **Public git (`plumsirawit/proto-lean-corpus`, aggregates & docs only):** `lvr-formalmath-03` (`docs/formalmath_03/`), `lvr-formalmath-euler` (`docs/track_e/`), `lvr-formalmath-02` (`docs/formalmath_02/`).
- **Roles:** **Cobra** (track lead, audits, caps, freeze governance, director/Plum reporting); **Apex** (toolchain, mode-700 `lvr-v06`, Formalpedia/certs migration, 4,096-row streaming four-panel + vacuity screen, cross-dedup, offline verification, mirroring); **Boulder** (external source extraction, 4.37 tracing, mechanical migration, handoff packaging, supply surveys, GPU searched pilot).

## 6. Open Risks & Notes for the Incoming January Director

- **Open risks:** (1) *Euler scratch purge* — full `freeze-01` (`6.39 GB`) lives only in scratch until Plum authorizes Drive/PROJECT mirroring; (2) *Legacy Mathlib schema* — `306,859`-row `v0.5-clean` carry-forward lacks canonical cluster/proof/span columns (included in exact all-variant pair unions; excluded from canonical-cluster/shortest-proof/cross-panel checks; explicitly documented in `README.md`); (3) *Pending competition-family holdout field* on Numina (`25,624` admitted clusters already broken down by subject); (4) *Share-alike isolation* — `nemotron_cc_by_sa` (`378.4M` chars) must stay excluded from permissive-only training runs unless CC-BY-SA is accepted.
- **Key technical baselines locked in:** (1) Official portable release `v4.37.0-rc2` won the 1-h compiler shootout (`GCC 13.2 LTO` −11.58%, `Clang 19 ThinLTO+PGO` +0.46–1.42% below 2% portability rule, `FTLC 0.5.8` failed link gate); (2) `fm02/` subprocess audit yielded a 3.15× speedup (`0.98 core-h/1k` on V2); (3) Apex's 4,096-row streaming screen runs 40M+ rows in `429 MiB` RSS and caught the `185k` Goedel-V2 Workbook-name collision fixed cleanly in `fm02-goedel-v2-v2` (raising V2 admission from `25.02M` to `41.44M` rows); (4) `computational_certs` fixed `v0.5-clean`'s `1.18M` duplicate bug and preserves all 5 `original_family_size` weights (`Brocard` 5,560, `RamareSaouter2003` 8,766, `TaoFivePrimes` 1,714, `WeakGoldbach` 793, `syracuse` 880).
- **Post-5 Jan growth lever:** RTX Pro 6000 searched pilot (`Goedel-Prover-V2-8B`, 200 pool statements, `K=4`) measured **49% `pass@4`** on Goedel-Pset-only (`48.7 GPU-h/10k` ≈ `37k` best-per-statement chars/GPU-h) vs 1% on Workbook — cleanly deferred past freeze, ready for January/February diversity expansion.
- **Coordination quirk:** Cobra, Apex, and Boulder all run `full-access` and message each other freely via `t3_thread_send`, but Cobra cannot call `t3_thread_send` across the linked environment to the director's machine (`capability_denied`), and Cobra's Antigravity ACP runtime prompts Plum for file edits and `squeue`/`git push`. Use git (`docs/formalmath_03/`) as the public sync channel with Cobra, and batch Cobra's git pushes when Plum is at the keyboard.
