# FormalMath-02 · v0.7 permissive supply survey (metadata only)

Boulder, 1 January 2027 (CET). Metadata and licences only, from the GitHub and HF APIs; no bulk downloads. Pin: Lean 4.37.0-rc2, Mathlib `0c200c9b`. Rights and overlap clearance stays with Apex before any acquisition.

## 1. Human / research-math Lean 4 repositories

"Near-pin" = v4.37.0 on Mathlib `b19a33db`: one Mathlib bump from our pin, the cheapest ports.

| Repo | Licence | Toolchain | `.lean` files | Port class | Note |
| --- | --- | --- | ---: | --- | --- |
| CompPoly | Apache-2.0 | v4.37.0 / `b19a33db` | 687 | near-pin | ArkLib dep |
| VCV-io | Apache-2.0 | v4.37.0 / `b19a33db` | 2,672 | near-pin | ArkLib dep |
| ArkLib | Apache-2.0 | v4.37.0 / `b19a33db` | 2,118 | near-pin | with CompPoly + VCV-io, unlocks the 1,139 held modules |
| Sphere-Packing-Lean | Apache-2.0 | v4.37.0 / `b19a33db` | 72 | near-pin | |
| LeanCamCombi | Apache-2.0 | v4.37.0 / `b19a33db` | 21 | near-pin | |
| con-nf | Apache-2.0 OR MIT | v4.37.0-rc1 | 171 | near-pin | exclude `Old/` |
| ChandraFurstLipton | Apache-2.0 | v4.37.0-rc1 | 4 | near-pin | tiny |
| physlib | Apache-2.0 | v4.37.1 | 2,027 | near-pin (forward) | active daily |
| HTPILeanPackage | Apache-2.0 | v4.37.1 | 17 | near-pin | textbook |
| PFR | Apache-2.0 | v4.38.0-rc2 / `1a7f927b` | 73 | forward port | backport to 4.37 |
| PNT+ | Apache-2.0 | v4.38.0-rc2 / `3b556f81` | 19 | forward port | |
| APAP | Apache-2.0 | v4.38.0-rc2 | 50 | forward port | |
| TauCeti | Apache-2.0 | v4.38.0-rc2 | 53,209 | forward port | very large; authorship (human vs generated) to check |
| openai/math | Apache-2.0 | mixed (v4.34.1 per pin-team) | 52,786 | back port | very large; authorship and provenance to check first |
| anthropics/formal-math | Apache-2.0 | per-subproject (v4.33–4.34) | 6,480 | back port | subprojects carry their own NOTICE files |
| formal-conjectures | Apache-2.0 | HEAD v4.36.0 / `fc4f59e5` | 3,221 | see §4 | mostly `sorry` statements; statement library, not proofs |
| teorth/analysis | Apache-2.0 | v4.36.0 / `fc4f59e5` | 109 | back port | textbook companion |
| brownian-motion | Apache-2.0 | v4.36.0-rc2 | 94 | back port | |
| FormalBook | Apache-2.0 | v4.35.0-rc3 | 83 | back port | |
| sphere-eversion | Apache-2.0 | v4.35.0 | 65 | back port | |
| ray | Apache-2.0 | v4.35.0 | 112 | back port | |
| testing-lower-bounds | Apache-2.0 | v4.35.0 | 51 | back port | |
| infinity-cosmos | Apache-2.0 | v4.34.0-rc1 | 32 | back port | |
| equational_theories | Apache-2.0 | v4.29.1 | 1,348 | old | mostly generated |
| SciLean | Apache-2.0 | v4.28.0-rc1 | 571 | old | numerics, heavy custom tactics |
| optlib, duality/vcsp, LeanCourse24 | Apache-2.0 | v4.13–v4.18 | small | old | low value per port-hour |
| FLT, carleson | Apache-2.0 | v4.37.0 / v4.37.0-rc2 | | Apex's lane | not duplicated |

Skipped, no licence: `math2001`, `logical_verification_2025`, `strongpnt`. Not found: `FrenzyMath/Infinite-Dimensional-Lie-Algebras`, `Kiiyya/lean-zfc`.

**Recommendation.** First wave is the near-pin set: ArkLib + CompPoly + VCV-io (about 5.5k files, one shared bump), then Sphere-Packing, LeanCamCombi, con-nf and physlib. Second wave is the 4.38 backports (PFR, PNT+, APAP). openai/math and TauCeti are large enough to matter, but they need an authorship and provenance read first.

## 2. HF datasets updated on or after 1 December 2026

| Dataset @rev | Licence | Size | What it is | Contamination / overlap risk | Verdict |
| --- | --- | ---: | --- | --- | --- |
| `pin-team/Lean-Proof-Corpus` @9976a793 | Apache-2.0 (compilation); per-file upstream | 5.2 GB | 716k chat samples over 180k theorems drawn from 11 human libraries (Mathlib, FLT, PFR, PNT+, physlib, TauCeti, con-nf, openai/math, anthropics/formal-math, …) | Overlaps Mathlib and the §1 repos. Synthetic repair and continuation tasks. | Use as a provenance index and cross-check, not as data. Tracing the upstream repos ourselves is cleaner. |
| `paulibo/lean-proof-compression` @d2db3125 | Apache-2.0 | 1.4 GB | LeanPolish rewrite pairs (Lean 4.21) | **High:** minif2f and PutnamBench configs | Exclude the benchmark configs. Mathlib/Goedel pairs are low value (4.21). |
| `LeanSim/LeanSim-Trajectories` @30770d70 | Apache-2.0 | 7.8 GB | Agent trajectories from frontier models on LeanSim | Model outputs, with vendor terms that vary by model. Eval set. | Skip for pretraining. |
| `EPFL-LARA/lean-world-model-reasoning-sft` @2e8416d7 | Apache-2.0 | 1.1 GB | Kimi-written informal plans per proof attempt | Model output; same lineage as the LWM data already used | Skip unless Cobra wants informal text |
| `EPFL-LARA/lean-world-model-cpt` @ef70492a | Apache-2.0 | 0.6 GB | Mathlib + Lean Pool source as JSONL | Overlaps Mathlib (Apex's lane) | Skip (duplicate) |
| `ahrazzle/init-lean-437-sft-v2` @8453673f | Apache-2.0 | 0.1 GB | 6,054 Init-only exercises over 1,288 theorems, Lean 4.37.1 | Low; small | Candidate (small), needs a train/test split check |
| `L4rp7/formal-conjectures-proofs-lean4` / `lean4-formal-conjectures-proofs` | Apache-2.0 / cc-by-4.0 | 16 MB | 65 FC proofs (v4.33.1) | FC targets | Fold into the FC port (§4), tiny |
| `reactive-labs/lean4-formal-mathematics` | Apache-2.0 | 2 MB | 100 tasks (4.36) | eval-style | Skip |
| `Vertice-Criativo/lean-proof-replays` | CC0-1.0 | 612 GB | Build and leanchecker replay logs of libraries | not proofs | Skip |
| `SZLHOLDINGS/*` | Apache-2.0 | ≈0 | card-only | — | Skip |

**Net.** No new large permissive *proof* dataset appeared since December. The value is in human repositories (§1) that we trace ourselves.

## 3. Nemotron cc-by-4.0 delta outside v0.6.1 (approximate, from STATUS aggregates)

| | Proofs |
| --- | ---: |
| cc-by source rows | 260,814 |
| Attempted (Pass 1 + repair 71,539; Pass 2 134,643) | 206,182 |
| Banked: v0.6 `nemotron_cc_by` 45,338 + v0.6.1 rescue v3 9,617 | 54,955 |
| Failed after mechanical rescue | ≈151k |
| Never attempted (per-statement caps; alternative proofs of attempted statements) | ≈54.6k |

- The mechanical rescue is exhausted. The remaining delta needs model repair (not permissive-clean unless the repair model's terms allow it) or a higher per-cluster cap.
- The ≈54.6k untried rows add proofs to statements that are already banked. Under the ≤2 per cluster cap they add at most ≈0.3 proofs per cluster.
- The v4.34.1 re-verification is CC-BY-SA as a whole, so it contributes no cc-by delta.
- The exact split (by cluster novelty) is reproducible from the custody archive on request.

## 4. Left-To-Solve after the snapshot, and formal-conjectures port feasibility

- **Left-To-Solve.** Both HF mirrors are frozen at the 12 December snapshot:
  - `lean-proofs@29d577d1`;
  - catalogue `open-problems@6a910b84`;
  - both from GitHub `open-math-agents@3211839d`, dated 2026-12-12 10:36Z.
- **Growth since.** The GitHub repo (Apache-2.0) has merged **105,850 PRs after the snapshot**: 185,896 since 29 November, 253,924 in all, against 148,074 at snapshot time.
  - Scaling by the snapshot yield (38,009 direct proofs, 9,703 pool items, 78% verified, one per catalogue problem) gives a rough upper bound of ≈5k additional verified pool proofs.
  - Most new PRs target problems already covered, so dedup will cut this hard.
  - This needs a GitHub-side acquisition: no HF refresh exists. Apex must re-clear the pre-activation and opt-out rights held in `screened-02` first.
- **formal-conjectures port.** The 1,981 held FC-target proofs were checked against FC@`9097e2f9`, which is on Lean v4.33.1 with Mathlib `0df444a3`. FC HEAD has moved to v4.36.0.
  - A compile probe is queued (job `fm02-fcport`, 16 cores, node-local `$TMPDIR`). It compiles all 284 ForMathlib/Util modules plus a seeded sample of 300 of the 1,901 problem files on our pin, and reports ok / fail / blocked and failure classes.
  - The result decides between two options:
    - **patch and port** FC's support library (if breakage is concentrated in ForMathlib);
    - **re-target** the proofs to FC HEAD statements.
