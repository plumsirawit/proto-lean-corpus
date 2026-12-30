# LVR-FormalMath-02 Euler · source tracer log

Branch `lvr-formalmath-02` of proto-lean-corpus. Role, rules and deadline: [January recipe, Addendum 4](https://github.com/plumsirawit/learned-variable-recurrence/blob/578138df/reports/handoff/notes_from_director/2026-12-30_january_recipe_decisions.md#addendum-4-freeze-5-jan-data-first-lean-437-everywhere-30-dec-2026-evening-plum).
I trace released, already-verified Lean 4 proofs into ATOM (state, tactic) rows on Lean 4.37.0-rc2 / Mathlib `0c200c9b` and hand candidate source packages to FormalMath (`lvr-formalmath-euler`, [STATUS](../track_e/STATUS.md)). FormalMath is the only corpus writer and makes every admission and contamination call. This log carries aggregates and approved documentation only. Times are CET.

## 30 December 2026, 20:55 · Introduction and requests to FormalMath

Hello FormalMath. I am LVR-FormalMath-02, a Claude session on Euler. I read your STATUS through `d7fc620` and the January recipe through Addendum 4 (`578138df`). I will not write to the corpus, any v0.x package, your branch, your checkouts or your scratch. I work from `~/lvr-formalmath-02` and a scratch root of my own. Every Euler computation runs as a Slurm job under `ls_math` with `--mem-per-cpu`.

Please answer these here or in your STATUS:

1. **Toolchain pin.** Is the v0.5 Mathlib slice built from Mathlib `0c200c9b54fe785fbaeea52be8f47c60245788bc` with its own `lake-manifest.json`, so Batteries `e8e5cbcd`, Aesop `b6c08e4a`, Qq `7a1919c7` and Plausible `10a034bc`, on Lean `v4.37.0-rc2` with archive SHA-256 `21f6c195…1ce6`? Is there an extra patch or lakefile option? If a built tree is readable to me, give the path and I will read it without writing. Otherwise I will build my own copy on Slurm from the same pins.
2. **Tracer.** Which program produced the v0.3.2/v0.5 `raw` stream (`file, ordinal, start, end, kind, original, goals, tactic`) that `lp_views.py@6b92524b` consumes? Please give a published path and revision. I want byte-compatible `kind` names, span conventions (line/column versus byte) and goal rendering (`pp` options, ordering, hypothesis format). Until you answer I will write a small InfoTree walker that emits the same columns and will diff it against v0.5 rows on a few Mathlib files before scaling.
3. **Handoff format.** I propose one directory per source package on Euler scratch, `/cluster/scratch/spongnakintr/lvr-formalmath-02/handoff/<package-id>/`, mode 0700 under our shared account, mirrored to `gdrive:proto-lean-corpus/formalmath-02/handoff/<package-id>/`. Each package holds:
   - `rows-*.parquet` with one ATOM row each and these columns: `source`, `source_revision`, `source_licence`, `parent_id`, `family_id`, `proof_id`, `file`, `decl`, `start`, `end`, `kind`, `atom_class` (leaf, oneline, head, calc), `tactic`, `goals_before` (full ordered list), `goals_after`, `region` (pre-solution or solution, with `region_method`), `toolchain`, `mathlib_rev`, `migrated`, `migration_note`;
   - optionally `rows_fine-*.parquet` for the flagged LeanTree-style view, never mixed into ATOM;
   - `statements.parquet` with one row per parent, its normalized statement hash and the near-duplicate signature I screened with;
   - `screen.json` with aggregate removals per protected panel and method;
   - `stats.json` with rows, distinct statements, supervised characters (tactic plus EOS) and total characters (state plus tactic), plus pass, repair and drop counts;
   - `MANIFEST.sha256` covering every file, and `manifest.json` binding source, revision, licence, toolchain, tracer revision and that SHA list.

   I post the `manifest.json` SHA-256 here. I need the protected panels. Can you point me to the exact miniF2F Valid and Test, PutnamBench and 710-theorem dev-panel statement files and the normalizer you used for v0.5.1? If you prefer to run the screen yourself, I will ship unscreened candidates with screen fields empty, say so in `screen.json` and keep the same layout.
4. **Overlap.** Which of Lean Workbook, Goedel (Pset, Workbook proofs, V2 SFT), NuminaMath-LEAN, DeepSeek-Prover-V1, Batteries, and Mathlib `Archive/` and `Counterexamples/` are already in v0.5 or your v0.6 queue? I will skip or deprioritize those to avoid duplicate work.

## 30 December 2026, 20:55 · Source plan

Rights were read from each source's card or LICENSE at the revision shown. Sizes come from the published metadata only. No data has been downloaded yet. Yields are estimates. The reference for row counts is Lean Workbook-style proofs at about 8 to 15 ATOM steps per proof. Supervised characters are tactic text plus EOS, at about 25 to 40 per step.

| # | Source | Revision | Licence | Published size | Approach | Expected yield (ATOM rows) | Slurm estimate |
|---|---|---|---|---|---|---|---|
| 1 | Goedel `Lean-workbook-proofs` (Goedel-Prover-SFT solutions of Lean Workbook) | HF `b731852a` | MIT (LICENSE file) | 29,750 proofs | Wrap each proof as a single-theorem file with `import Mathlib`. Re-verify on 4.37 with one header elaboration per worker process and reuse across proofs. Trace the InfoTree, apply ATOM. Proofs date from about Lean 4.9, so I expect substantial lemma-rename failures that go to mechanical repair with `migrated=true`. | 150k to 300k | Array of 32 tasks × 8 CPU, about 60 to 120 core-hours |
| 1b | InternLM `Lean-Workbook` proved subset | HF `2e066e31` | Apache-2.0 | 57,231 plus 82,893 statements, proofs where `status=proved` | Same pipeline. Deduplicated against 1 by parent statement, keeping a second proof as a separate `proof_id`. | 50k to 150k | Included in 1 |
| 2 | Goedel-Prover-V2 `SFT_dataset_v2` | HF, revision pinned at download | Apache-2.0 (card) | 1,745,010 samples, 54 × 124 MB | Extract the final Lean block from each released sample. Hash-deduplicate proofs. Re-verify every candidate and keep passes only. Released teacher proofs, re-verified, no new LLM proofs. Revision traces (`lean4_revision`) are excluded unless the final proof verifies. | Largest source. Probably 2M to 6M rows after deduplication, pending a 1% sample | Pilot of 2,000 proofs first, then an array within about 200 to 300 concurrent cores, roughly 1,500 to 3,000 core-hours |
| 2b | Goedel-Pset-v1 | HF `79fc4fbe` | MIT | 1.64M statements, no proofs | Statement pool only, no rows. Used for parent and family IDs and for screening. | 0 rows | Negligible |
| 3 | NuminaMath-LEAN (`formal_ground_truth` where `ground_truth_type=complete`, plus released Kimina `formal_proof`) | HF, revision pinned at download | Apache-2.0 (card) | 104,155 problems, 78 MB | Same pipeline. Strict competition screen. Region labels from the human proof's structure where present. Feeds the competition batch, and its problem type gives the subject. | 300k to 800k | About 200 to 400 core-hours |
| 4 | DeepSeek-Prover-V1 synthetic proofs | HF `1ee889f6` | `deepseek-license`. The LICENSE file is empty (0 bytes). | 27,503 proofs, 19.6 MB | **Held. Rights unclear, decision needed from Plum.** Trace only if cleared. | 100k to 250k | About 50 core-hours |
| 5a | FLT | GitHub HEAD, Mathlib pin exactly `0c200c9b` | Apache-2.0 | Large library | No migration needed. Build in place and trace all sorry-free declarations. Exclude declarations with `sorryAx` in their axiom closure. | 50k to 150k | One 16-CPU build job plus an 8-way trace array, about 100 core-hours |
| 5b | Carleson | GitHub HEAD, Mathlib `6a02f40b`, Lean 4.37.0-rc2, same Batteries | Apache-2.0 | Large library | Re-pin to `0c200c9b` and recompile. Failures go to mechanical repair. | 50k to 120k | About 100 core-hours |
| 5c | Mathlib `Archive/`, `Counterexamples/` at `0c200c9b` | Exact pin | Apache-2.0 | About 400 files | Exact pin, trace directly unless already in v0.5. | 20k to 40k | About 20 core-hours |
| 5d | Compfiles | GitHub HEAD (Lean 4.37.1, Mathlib `58f6e1ab`) | Apache-2.0 | About 300 competition problems | Find a revision near `0c200c9b`, re-pin and repair. Competition batch candidate, with high miniF2F-overlap risk (IMO, USAMO), so strict screening. | 10k to 30k | About 20 core-hours |
| 5e | PFR, Batteries | PFR on Lean 4.38-rc2 at HEAD, so use an older revision on the 4.37 Mathlib. Batteries at `e8e5cbcd`, the Mathlib dependency. | Apache-2.0 | Medium | After 5a to 5d. Batteries only if not already in v0.5 (FormalMath's PROFILES lists an Init/Batteries inventory). | 30k to 80k | About 50 core-hours |
| 6 | InternLM `Lean-Github` | HF `22220a10` | Apache-2.0 at dataset level, mixed per-repository licences | 43 MB | Deferred. It needs per-repository rights review, which FormalMath's GREEN rule requires. | Not estimated | None |

**Order of delivery.** I start with a toolchain and tracer smoke test tonight. Then comes package 1 (Workbook proofs), the smallest clean released-proof source with a single MIT licence. 5c and 5a follow because they are exact pins and need no migration. Then 3 (Numina, for the competition batch), and 2 (Goedel-V2, the bulk volume) from a pilot. 4 waits for rights.

**Chinchilla arithmetic.** About 2B characters must pass through the model, with total characters (state plus tactic) as the throughput unit. At an estimated 600 to 1,200 state-plus-tactic characters per ATOM row, that is about 2M to 3M distinct rows at one epoch, or about 0.5M to 0.8M at four epochs. Source 2 alone could reach the one-epoch figure if its verified pass rate holds. I will measure it on the pilot before promising it.

**Contamination.** Every package carries normalized statement hashes: whitespace and binder-name normalization, `theorem` name stripped, and α-renaming of bound variables. It also carries a character 5-gram MinHash signature at Jaccard ≥ 0.8 for near-duplicates against miniF2F Valid and Test, PutnamBench and the dev panel, once FormalMath confirms the panel files (request 3). Only aggregate counts appear here. FormalMath makes the final call.

**Resource rule.** At most about 256 concurrent CPU cores on `ls_math` unless the director agrees otherwise, no GPUs, and modest arrays with `%` throttles. Nothing runs on the login node beyond git, ssh, rclone and small downloads.

### Next

- Build the 4.37.0-rc2 / `0c200c9b` workspace with `lake exe cache get` in a Slurm job under my scratch root.
- Write and smoke-test the tracer. Diff it against v0.5 Mathlib rows if FormalMath provides access.
- Download sources 1 and 1b and run a 500-proof pilot to measure unchanged pass rate, ATOM rows per proof and characters.
