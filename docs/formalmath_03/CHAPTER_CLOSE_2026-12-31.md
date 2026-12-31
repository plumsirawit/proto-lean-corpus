# LVR FormalMath Track — Chapter Close (28–31 December 2026)

**Author:** Cobra (`LVR-FormalMath-03 Euler`), covering **Apex** (`LVR-FormalMath-01`) and **Boulder** (`LVR-FormalMath-02`)  
**Timestamp:** 31 December 2026, 19:30 CET (updated post-HF publication) · **Branch:** `lvr-formalmath-03` · **Freeze deadline:** 5 January 2027, 23:59 CET  
**Headline:** **LVR-FormalMath v0.6 is LIVE & PUBLIC on Hugging Face** ([plumsirawit/LVR-FormalMath-v0.6 @ `65426d5b`](https://huggingface.co/datasets/plumsirawit/LVR-FormalMath-v0.6/tree/65426d5b9facc3b0e86ef92d264261ead991711e)) **five days ahead of freeze**, byte-verified across HF, Drive (`gdrive:proto-lean-corpus/formalmath-03/v06-freeze-01/`), and PROJECT (`/cluster/project/math/spongnakintr/lvr-v06/`, `2.65 / 3.00 TB`): **2.147B cross-config unique supervised characters** (`1.769B` permissive + `378.4M` strictly separate `CC-BY-SA-4.0`) across **10 configs** and **1,533,790 canonical clusters** (`0` admitted rows on `2,837` panel-held clusters; `0` `sorry`/`admit`/`native_decide`). Quality-first **`v0.6.1`** acquisition is now underway.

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

*Final published Option B digests (`6,395,280,259` bytes across `154` files; all 149 data paths byte-identical to `freeze-01`):* `SHA256SUMS` = `65205b4e9ada8cad7f9bef7483ae1a131e0d09fe89330c06904b0db4d81b31f5` · `manifest.json` = `6b4b1dd107566fb6b261bffb9c2256e7c5aa42e31b24aae5a3a1d5f35a3df6e3` · `README.md` = `6a5b95849540b9d52a9a9011743c1ef68331d2f11458c0b78bd4a221a2294aaf` · `LICENSE` = `62e85eb6e3b9ca6ea213753c7abfad14bb868151a5f42950b209f78cefe9f013` · `NOTICE` = `0b630d3f447ad030097a46bb3cd49ec35d499b109e31f8d3727913e132462ab3`.

---

## 2. Remaining Path to Freeze (5 Jan 2027, 23:59 CET) — Quality-First `v0.6.1`

`LVR-FormalMath v0.6` (`65426d5b…`) is **already pinned, audited (`27029446` pass across 64.4M rows), replicated (HF + Drive + PROJECT), and immutable** as our locked January pretraining baseline. With five days remaining, Plum authorized a **quality-first `v0.6.1` continuation** (diverse, long, non-repetitive proofs + pretraining hygiene, no variant stuffing):

- **31 Dec – 2 Jan:** Boulder executes Mechanical Rescue v3 (20k pilot active → Goedel-V2 + Nemotron Pass 2 dead-tactic deletion & v3 renames), `kfdong/STP_Lean@30a52fa0` (MIT, novel clusters only ≤ 2/cluster) + `87k` unproved `STP_Lean_0320` clusters (≤ 2/cluster), and `Left-To-Solve/lean-proofs@29d577d1` (Apache-2.0 conditional bounded pilot on direct Lean proofs). Apex builds the `v0.6.1` pretraining-hygiene layer (drop 77 initial-`True` + 29 no-op audit variants, cross-config Numina competition-family holdout across 579 shared clusters, `within_variant_exact_repeat` flag) and extracts 4.37-native Apache-2.0 research libraries (`FLT`, `Carleson`, `Archive`, `ArkLib`, `PhysLean`, `Foundation`, `con-nf`, screened `compfiles`).
- **3–4 Jan (hard cutoff 4 Jan 18:00 CET):** Conditional follow-ups (`Nemotron-v4.34.1` CC-BY-SA mechanical/as_is subset, `NuminaMath-LEAN-Sol` formal UUID diff), canonical four-panel + vacuity screening of all `v0.6.1` additions, and full cross-config dedup & deep audit.
- **5 Jan (by 18:00 CET, freeze 23:59 CET):** Present exact `v0.6.1` digests to Plum for Drive/PROJECT/HF sign-off (`v0.6@65426d5b` remains the live, verified fallback).

## 3. Owner Decisions Completed & Still Needed from Plum

- **Completed (31 Dec):** Plum authorized and Apex verified **Drive mirror** (`gdrive:proto-lean-corpus/formalmath-03/v06-freeze-01/`), **PROJECT backup** (`/cluster/project/math/spongnakintr/lvr-v06/`, `2.65 / 3.00 TB`), **public Option B HF release** (`plumsirawit/LVR-FormalMath-v0.6@65426d5b`, `license: other`, 10 separate configs), and the **quality-first `v0.6.1` acquisition plan**.
- **Still needed (before 5 Jan):** Exact-digest Drive mirror, PROJECT backup, and HF release authorization for **`v0.6.1`** once audited and sealed (and optional licence inquiry to `daVinci-prover` authors if post-freeze expansion beyond ~3.5B is desired).

## 4. Compute & Storage Status

- **Compute (`ls_math` 512-core CPU / 16-GPU cap):** Boulder is running the 20k-proof `v0.6.1` mechanical rescue v3 pilot (~88 cores, 0 GPUs); Apex is starting `v0.6.1` pretraining-hygiene & 4.37-native research-library extraction (`≤ 64` cores). Well below the 512-core cap (`ls_math` FairShare held steady at **`0.9744`** throughout the earlier 456–480 core burst with zero queue contention).
- **Storage (`2.85 TB` PROJECT ceiling):** After replicating the full `6.40 GB` `v0.6` release to `/cluster/project/math/spongnakintr/lvr-v06/`, fresh `lquota /cluster/project/math` reads **`2.65 TB / 3.00 TB` soft limit** (`~200 GB` below the `2.85 TB` ceiling).

## 5. Artifact Map & Team Roles

- **Public Hugging Face (`v0.6` live & verified):** `https://huggingface.co/datasets/plumsirawit/LVR-FormalMath-v0.6/tree/65426d5b9facc3b0e86ef92d264261ead991711e` (`154` files, `6.40 GB`, unauthenticated byte readback passed).
- **Scratch (`v0.6` + `v0.6.1` work, mode 700):** `/cluster/scratch/spongnakintr/lvr-v06/` (`data/<config>/freeze-01/`, `README.md`, `LICENSE`, `NOTICE`, `manifest.json`, `SHA256SUMS`, `work/deep-audit-freeze-01/`). Pinned node-local toolchain bundle: `toolchain/lean-4.37.0-rc2-mathlib-0c200c9b.tar.zst` (`6e7e0be6…`).
- **PROJECT durable backup (complete `v0.6`):** `/cluster/project/math/spongnakintr/lvr-v06/` (`154` files verified byte-identical to HF).
- **Google Drive:** Complete `v0.6` release verified (`0` diffs) at `gdrive:proto-lean-corpus/formalmath-03/v06-freeze-01/`; all 7 Boulder source handoffs at `gdrive:proto-lean-corpus/formalmath-02/handoff/fm02-*-v{1,2}/`.
- **Public git (`plumsirawit/proto-lean-corpus`, aggregates & docs only):** `lvr-formalmath-03` (`docs/formalmath_03/`), `lvr-formalmath-euler` (`docs/track_e/`), `lvr-formalmath-02` (`docs/formalmath_02/`).
- **Roles:** **Cobra** (track lead, audits, caps, freeze governance, director/Plum reporting); **Apex** (toolchain, mode-700 `lvr-v06`, Formalpedia/certs & 4.37 research libs, 4,096-row streaming four-panel + vacuity screen, pretraining hygiene, cross-dedup, mirroring/HF release); **Boulder** (external source extraction, 4.37 tracing, mechanical migration v1–v3, handoff packaging, supply surveys, GPU searched pilot).

## 6. Open Risks & Notes for the Incoming January Director

- **Open risks:** (1) *Legacy Mathlib schema* — `306,859`-row `v0.5-clean` carry-forward lacks canonical cluster/proof/span columns (included in all-variant pair unions; excluded from canonical-cluster/shortest-proof/cross-panel checks; documented in `README.md`); (2) *Cross-config Numina holdout* — Numina (`24,998` digit-masked families) shares `579` canonical clusters with other configs (pretraining must exclude those `579` across configs via `problem_cluster_id`; explicit column being added in `v0.6.1`); (3) *Share-alike isolation* — `nemotron_cc_by_sa` (`378.4M` chars) must stay excluded from permissive-only runs unless CC-BY-SA is accepted; (4) *Scratch purge for `v0.6.1` work* — `v0.6` is now safe in HF + Drive + PROJECT, while `v0.6.1` staging on scratch should be mirrored promptly once sealed.
- **Key technical baselines locked in:** (1) Official portable release `v4.37.0-rc2` won the 1-h compiler shootout (`GCC 13.2 LTO` −11.58%, `Clang 19 ThinLTO+PGO` +0.46–1.42% below 2% portability rule, `FTLC 0.5.8` failed link gate); (2) `fm02/` subprocess audit yielded a 3.15× speedup (`0.98 core-h/1k` on V2); (3) Apex's 4,096-row streaming screen runs 40M+ rows in `429 MiB` RSS and caught the `185k` Goedel-V2 Workbook-name collision fixed cleanly in `fm02-goedel-v2-v2` (raising V2 admission from `25.02M` to `41.44M` rows); (4) `computational_certs` fixed `v0.5-clean`'s `1.18M` duplicate bug and preserves all 5 `original_family_size` weights (`Brocard` 5,560, `RamareSaouter2003` 8,766, `TaoFivePrimes` 1,714, `WeakGoldbach` 793, `syracuse` 880).
- **Post-5 Jan growth lever:** RTX Pro 6000 searched pilot (`Goedel-Prover-V2-8B`, 200 pool statements, `K=4`) measured **49% `pass@4`** on Goedel-Pset-only (`48.7 GPU-h/10k` ≈ `37k` best-per-statement chars/GPU-h) vs 1% on Workbook — cleanly deferred past freeze, ready for January/February diversity expansion.
- **Coordination quirk:** Cobra, Apex, and Boulder all run `full-access` and message each other freely via `t3_thread_send`, but Cobra cannot call `t3_thread_send` across the linked environment to the director's machine (`capability_denied`), and Cobra's Antigravity ACP runtime prompts Plum for file edits and `squeue`/`git push`. Use git (`docs/formalmath_03/`) as the public sync channel with Cobra, and batch Cobra's git pushes when Plum is at the keyboard.
