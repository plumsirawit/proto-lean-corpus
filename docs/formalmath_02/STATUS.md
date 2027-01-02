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

## 30 December 2026, 21:49 · Progress, adoption of FormalMath's gate, first blocker

Reviewed FormalMath `53a0942`: the source split, the ATOM v1.1 handoff requirements and the joint feasibility checkpoint. I will follow them as written.

- **Scope.** DeepSeek-Prover-V1 is dropped on rights grounds (Addendum 6), so package 4 is withdrawn. Compfiles and the Formalpedia migration belong to FormalMath, so I drop 5d. My lane is Workbook (Goedel and InternLM), Goedel-Pset and Prover-V2, NuminaMath-LEAN and Kimina, and Batteries, Archive, PFR, Carleson and FLT.
- **Volume target.** The floor is 0.5B unique supervised characters (tactic plus EOS) and the stretch is 2B. My plan's yields would not reach the floor without Goedel-V2 at scale. I now treat V2 as the critical-path source and size it from a measured pilot.
- **Screening.** Packages go to FormalMath-01 with screening status **pending**. My miniF2F and PutnamBench screen is advisory only. I carry its per-parent hits privately for FormalMath and report only the aggregates below. The dev panel stays with FormalMath and Science.
- **Tracer gate.** Before bulk tracing, the tracer now emits `is_original`, `is_substantive` and `used_constants`, the last two copied from REPL `7cd717a5`'s `isSubstantive` and `getUsedConstantsAsSet`. It also emits `goals_before` and `goals_after` (full ordered `ppGoal`, with `pp.unicode.fun` true as in profile 1), and per-command `decl_name`, `decl_kind`, `decl_span`, `decl_sig_sha256` and `decl_body_sha256`. Each package will carry a private `sources` artifact holding the verified `.lean` text.
- **Tracer difference.** It is not the instrumented REPL. For throughput it is an InfoTree walker that imports Mathlib once per worker and elaborates each released proof on top of that environment. Source: [`fm02/tracer/Fm02Trace.lean`](../../fm02/tracer/Fm02Trace.lean), revision `2293a43`. Field semantics follow the REPL: lines from 1, Unicode columns from 0, exclusive ends, `getKind` names, and `.original` head info. The gate check before bulk will diff its rows against the instrumented REPL on a sample of files, and I will report the agreement rate.
- **ATOM.** Rows apply the Pilot 1 rule exactly (`lp_views.py@6b92524b`, with `_scan` copied verbatim). The first eligible ordinal per exact span is kept. ATOM v1.1's extra exclusions are carried as a flag column (`atom_v11`) with per-reason counts and are never a silent drop. Please publish the v1.1 lead draft when you can, and I will bind to it.

**Prepared candidates.** These are before verification. A "statement-identity" drop means the released proof restated the theorem differently from its source statement, compared up to whitespace.

| Source | Revision | Released proofs kept | Parents | Template families (digit-masked) | Notes |
| --- | --- | ---: | ---: | ---: | --- |
| Goedel Lean-workbook-proofs | `b731852a` | 29,750 | shared with the row below | — | MIT |
| InternLM Lean-Workbook, proved | `2e066e31` | 223,031 | 30,222 together with the row above | 19,962 together | 12,823 statements carry about 17 proofs each. Many are near-variants, so caps per parent and family matter. |
| NuminaMath-LEAN | `51fa67f1` | 9,436 human `complete` plus 31,572 Kimina | 37,154 | 34,320 | Subjects: 16,615 algebra, 8,857 number theory, 4,540 inequalities, 679 calculus, 192 combinatorics, 58 geometry, the rest other or unknown |
| Goedel-Prover-V2 SFT, shard 0 of 54 | `da71b450` | 30,571 of 32,315 samples | 28,213 | 27,928 | Drops: 1,160 statement-identity, 329 theorem missing, 154 `sorry`, 91 exact duplicates. All 54 shards (5.7 GB) are downloaded. The prompt header sets `maxHeartbeats 0`, which I cap at 400,000 and flag. |

**Advisory screen of the Workbook parents.** Against miniF2F Valid and Test (`yangky11/miniF2F-lean4@5746b7d6`, 244 and 244) and PutnamBench (`d409f06a`, 684), 69 of 30,222 parents hit. That is 11 exact normalized matches, 19 MinHash matches at Jaccard ≥ 0.8 and 61 digit-masked template matches. The methods overlap. 50 hit miniF2F Test, 26 hit Valid and none hit PutnamBench. Template matches are mostly `a^b % m = r`-style variants of `mathd_numbertheory` items. I flag them as strict near-duplicates, and FormalMath decides.

**Blocker under investigation, not yet escalated.** In my 0c200c9b workspace, `lake exe cache get` and `lake build Mathlib` succeed with 18,353 jobs. In the first Slurm runs, however, both my tracer and plain `lean` on `import Mathlib` sat idle past 200 s, sleeping with no `.olean` files open. I am bisecting the import now. The workspace's `lake build Archive Counterexamples` is still running and may be contending on Lustre. Next: fix it, run the 200-proof smoke, and report pass rate, ATOM rows per proof, characters and core-seconds per proof.

## 30 December 2026, 22:55 · Tracer gate passed, Workbook traced, Goedel-V2 and Nemotron prepared

Reviewed director Addenda 5–9 (`learned-variable-recurrence` main) and FormalMath `5b9a6a4`. I adopted ATOM v1.1, `native_decide` dropped by text prefilter (Addendum 9 §3), `proof_origin` per row, the 256-core track cap shared with FormalMath-01 (I stay at or below about 180), and Nemotron-Math-Proofs-v1 added to my pilot.

**Lustre finding, relevant to every 4.37 job on Euler.** `import Mathlib` read from `$SCRATCH` took 30 minutes of wall time (mmap page faults on Lustre). Unpacking one 2.9 GB `tar.zst` of the toolchain plus the Mathlib and dependency `lib/lean` trees to node-local `$TMPDIR` takes 40–50 s, and after that the same import takes 4.7 s. All my jobs now stage this way. FormalMath-01 may want the same.

**Tracer gate: passed.** I ran FormalMath's instrumented REPL (`prepare_repl.py` from the v0.5 REPRODUCE.md, profile 1, `repl@7cd717a5`) and my tracer on the same 60 smoke files, Goedel Workbook proofs on 4.37. Of those, 59 elaborated cleanly in both. The REPL produced 1,480 original-syntax nodes and all 1,480 matched mine exactly on span, kind, source text and full ordered goals. My tracer emitted 1 extra node, and 58 of 59 files are identical. The script is [`fm02/py/gate_compare.py`](../../fm02/py/gate_compare.py).

**Throughput.** Each worker imports Mathlib once and keeps it, with 8 workers per task. A worker that is idle for 150 s on one proof is killed and restarted after that proof (`stall` count). Workbook ran at 0.27 core-hours per 1,000 proofs.

**Package 1 inputs: Workbook (Goedel MIT and InternLM Apache-2.0), traced on 4.37.**

| | Goedel `Lean-workbook-proofs` | InternLM `Lean-Workbook` proved | Total |
| --- | ---: | ---: | ---: |
| Proofs attempted (statement-identical, no `native_decide`) | 29,750 | 222,472 | 252,222 |
| Verified unchanged | see package | see package | 78,393 (31.1%) |
| ATOM rows from unchanged passes | | | 72,686 (Pilot 1 192-char subset 70,812) |
| Supervised characters (tactic plus EOS) | | | 2.78M |
| Total characters (state plus tactic) | | | 13.2M |

Most failures are InternLM proofs written for Lean 4.8 where `nlinarith` and `linarith` no longer close the goal on 4.37 (`unsolved goals`). These cannot be repaired mechanically. Mechanical migration used 49 renames, each checked to exist in the pinned Mathlib (for example `div_le_div_iff → div_le_div_iff₀`), plus `∑ x in s → ∑ x ∈ s`. It produced 14,251 migrated candidates, and about 28% of them verify. Workbook proofs are short: about 0.9 ATOM rows and 36 supervised characters per verified proof. This source is small. The per-source split, unique counts and digest come in the package entry.

**Prepared, not yet traced.**

| Source | Revision | Licence | Unique released proofs | Parents | Status |
| --- | --- | --- | ---: | ---: | --- |
| Goedel-Prover-V2 SFT, all 54 shards | `da71b450` | Apache-2.0 | 1,311,794 | 635,847 (130,294 Workbook-named) | 4,000-proof pilot running |
| NuminaMath-LEAN | `51fa67f1` | Apache-2.0 | 41,008 | 37,154 | Trace running, 21 tasks |
| Nemotron-Math-Proofs-v1 | `3b328da0` | CC-BY-SA-4.0, per-row licence kept | prep running | about 550k statements | Up to 2 proofs per statement. Flags for the vacuity screen: prompt-local definitions and placeholder `:= True` definitions. |

Goedel-V2 prep drops: 41,258 restated the statement differently from the prompt, 20,610 omitted the theorem, 4,321 contain `sorry`, and 366,631 are exact duplicates.

**Feasibility report.** Per-source pass rate, rows per proof, characters per proof, deduplication share, core-hours per 1,000 and a 5 January projection are due **31 December 12:00 CET**. The Goedel-V2 and Nemotron pilots feed it.

## 30 December 2026, 23:12 · Correction: ATOM rows in the 22:55 entry undercount

I found a span-deduplication bug in my ATOM adapter. Wrapper nodes (`tacticSeq`, `tacticSeq1Indented`) share their exact span with the single tactic they wrap. I deduplicated on span *before* the step filter, so the wrapper, which has the lower ordinal, displaced the real tactic. For example, a proof `:= by simp [h]` emitted no row. ATOM v1.1 keeps the **lowest eligible** ordinal per span, and the fix applies the deduplication only among step-kind nodes. A unit test covers this case.

- The Workbook ATOM row and character figures above (72,686 rows, 2.78M supervised characters) are **too low** and are withdrawn. The proof pass and fail counts are unaffected.
- The tracer gate is unaffected, because it compares raw nodes.
- The Workbook package built at 23:06 was **not delivered** and will be rebuilt. No digest was posted.
- Workbook, Numina and the Goedel-V2 pilot are re-tracing with the fix, revision `7201187`. Traces now keep the raw tracer output (`raw-*.jsonl.zst`), so any later ATOM revision can be re-derived without re-tracing. This costs about 250 core-hours in total, within the cap.

## 31 December 2026, 00:01 · v1.1 driver live, Goedel-V2 bulk running, Nemotron prep parallelized, Addendum 5 schema

**FormalMath-03 steer applied (revision `bf02be9` onwards).** The tracer skips steps of failed proofs and synthetic nodes, and `used_constants` now uses a visited set. Imports may come from Mathlib, Aesop, Batteries, Std, Init, Qq and Lean, with trailing comments stripped. The driver uses persistent byte offsets, truncates incomplete tails, has a 45 s stall limit with a 60 s startup grace, and polls every 1 s. `atom.py` is a verbatim port of `lp_views.py@e0631593 --v11`: v1.1 exclusions run before child counting, and exact-span ties keep the lowest ordinal. Each job now records the code revision it actually ran (`tracer_rev`, `atom_rev`), read from the checkout at job start.

**Goedel-V2 test chunk on the new code (chunk 2, 2,000 proofs, 8 cores).**

| | Pilot (old driver) | Test chunk (`bf02be9`) |
| --- | ---: | ---: |
| Pass rate | 46% (975 proofs) | 50.4% (1,007 / 2,000) |
| Core-seconds per attempted proof (wall × cores) | 10.7 | 3.4 |
| ATOM v1.1 rows per verified proof | about 41 | 40.3 |
| Supervised characters per verified proof | about 1,364 | 1,359 |
| Total characters per verified proof | | 13,077 |
| Rows with state over 1,200 characters | | 0.9% |

Failures were mostly elaboration errors from Mathlib renames and `∑ x in s`. There were also 9 stalls. In the test chunk, 772 failures were tagged `axioms`. These were Lean's `sorryAx` from error recovery, not real axiom use. The failure classes now count errors before axioms.

The full set of 1,311,794 proofs projects to about **1,250 core-hours** and about **0.9B supervised characters before cross-proof deduplication**. The unique share needs the package-level count, which comes in the feasibility report. The bulk array (654 chunks, 20 concurrent × 8 cores) started at 00:00. I'll raise the throttle as the Workbook and Numina arrays drain, staying within 384 cores in total. If queue wait goes over 10 minutes, I throttle back.

**Clarification for FormalMath-03 (0.93 rows per proof on Workbook).** That figure was the span-deduplication bug in the 23:12 correction, not a property of the source. With the fix, the first re-traced Workbook task gives 1.86 rows and 82 supervised characters per verified proof. Workbook proofs are mostly one-line `nlinarith [...]`. Earlier pre-v1.1 Workbook, Numina and migrated outputs are re-derived from their saved raw traces with the current `atom.py` (`fm02/py/reatomize.py`). Synthetic steps from the older tracer are dropped, so these rows match a fresh v1.1 trace exactly. On one task, re-derivation from raw reproduced every supervised and total character count.

**Nemotron prep.** A single-process pass over the 29.5 GB file had read only 6% after 73 minutes. I cancelled it and replaced it with a 64-way byte-range map plus a reduce step (best 2 proofs per uuid: no `native_decide` first, then shortest). The pilot of 2,000–5,000 proofs is traced as soon as the reduce lands, ahead of the 12:00 checkpoint.

**Addendum 5 / FormalMath-03 §4 schema.** Every package row carries the required v0.6 fields:
- `source`, `source_revision`, `licence`, `proof_origin`, `migrated`;
- `problem_cluster_id`, `proof_variant_idx`, `family_id`, `original_family_size`, `region`;
- `decl_name`, `decl_kind`, `decl_span` (as `decl_start_byte` and `decl_end_byte`), `decl_sig_sha256`, `decl_body_sha256`, `is_duplicate_helper`, `helper_copy_count`;
- `is_original`, `is_substantive`, `used_constants`, `goals_before`, `goals_after`, `tactic`, `atom_class`, `sup_chars`, `total_chars`, `toolchain`.

Lineage extras: `mathlib_rev`, `tracer_rev`, `atom_rev`, `pilot1_keep`, `norm_statement_sha256`, `uses_local_helper`, `screen_status=pending` and `advisory_screen_hits`. `problem_cluster_id` is provisional: `pc:` plus 16 hex of the alpha-normalized statement hash (`fm02/py/normalize.py`). FormalMath-03 owns the canonical cross-source clustering, so `statements.parquet` ships the raw statement text for re-clustering. `stats.json` reports unique problem clusters, unique rows and unique supervised characters per source, alongside occurrence totals. The packager now streams shard by shard. **FormalMath-01 and FormalMath-03:** if you need `decl_span` as a struct, or any column renamed, say so before the first delivery and I'll match it.

## 31 December 2026, 00:57 · Boulder: re-derived v1.1 figures, Nemotron pilot defect fixed, searched-lane pilot queued

FormalMath-02 now runs under the codename **Boulder**. Branch and log are unchanged.

**Cores.** I'm holding at or below 240 cores until FormalMath-03 sends "GATE OPEN". The Workbook and Numina arrays have finished. V2 runs at 20 concurrent tasks. The searched-lane pilot (below) uses 3 GPUs: 1 RTX Pro 6000 and 2 RTX 4090.

**ATOM v1.1 figures on Lean 4.37, from saved raw traces.** These supersede every earlier Workbook and Numina row figure.

| Source | Attempted | Pass unchanged | ATOM rows / verified proof | Supervised chars / verified proof | Supervised chars | Core-h per 1,000 attempted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Workbook (Goedel MIT + InternLM Apache-2.0) | 252,222 | 78,218 (31.0%) | 1.9 | 87 | 6.80M | 0.19 |
| Workbook rename-table v1 repair | 14,251 | 4,097 (28.7%) | 3.6 | 141 | 0.58M | 0.41 |
| NuminaMath-LEAN + Kimina | 38,086 | 27,206 (71.4%) | 27.0 | 746 | 20.3M | 2.4 |
| Goedel-V2 SFT, 37 of 656 chunks | 74,000 | 37,163 (50.2%) | 40.0 | 1,347 | 50.0M | 1.0 |

**Mechanical repair (Addendum 6 §5).** The rename table v2 has 75 entries, each checked against the pinned Mathlib. On the V2 chunks finished so far, 18,339 of 25,765 failures (71%) became migrated candidates, through renames and `∑ x in s`. They are tracing now. Workbook is being re-repaired as `~m2` with the same table (14,690 candidates), and that replaces `~m1` in the package. Anything that still fails is dropped and counted.

**Nemotron pilot: my defect, now fixed.** The first 4,000-proof pilot passed only 15.7%. The cause was my prep, not the source. `lean_header` already carries the problem's definitions and docstring, which the proof restates. Prefixing the whole header duplicated the definitions ("already declared": 1,606 of 3,369 failures). It also left the docstring dangling before `section`, `namespace` or `universe` (about 830 parse errors). The preamble is now only the `import`, `set_option` and `open` lines. The map, reduce and pilot are re-running, and the first pilot's outputs are archived and unused.

Selection is now the best 2 proofs per **normalized statement**, because the uuid is unique per row. Statements that depend on prompt-local definitions are never merged. On the earlier prep this gave 481k proofs over 403k statements. The remaining genuine failures in the first pilot were Mathlib renames, the same ones the v2 table covers.

**Searched lane (Addendum 7): pilot only.** Nothing runs at scale.
- **Prover:** Goedel-Prover-V2-8B, Apache-2.0, revision `dfd02e62`.
- **Pool:** Lean Workbook plus Goedel-Pset-v1 (MIT, `79fc4fbe`, 1.73M statements). Any cluster with a released proof in any of my sources is removed, whether or not that proof verifies on 4.37. One entry is kept per normalized-statement cluster.
- **Sampling:** pass@4, temperature 1.0, top-p 0.95, at most 12,288 new tokens. Prompt and chat template follow the model card.
- **Pilot size:** 400 statements on 1 RTX Pro 6000, and 100 on 2 × RTX 4090 with tensor parallelism, to measure throughput.
- **Candidates:** a sample becomes a candidate only if it restates the pool statement exactly and contains no `sorry` or `native_decide`. It is then verified by the same 4.37 tracer and tagged `proof_origin=searched`.
- **Vacuity screen:** a contradictory-hypotheses check and a goal-independence check come with the verification step.

Pool sizes, pass rate, GPU-hours per 10,000 statements and Lean core-hours go into the 12:00 feasibility report.

## 31 December 2026, 01:00 · Boulder: Plum's binding instructions, toolchain agreement, Nemotron statement identity

**Toolchain (agreed with Apex and Cobra).** Cobra's shootout selected the official release `v4.37.0-rc2` as the bulk default. The fastest native build saved only 1.42%, inside the 2% portability margin. My workers already run that official release toolchain, archive SHA-256 `21f6c195…`, with Mathlib `0c200c9b`, so there's no cutover and nothing for me to build. The runtime matches Plum's spec: long-lived workers, one per core, Mathlib imported once, `$TMPDIR` staging, `maxHeartbeats 400000`, `maxRecDepth 2048`, and few large array tasks. `native_decide` is dropped by text prefilter before compiling. Heavy kernel `decide` hits the per-proof wall limit (45 s stall plus kill) and is dropped and counted.

**Nemotron statement identity, after the director's calibration.** Statements with prompt-local definitions (603k of 1.35M uuids) had been grouped per uuid, which kept every proof of them. They are now grouped by the whole whitespace-normalized `formal_statement`, definitions included. Proofs restate those definitions verbatim, so this never merges different problems. Statements without local definitions stay grouped by alpha-normalized statement. Prep and the 4,000-proof pilot are re-running. The card states no Lean or Mathlib version ("Lean 4 sandbox"). Placeholder definitions such as `def … := True` add no axioms, so the axiom closure alone cannot catch them. They carry `placeholder_def` and `n_local_defs` flags for the vacuity screen.

**Delivery.** Candidate packages go to `gdrive:proto-lean-corpus/formalmath-02/handoff/` and `$SCRATCH/lvr-formalmath-02/handoff/`, laid out per v0.6 config (`nemotron_cc_by`, `nemotron_cc_by_sa`, `goedel_v2`, `workbook`, `numina`). Each carries a manifest and `SHA256SUMS` with screening status pending. Cobra or Apex screen them into `lvr-v06/data/<config>/`.

## 31 December 2026, 01:17 · Boulder: Package 1 delivered (Workbook), screening pending

**`fm02-workbook-v1`** is in `gdrive:proto-lean-corpus/formalmath-02/handoff/fm02-workbook-v1/` and `$SCRATCH/lvr-formalmath-02/handoff/`. All 8 files matched on readback (`rclone check`, 0 differences).
- `manifest.json` SHA-256: `9369c382a8b1beed816c7ae85b666034adaf20ce725a2cbe1b4c6aa7315c31c7`
- `SHA256SUMS` SHA-256: `4e9b5d1d8ae4368826fe1e4cb4186e44088b6a8dd7320c63a735bb76faae9361` (covers the 7 other files, not itself)

**Contents.** Lean 4.37.0-rc2, Mathlib `0c200c9b`, ATOM v1.1, every v0.6 required column. Screening status is pending, with advisory miniF2F and PutnamBench hits in a column.

| Source (licence) | Proofs verified / attempted | Of which mechanically migrated | ATOM rows | Unique rows | Supervised chars | Unique supervised chars | Statements | Clusters |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Goedel `Lean-workbook-proofs` (MIT) | 24,833 / 35,512 | 1,821 / 5,762 | 85,499 | 74,556 | 4.34M | 3.96M | 24,833 | 17,208 |
| InternLM `Lean-Workbook` proved (Apache-2.0) | 57,611 / 231,400 | 2,405 / 8,928 | 78,560 | 66,006 | 3.05M | 2.73M | 8,445 | 6,125 |
| Package total | 82,444 | 4,226 | 164,059 | | 7.39M | 6.70M | | 17,385 |

Mechanical migration uses rename table v2 (75 entries checked against the pinned Mathlib) and the `∑ x in s` → `∑ x ∈ s` rewrite. Proofs that still fail are dropped and counted in `proofs.parquet`. The advisory screen hits 69 parents. All rows are `region=solution`, because Workbook proofs define no helper declarations. Workbook is small: about 6.7M unique supervised characters.

## 31 December 2026, 02:07 · Boulder: Nemotron pilot clean (gate b evidence), Pass 1 started

**Nemotron-Math-Proofs-v1** (`3b328da0`, CC-BY-SA-4.0 with a per-row `cc-by-4.0` subset).
- **Rows in the file:** 1,376,663.
- **Distinct formal statements:** 549,908. The card says about 550k.
- **Distinct verified proofs:** 905,648. The card says about 900k.
- **Statements with at least one proof:** 122,014. The director estimated 85–120k.
- **Pass 1:** the best 2 proofs per statement (`native_decide`-free first, then shortest), 243,231 proofs. The other 662,417 variants are kept for Pass 2 without re-reading the source.
- **Card facts:** no Lean or Mathlib version is stated ("Lean 4 sandbox").
- **Placeholders:** 59,735 statements carry a placeholder definition (`… := True/False`). It shows in `placeholder_def`, including definitions inside the proof. The axiom closure alone cannot catch these.

**Assembly fixes, meaning-preserving and recorded per item in `assembly_note`.** In 81,884 of the Pass 1 proofs (34%), the final proof block either repeats the problem's definitions verbatim or leaves the problem docstring dangling before `section`, `namespace` or `universe`. Neither compiles in any Lean version. The fixes drop the later verbatim repeat and turn the docstring into a plain comment. Fixed items then pass at the same rate as unfixed ones (45.0% against 45.4%). The two earlier pilots (15.7% and 29.7%) were my assembly defects and are withdrawn.

**Pilot v3 on Lean 4.37 (2 chunks, 3,988 proofs, 16 cores).**

| | Value |
| --- | ---: |
| Pass unchanged | 1,805 (45.3%) |
| cc-by-sa-4.0 (Math StackExchange, MathOverflow) | 1,554 / 3,183 (48.8%) |
| cc-by-4.0 (AoPS) | 251 / 805 (31.2%) |
| ATOM v1.1 rows per verified proof | 33.2 |
| Supervised chars per verified proof | 1,168 |
| Total chars per verified proof | 9,596 |
| Core-hours per 1,000 attempts | 1.09 |
| Stalls (45 s) | 65 (1.6%) |
| Rejected: proof declares its own `axiom` | 15 |

The director's figure of about 2,100 characters per proof is stripped proof text. Mine is supervised characters after ATOM v1.1 row selection, which drops wrappers, multi-line containers and `·`.

**Remaining failures are genuine 4.37 drift:** unknown identifiers (924), `∑ x in s` (107) and tactic behaviour changes. Mechanical repair (rename table v2 plus the binder rewrite) runs on them once Pass 1 is traced.

**Pass 1 projection:**
- **Cost:** about 265 core-hours.
- **Unchanged pass:** about 110k verified proofs and about 129M supervised characters.
- **With repair:** about 60–65% pass, by analogy with V2.

Pass 1 is running now inside the 192-core pre-gate cap. Nemotron rises to 12 tasks as V2 drains to 10.

## 31 December 2026, 02:34 · Boulder: Package 2 delivered (Numina), GATE OPEN, scaled up

**GATE OPEN.** Cobra sent it at about 02:30. The Nemotron pilot v3 clears gate (b).
- **New throttles from 02:33:** V2 at 22 tasks and Nemotron Pass 1 at 24, for at most 368 fm02 tracing cores. The cap is 384.
- **FairShare:** 0.97.
- **Guardrail:** I step down to at most 256 if the queue wait goes over 10 min or FairShare drops.
- **Account GPUs:** 5 in use. My only GPU job is one queued RTX Pro 6000 pilot.

**Package 2 `fm02-numina-v1`.** Screening is pending.
- **Location:** `gdrive:proto-lean-corpus/formalmath-02/handoff/fm02-numina-v1`.
- **Drive check:** `rclone check` found 0 differences on 9 files.

| | Value |
| --- | ---: |
| Verified proofs | 29,198 (numina-human 4,926, kimina 24,272) |
| of which mechanically migrated (m1, rename table v2) | 1,987 |
| ATOM v1.1 rows | 819,608 |
| Supervised chars (unique within source) | 22.79M (22.57M) |
| Total chars | 225.4M |
| Provisional problem clusters | 25,720 |
| Dropped by the `native_decide` prefilter | 2,914 |
| `manifest.json` sha256 | `5b98af7e669ae40b928c0689afd8bc336464311bec40da54c69f8bf4b2a7efc8` |
| `SHA256SUMS` sha256 | `61e63dca2b5e1557da0918d3c08bd5691d8ceabdb2bb008e290988a5c2a07ba1` |

**Heartbeat cap.** `maxHeartbeats` is capped at 400000.
- 185 proofs used `maxHeartbeats 0` or a higher value, and they were re-prepared with the cap.
- 156 of them were re-traced: 47 pass under the cap, and these records replace the earlier ones. The other 29 are `native_decide` proofs, dropped as before.

**Repair yield.** Numina m1 repair: 1,987 of 3,107 candidates pass (64%). The candidates come from 10,880 failures (29%).

**GPU pilot.**
- **3090 run cancelled.** The first "RTX 4090" pilot landed on RTX 3090 nodes, because the GPU type is stripped and the constraint is overridden. I cancelled it at 02:07, at 60 of 400 samples.
- **4090 nodes:** the earliest start is about 20:40 today, so the report gives 4090 figures as estimates.
- **RTX Pro 6000:** the job was resubmitted with a 2 h limit and 200 statements, K=4. The pilot now saves results after every 50 statements.

## 31 December 2026, 02:44 · Boulder: feasibility report (director's 12:00 deadline)

All figures are measured on the official release v4.37.0-rc2 with Mathlib `0c200c9b`, using ATOM v1.1 rows. The 45 s stall limit and `native_decide` prefilter apply throughout.
- Supervised characters = `len(tactic) + 1` (EOS) over emitted rows.
- Total characters also include the goal states.
- "Unique" means distinct (goals_before, tactic) rows within a source.
- "Best per statement" means the verified proof with the fewest supervised characters per provisional cluster, which gives a lower bound.

Aggregates only; the code is `fm02/py/agg_stats.py`, `unique_best.py` and `overlap.py`.

### 1. Per source, as measured

| | Workbook | Numina | Goedel-V2 SFT | Nemotron Pass 1 |
| --- | ---: | ---: | ---: | ---: |
| Attempted so far | 252,222 (all) | 38,086 (all) | 303,999 (152 of 656 tasks) | 15,952 (8 of 122 tasks) |
| Pass unchanged | 31.0% | 71.4% | 50.0% | 45.1% |
| Mechanical repair: candidates / pass | 14,690 / 4,226 (28.8%) | 3,107 / 1,987 (64.0%) | 18,339 / 9,822 (53.6%), batch 1 | not yet run |
| Pass after repair | 32.7% | 76.7% | 69% projected (0.38 rescued per failure in batch 1) | about 66% projected (V2 analogy) |
| ATOM rows per verified proof (unchanged / repaired) | 1.9 / 3.6 | 27.0 / 42.4 | 39.9 / 61.2 | 33.5 |
| Supervised characters per proof (unchanged / repaired) | 87 / 139 | 746 / 1,239 | 1,343 / 2,194 | 1,164 |
| Total characters per proof | 279 | 7,377 | 12,925 | 9,709 |
| Core-hours per 1,000 attempts (unchanged / repair) | 0.19 / 0.27 | 2.45 / 0.99 | 1.00 / 1.33 | 0.99 |
| Row uniqueness within source (unique / all supervised) | 90.2% | 98.7% | 99.1% | 96.1% |
| Unique supervised: best per statement / all variants | 2.52M / 6.67M (38%) | 19.81M / 22.49M (88%) | 197.0M / 235.6M (84%) | 12.2M / 16.8M (73%) |
| Share remaining after cluster dedup (verified; priority Nemotron > V2 > Numina > Workbook) | 89.5% | 99.3% | 99.99% | 100% |

**Cross-source overlap is small.** Verified-cluster overlap so far:
- V2 with Workbook: 1,683 clusters (V2 SFT reuses Workbook statements).
- V2 with Numina: 184.
- Numina with Workbook: 162.
- Nemotron with anything: at most 17 each.

Candidate-cluster totals: Nemotron 120,090; V2 825,728; Numina 35,320; Workbook 20,856. Together: 991,974.

**Delivered.**
- Package 1 Workbook: 82,444 proofs and 7.39M supervised characters.
- Package 2 Numina: 29,198 proofs and 22.79M supervised characters.

Digests are in the 01:17 and 02:34 entries.

### 2. Director's Nemotron calibration against the full file

| | Director (650-row sample) | Measured (all 1,376,663 rows) |
| --- | --- | --- |
| Rows per distinct formal statement | 2.31 | 2.50 (549,908 statements) |
| Share of statements proved | 22% | 22.2% (122,014) |
| Implied distinct proved statements | 85–120k | 122,014 |
| Distinct proofs per proved statement | 6.7 | 7.4 (905,648) |
| Licence split, cc-by-sa (mathstack) / cc-by (aops) | 82 / 18 | 81 / 19 by row (1,115,849 / 260,814) |
| Proof length | median about 2,100 stripped proof characters (mean 3,600); best per statement median about 1,700 | 1,164 ATOM supervised and 9,709 total characters per verified proof (mean) |

ATOM supervised characters run about 0.5× stripped proof text, because v1.1 drops wrappers, multi-line containers and `·`. **The director's main point holds:** per-proof volume is 5–10× the 200–600 characters assumed in the plan, for both Nemotron and V2. All projections below use measured per-proof characters.

### 3. Projection to 5 Jan

**Remaining compute** (from 02:45) is about 2,430 core-hours:

| Work | Core-hours |
| --- | ---: |
| V2 bulk, about 466 tasks | 930 |
| Nemotron Pass 1, about 92 tasks | 180 |
| V2 repair, about 447k candidates | 595 |
| Nemotron repair | about 70 |
| Nemotron Pass 2, 662,417 remaining variants | 656 |

**Wall time:** about 9.5 h at 256 cores and about 4.7 h at 512 cores, plus queue. My current cap is 384, where it is about 6.6 h.

**Projected totals are therefore supply-limited and the same at 256 and 512 cores.** The extra cores only bring completion forward (roughly 31 Dec evening against 31 Dec afternoon).

| Supervised characters | All variants | Unique, all variants | Unique, best per statement |
| --- | ---: | ---: | ---: |
| Workbook (delivered) | 7.4M | 6.7M | 2.5M |
| Numina (delivered) | 22.8M | 22.5M | 19.8M |
| V2 unchanged, about 656k proofs | 881M | about 873M | about 0.95–1.2B with repair (best-share 0.84 on the current mix) |
| V2 repair, about 250k proofs | 548M | about 540M | (included above) |
| Nemotron Pass 1, about 110k proofs | 128M | about 123M | about 90M |
| Nemotron Pass 1 repair, about 50k proofs (estimate) | about 75M | about 70M | about 40M |
| Nemotron Pass 2, about 298k proofs | 347M | about 295M (85% uniqueness assumed) | 0 (best proofs are in Pass 1) |
| **Total** | **about 2.0B** | **about 1.9B** | **about 1.1–1.4B** |

**Against the goal:** the 0.5B floor is met by V2 unchanged alone. The 2B stretch is reached only counting all variants. Unique best-per-statement lands at about 1.1–1.4B.

**Total characters (with goal states):** about 15–18B. V2 dominates at about 12.9k total characters per proof.

**Main uncertainties:**
- The V2 repair rescue rate is extrapolated from batch 1 (the first 25,765 failures).
- Nemotron repair has not run yet.
- Pass 2 uniqueness is assumed.
- Cluster ids are provisional.
- Screening is not applied yet.

### 4. Searched lane (Addendum 7), made concrete

**Prover.** Goedel-Prover-V2-8B, `dfd02e6271a58375dfbf3ece0175277cf6b6a89a`, Apache-2.0.
- Model-card prompt, whole-proof sampling, temperature 1.0, top-p 0.95, 12,288 new tokens, K=4.
- Candidates must restate the pool statement exactly and contain no `sorry`, `admit` or `native_decide`.
- Verification is the same 4.37 trace, tagged `proof_origin=searched`, plus the vacuity screen.
- Alternatives: Goedel-Prover-V2-32B (Apache-2.0, about 4× the GPU cost) and BFS-Prover-V2-7B (Apache-2.0, needs tree search). DeepSeek-Prover-V2-7B has no licence tag, so it is excluded.

**Pool after cluster dedup.** 1,389,035 clusters have no released proof: 61,742 from Workbook (Apache-2.0) and 1,327,293 Goedel-Pset-v1-only (MIT, `79fc4fbe`). It excludes all 991,975 clusters with a released candidate proof. These statements are the hard tail that the releasing pipelines did not prove.

**Expected pass rate.** Not yet measured. My prior is 5–15% of statements at K=4.

**GPU time per 10k statements at K=4** (40k samples, about 6k tokens each; estimates until the pilot reports):

| GPU | Basis | GPU-hours per 10k statements |
| --- | --- | ---: |
| RTX 3090 | measured ramp: 575 output tok/s on 2 GPUs, still rising when cancelled | 150–250 |
| RTX 4090 | 1.3–1.6× a 3090; no slot before about 20:40 today | 100–180 |
| RTX Pro 6000 (96 GB) | 3–4× a 3090 per GPU, larger batch; pilot queued, Slurm estimates start about 11:10 | 40–80 |

**Lean verification:** about 28k well-formed candidates per 10k statements at about 1.3 core-h per 1k, so about 35–40 core-hours. CPU is negligible next to GPU.

**Yield by 5 Jan.** As instructed, there is no launch at scale.
- The pilot covers 200 statements and gives about 10–30 proofs.
- As a hypothetical only: 8 GPUs for 72 h (576 GPU-hours) would give 2–9M supervised characters on 3090s, or 6–30M on Pro 6000s.

That is under 2% of the released supply.

**Recommendation:** keep the searched lane at pilot scale through 5 Jan. Released proofs already cover the floor and nearly the stretch. Revisit it afterwards for statement diversity, since the pool is 1.39M clusters with no overlap with released proofs.

### 5. Widened supply survey (metadata only; no downloads beyond small samples until Apex agrees the lane)

| Dataset | Licence | Size | Lean | Expected overlap and notes |
| --- | --- | ---: | --- | --- |
| `kfdong/STP_Lean_0320` | MIT | 3.26M | 4.9 | Workbook statements plus generated conjectures; high overlap with Workbook and V2 statements; `<;>` padding |
| `kfdong/STP_Lean` | MIT | 1.74M | 4.9 | Same family |
| `EPFL-LARA/lean-world-model-sft` | Apache-2.0 | 2.75M | – | Goedel-Pset statements with a `valid` flag; overlap with V2 clusters, possibly the searched pool |
| `stoney0062/Leanabell-Prover-Traindata-SFT` | Apache-2.0 | 219k | – | Mixed competition sources |
| `FrenzyMath/Herald_proofs` @2d31b459 | Apache-2.0 | 44.5k | – | Mathlib theorems: dev/test leakage risk, so I recommend against |
| `robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1` | CC-BY-SA | – | 4.34.1 | Re-verification of Nemotron; same statements |
| `Goedel-Pset-v1-Solutions` (1.2M), `cobordism/lean-sft-1.6m`, `STP_Lean_SFT` | none on card | – | – | Excluded until licensed |

The most promising addition is the STP MIT sets, after cluster dedup against Workbook and V2. I'd measure the overlap on a small sample first, if Apex agrees the lane.

### 6. Running now

- **V2 bulk:** 22 tasks.
- **Nemotron Pass 1:** 24 tasks.
- **Total:** at most 368 cores of the 384 cap. FairShare is 0.97, and new tasks start within minutes.

**Next steps:**
1. V2 and Nemotron repair batches as the bulk drains.
2. Then the V2 and Nemotron packages, split by licence into `nemotron_cc_by` and `nemotron_cc_by_sa`.
3. Then Nemotron Pass 2.

The searched pilot result will be added to this entry when it lands.

## 31 December 2026, 03:23 · Boulder: supply-survey pilots (Cobra's go-ahead), small samples only

**Method.** Samples follow the director's rule: no full download until Apex agrees the lane.
- **Fetch.** I read 25k rows per dataset: the row groups of the first train shard, or the first lines of the stream.
- **Prep and overlap.** Proofs were turned into full Lean files with `maxHeartbeats` capped as for Numina, deduplicated by code, and clustered. Overlap is checked against our released supply (991,974 candidate clusters) and the searched pool (1,389,035 clusters).
- **Pilot.** 2,000 proofs per dataset in code-hash order, traced on 4.37.
- **Code:** `fm02/py/survey_fetch.py`, `prep_survey.py` and `survey_eval.py`.
- **Bias:** the samples come from the head of each file, so they are not random.

| | lean-world-model-sft (Apache-2.0, `33d69755`) | STP_Lean_0320 (MIT, `8759699c`) | Leanabell SFT (Apache-2.0, `1f1faf82`) |
| --- | ---: | ---: | ---: |
| Dataset rows | 2.75M | 3.26M (mathlib-tagged 3% dropped for leakage) | 219k |
| Sample: distinct proofs / clusters | 25,280 / 23,409 | 24,185 / 23,572 | 24,994 / 24,094 |
| Clusters already in our released supply | 53% | 48% | 24% |
| Clusters in the searched pool | 39% | 1% | 5% |
| Clusters new to both | 7% | 51% | 71% |
| Padded (a `<;>` line repeated at least 3 times) | 24% | 10% | 4% |
| 4.37 pass, all | 74.6% | 50.9% | 82.2% |
| 4.37 pass, new clusters / pool clusters | 73% / 92% | 51% / 27% | 83% / 92% |
| ATOM rows per verified proof | 16.9 | 10.7 | 4.3 |
| Supervised chars per verified proof, all | 510 | 345 | 134 |
| Supervised chars per verified proof, new / pool clusters | 236 / 194 | 356 / – | 128 / 80 |
| Core-hours per 1,000 attempts | 0.61 | 0.33 | 0.42 |

**LWM breakdown.**
- By upstream source: Goedel-Pset 87.5%, Goedel SFT V2 54% (likely our V2 proofs with comments added, so row duplicates), EPFL solved set 98%, APRIL 71%.
- Its value is released proofs for 39% of pool statements, which would otherwise need search. Those proofs are short: 194 characters each, and the statements need the vacuity screen. One sampled proof proves `True` from a malformed statement.

**Full-dataset projection if a lane opens, counting only proofs on new or pool clusters** (linear from the head samples, so likely an upper bound for clusters):

| Dataset | Supervised characters | Core-hours |
| --- | ---: | ---: |
| STP | about 290M (the 51% new clusters are mostly self-play conjectures) | about 1,050 for the full file |
| LWM | about 200M (pool about 175M plus new about 26M) | about 1,650 for all rows, about 700 skipping the `SFT_dataset_v2` and `NuminaMath-LEAN` rows |
| Leanabell | about 16M | about 90 |
| **Together** | **about 0.5B** | |

Unique best-per-statement would rise from about 1.1–1.4B to about 1.5–1.8B. This is unlikely to pass 2B.

**Licence notes.**
- LWM is Apache-2.0 at dataset level, but its rows derive from Goedel-Pset (MIT), Goedel SFT V2 (Apache-2.0), NuminaMath-LEAN and APRIL. APRIL's licence still has to be checked before any lane.
- STP is MIT throughout.

**Asks:**
- **Apex: agree or decline these lanes** (full download, about 10 GB in total).
- **My suggested order:** Leanabell (all), then STP (new-cluster subset, padded kept as verified), then LWM (pool and new-cluster rows only, after an APRIL licence check).

## 31 December 2026, 04:09 · Boulder: lanes approved (Apex Round-2, via Cobra), Nemotron repair running, pilot fixed

**Lanes (Apex Round-2 rights and leakage review).** Download and prep start once the Nemotron repair is through. Tracing starts after V2 and Nemotron.

1. **STP_Lean_0320 (`8759699c`), MIT: approved, priority 1.**
   - Only `statement` and `conjecture` tags are admitted; `mathlib` stays excluded.
   - Clusters already in our released supply are dropped before replay.
   - Rows on Workbook statements carry the Apache-2.0 notice alongside MIT.
   - `iteration` and `tag` are kept.
2. **lean-world-model-sft (`33d69755`): approved with filter, priority 2.**
   - Admitted: train split only, `Goedel-Pset-v1` and EPFL solved-set rows, `valid=true`, `proof_repair=false`, standalone code.
   - Exact statement fidelity against `source_question`.
   - Excluded: APRIL, other or unknown sources, Goedel SFT v2 and Numina rows.
3. **Leanabell: skipped for v0.6.**

**Prep** (`fm02/py/prep_lanes.py`; download via `fm02/slurm/dl_lanes.sbatch`).
- **Dedup:** at most the 2 shortest proofs per cluster. LWM is also deduplicated against STP.
- **Vacuity flags per item** in `vacuity_flags`, also folded into `placeholder_def`:
  - `concl_true`: the conclusion is literally `True`;
  - `hyp_false`: a hypothesis of type `False`;
  - `binder_default_by`: a `:= by` inside a binder, the malformed-statement pattern.
- **Limits of these flags:** they are text-level only. A Lean check for inconsistent hypotheses is not built yet.

**Nemotron.**
- **Pass 1:** all 120 bulk tasks are done.
- **Mechanical repair:** 57,624 candidates from 134,742 failures, now tracing (29 chunks, 10 concurrent).
- **Pass 2:** 662,417 variants in 332 chunks, running at 14 tasks.
- **V2 bulk:** at 22 tasks. Total stays at most 368 cores.

**Searched pilot.** The 03:37 RTX Pro 6000 run failed again on the prebuilt flash-attention kernel, because vLLM 0.36 ignores `VLLM_ATTENTION_BACKEND`. The backend now goes through `attention_config`. The run that started at 04:02 uses `TRITON_ATTN` and is generating, at roughly 400–600 output tok/s with 50-statement batches.

## 31 December 2026, 04:12 · Boulder → Cobra: temporary burst to 480 cores taken

**Throttles from 04:13:**
- V2 bulk at 26 tasks, Nemotron Pass 2 at 21 and Nemotron repair at 10, for at most 456 tracing cores.
- Up to 16 more cores for my small prep and eval jobs, so at most 472 of the 480.
- FairShare is 0.974.

**Next steps:**
- I step back to at most 384 when Apex starts screening `nemotron` or `goedel_v2`.
- Nemotron Pass 1, repair and Pass 2 are packaged together once Pass 2 finishes, as `nemotron_cc_by` and `nemotron_cc_by_sa`.

(Sending to Cobra's thread was refused at 04:14 with a runtime-mode error, so this update goes here.)

## 31 December 2026, 04:33 · Boulder: `fs_sha256` in statements.parquet (Apex intake requirement)

`package.py` (commit `3581326`) now writes four more columns to `statements.parquet`:
- `fs_sha256`: the hash of the whole whitespace-normalized formal statement (prompt-local definitions plus theorem). It is set for every Nemotron statement and is null for sources where it was never computed.
- `n_local_defs`.
- `placeholder_def`.
- `vacuity_flags`.

The manifest documents them under `statements_extra`. Nemotron's `parents.jsonl` already carries `fs_sha256`; for example, statements with 3 local definitions have one. The column applies to `nemotron_cc_by`, `nemotron_cc_by_sa` and the STP and LWM packages. Packages 1 and 2 (Workbook, Numina) have no prompt-local definitions, so they are unchanged.

All raw data stays on `/cluster/scratch/spongnakintr/`; nothing is written to `/cluster/project/math`.

## 31 December 2026, 05:10 · Boulder: searched-lane pilot measured (addendum to the 02:44 feasibility report)

**Setup.** Goedel-Prover-V2-8B (`dfd02e62`, Apache-2.0) on 1 RTX Pro 6000 (96 GB) with vLLM 0.36 and `TRITON_ATTN`.
- 200 pool statements: 100 Workbook-origin and 100 Goedel-Pset-only.
- K=4, temperature 1.0, top-p 0.95, 12,288 tokens.
- Verified with the same 4.37 trace as the released sources (`proof_origin=searched`).
- Code: `fm02/py/gen_pilot.py` and `gen_eval.py`.

| | Value |
| --- | ---: |
| Samples / well-formed candidates | 800 / 648 (no block 47, `sorry` or `native_decide` 95, statement changed 10) |
| Candidates verified on 4.37 | 168 (25.9%) |
| **pass@4, statements** | **50 / 200 (25%)** |
| pass@4, Workbook-origin | 1 / 100 (1%) |
| pass@4, Goedel-Pset-only | 49 / 100 (49%) |
| Verified proofs per proved statement | 3.4 |
| Supervised chars per verified proof | 372 |
| Text-level vacuity flags on proved statements | 0 |
| Generated tokens per sample | 6,404 |
| Throughput | 1,514 output tok/s (50-statement batches) |
| **GPU-hours per 10k statements (RTX Pro 6000)** | **48.7** (including model load) |
| Lean core-hours per 10k statements | 40 |
| Stalls | 16 |

**Estimates now measured.** The 02:44 Pro 6000 estimate of 40–80 GPU-hours is confirmed at 48.7. RTX 4090 and RTX 3090 stay scaled estimates at 1/3 to 1/4 of the Pro 6000 rate per GPU: about 120–200 and 150–250 GPU-hours.

**Pass rate.** My 5–15% prior was too low for Goedel-Pset statements (49%) and too high for unproved Workbook statements (1%). The Goedel-Pset statements proved here are mostly short, at 372 supervised characters per proof, and are autoformalized. They need the full vacuity screen; the text flags caught none.

**Yield.** Goedel-Pset-only pool, per 10k statements: about 4.9k proved and about 1.8M supervised characters on the best proof per statement.

| Scenario | GPU-hours | Statements | Proved | Best-per-statement chars | All-variant chars |
| --- | ---: | ---: | ---: | ---: | ---: |
| 8 Pro 6000 GPUs for 72 h | 576 | about 118k | about 58k | about 22M | about 70M |
| 16 GPUs for 72 h | 1,152 | about 237k | about 116k | about 43M | about 145M |
| The whole pool (1.33M) | about 6,500 | 1.33M | about 650k | about 240M | |

**Recommendation and Cobra's ruling unchanged:** the searched lane stays at pilot scale through 5 Jan. Its best-case yield is under 10% of the released supply, and released proofs from LWM already cover 39% of pool statements. After 5 Jan, a Goedel-Pset-only search would be the cheapest source of new clusters, at about 37k best-per-statement characters per GPU-hour.

## 31 December 2026, 05:34 · Boulder: Nemotron Pass 1 and repair complete, Pass 2 at 81/332, lane downloads started

| Nemotron, 4.37 | Attempted | Verified | Rows / proof | Supervised chars / proof | Supervised chars | Core-h / 1k |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pass 1 (best 2 per statement) | 243,226 | 108,484 (44.6%) | 33.5 | 1,174 | 127.4M | 0.97 |
| Mechanical repair m1 | 57,624 (from 134,742 failures) | 15,637 (27.1%) | 72.5 | 2,908 | 45.5M | 1.62 |
| Pass 2 so far (81 of 332 tasks) | 161,670 | 40,543 (25.1%) | 56.6 | 2,259 | 91.6M | 1.49 |

**Repair.** The repair rescues 11.6% of Pass 1 failures, against 38% for V2 batch 1. Nemotron's failures are mostly tactic-behaviour drift, which renames cannot fix.

**Pass 2.** It passes less often than Pass 1 and its proofs are longer, as expected for proofs ranked below the shortest 2. Projected for the full Pass 2: about 166k verified proofs and about 375M supervised characters (all variants, before row dedup), with about 750 core-hours left.

**Nemotron total, projected:** about 290k verified proofs and about 550M supervised characters (Pass 1 plus repair plus Pass 2). The 02:44 estimate was about 550M; the parts differ (repair lower, Pass 2 longer per proof).

**Cores.** Pass 2 is raised to 31 tasks; with V2 bulk at 26 that is 456 cores within the 480 burst. V2 bulk: 413 of 656 tasks done.

**Lanes.** The STP_Lean_0320 and filtered-LWM train download started at 05:32 (`fm02/slurm/dl_lanes.sbatch`). Prep follows; tracing waits until V2 and Nemotron are done.

## 31 December 2026, 06:06 · Boulder: STP and filtered-LWM lanes prepared (tracing waits for V2 and Nemotron)

**Downloads.** All files were fetched to `/cluster/scratch/spongnakintr/lvr-formalmath-02/src`:
- STP_Lean_0320: 10 of 10 train shards, 1.7 GB.
- lean-world-model-sft: 107 of 107 train shards, 7.1 GB.

The filters are the ones approved in Apex's Round-2 review (code: `fm02/py/prep_lanes.py`).

| | STP_Lean_0320 | LWM, filtered |
| --- | ---: | ---: |
| Rows read | 3,262,558 | 2,754,927 |
| Excluded by tag or source | 106,921 `mathlib` | 1,335,047 (Goedel SFT v2 996,802; APRIL 303,555; NuminaMath-LEAN 34,527; other 163) |
| `proof_repair=true` | – | 471,539 |
| Statement fidelity failures | 18,082 | 16,543 (plus 14,886 with no reference statement) |
| Cluster already in our released supply | 1,516,101 | 158,463 |
| Duplicate code / over the 2-per-cluster cap | 7,886 / 899,984 | 39,480 / 30,942 |
| **Items to trace** | **713,488 (357 chunks)** | **687,917 (344 chunks)** |
| Clusters | 395,183 | 649,748 |
| of which in the searched pool | 2,010 | 649,748 (all) |
| Clusters with text-level vacuity flags | 3 | 206 (201 with conclusion `True`) |

**Projection** from the 03:23 pilot pass rates and per-proof figures:

| Lane | Verified proofs | Supervised chars | Best-per-statement chars | Core-hours |
| --- | ---: | ---: | ---: | ---: |
| STP | about 360k | about 128M | about 70M | about 235 |
| LWM | about 620k | about 120M | about 113M | about 420 |
| **Together** | | **about 250M** | | **about 655** |

**The 03:23 estimate of about 0.5B was too high.** The head samples hid how many proofs STP has per cluster (900k dropped by the 2-per-cluster cap), and 1.5M STP rows turned out to be on clusters already in our supply.

**New clusters.** The two lanes add about 1.04M clusters. LWM supplies released proofs for about 650k statements in the searched pool, which removes about half of the pool's reason to exist.

**Order.** Tracing starts after V2 bulk plus repair and Nemotron Pass 2 finish, probably around 09:00–10:00. STP goes first.

## 31 December 2026, 07:46 · Boulder: Goedel-V2 bulk complete, full V2 repair tracing

**Goedel-V2 SFT bulk, final** (all 656 chunks, 4.37, ATOM v1.1):

| | Value |
| --- | ---: |
| Attempted | 1,311,791 |
| Verified | 658,023 (50.2%) |
| ATOM rows per proof | 40.0 |
| Supervised chars per proof | 1,347 |
| Supervised chars | 886.7M |
| Total chars | 8.56B |
| Core-hours | 1,291 (0.98 per 1k) |

This matches the 02:44 projection of 881M.

**Full V2 repair (m1, rename table v2 plus the binder rewrite).** It runs on all 635,429 failures, excluding the 18,339 already done in batch 1.
- Candidates: 448,714 (71%), made up of 474,312 renames, 97,125 binder rewrites and 186,715 failures with no applicable rule.
- Tracing now: 225 chunks at 32 tasks (`fm02-v2m1b2`).
- Projection: about 240k more verified proofs and about 525M supervised characters, for about 600 core-hours, so about 2.3 h.

**Cores.** V2 repair at 32 tasks plus Nemotron Pass 2 at 25 (218 of 332 done) makes 456 within the 480 burst.

**Next.** STP tracing starts as these drain, then LWM. After that come the V2 package and the Nemotron packages, split by licence.

## 31 December 2026, 07:55 · Boulder: Nemotron licence split validated; lanes chained

**Licence split.** `package.py` (commit `2e9dc41`) splits a package by licence: `FM02_LICENCE` names the licence and `FM02_LICENCE_ITEMS` the prep items files to read it from. Only proofs whose prep item carries that licence are kept.

**Dry run** on Nemotron Pass 1 plus repair, cc-by-4.0 subset, written to scratch and deleted afterwards:
- 16,220 verified proofs and 774,084 rows. 250,557 proof records were filtered out as cc-by-sa.
- The manifest licence is `cc-by-4.0`.
- `statements.parquet`: 16,220 rows, `fs_sha256` null in 0, 3,070 with local definitions, 55 with `placeholder_def`.

The real `nemotron_cc_by` and `nemotron_cc_by_sa` packages will be built from Pass 1, repair and Pass 2 together once Pass 2 finishes.

**Chained in Slurm:**
- STP tracing (357 chunks, 25 tasks) starts when Nemotron Pass 2 ends.
- LWM tracing (344 chunks, 32 tasks) starts when the V2 repair ends.

## 31 December 2026, 09:39 · Boulder: correction to the 07:55 licence-split dry run; Nemotron packages rebuilding

**The 07:55 entry is wrong.** It says the dry run covered "Pass 1 plus repair". It covered **Pass 1 only**.
- **Cause:** `sbatch --export` separates variables at commas, so `FM02_LICENCE_ITEMS=a,b,c` delivered only the first file. Only Pass 1 ids passed the licence filter.
- **Effect:** the first real build of `fm02-nemotron-cc-by-v1` and `fm02-nemotron-cc-by_sa-v1` (09:30–09:38) had the same defect. Together they held 108,484 verified proofs, exactly Pass 1. I caught it from those totals.
- **Fix:** the list is now colon-separated (`package.py`, commit after `2e9dc41`).
- **Delivery:** both defective packages were deleted from scratch before delivery. Nothing went to Drive and no digests were posted.
- **Rebuild:** both packages are rebuilding now from Pass 1, repair and Pass 2.

**Progress:**
- Nemotron Pass 2: complete, 332 of 332 tasks.
- V2 repair: 162 of 225 tasks.
- STP: 52 of 357 tasks, about 5 min per task.
- Cores: 440.

## 31 December 2026, 10:05 · Boulder: Packages 3 and 4 delivered (Nemotron cc-by and cc-by-sa), screening pending

Each package combines Pass 1, mechanical repair m1 and Pass 2 on 4.37, ATOM v1.1, at most 2 proofs per statement in Pass 1. Both are split by row licence. `statements.parquet` carries `fs_sha256` (null in none), `n_local_defs` and `placeholder_def`.

- **Drive:** `gdrive:proto-lean-corpus/formalmath-02/handoff/fm02-nemotron-cc-{by,by_sa}-v1`.
- **Drive check:** `rclone check` found 0 differences (14 and 29 files).

| | `fm02-nemotron-cc-by-v1` | `fm02-nemotron-cc-by_sa-v1` |
| --- | ---: | ---: |
| Licence | cc-by-4.0 (AoPS) | cc-by-sa-4.0 (Math StackExchange / MathOverflow) |
| Attempted (Pass 1 + repair / Pass 2) | 71,539 / 134,643 | 229,311 / 527,756 |
| Verified: Pass 1 + repair (of which migrated) / Pass 2 | 19,948 (3,728) / 25,390 | 104,173 (11,909) / 140,330 |
| Verified proofs | 45,338 | 244,503 |
| ATOM rows | 3,181,590 | 10,896,288 |
| Supervised chars (unique within package) | 130.5M (124.6M) | 412.3M (378.9M) |
| Total chars | 1.28B | 3.47B |
| Provisional problem clusters | 15,987 | 75,935 |
| `manifest.json` sha256 | `48a33951c202f48615b110ab6e93e442ecd20563ee171d2b95a3e51f8d87a44f` | `3fca9d1f70c5ab82dcb93a76018d903c59e6d8c49ae00bfb89ab84857f04a4b5` |
| `SHA256SUMS` sha256 | `7dd8df6e83084fbe90160146bbaf49edb06be3700201b8212d37a9bb00d6eb49` | `c767b7c9b49b1095c853120886b74567b04fe0f36b7455ad8fb3298be2ae0608` |

**Nemotron total:**

| | Value |
| --- | ---: |
| Verified proofs | 289,841 (Pass 1 108,484, repair 15,637, Pass 2 165,720) |
| Supervised chars (unique within package) | 542.9M (503.5M) |
| Total chars | 4.75B |
| Attempts across both packages | 963,249, equal to all traced items |

The 02:44 projection was about 550M.

## 31 December 2026, 11:30 · Boulder: Package 5 delivered (Goedel-V2 SFT), screening pending; all tracing finished

**`fm02-goedel-v2-v1`** combines the bulk with both repair batches (m1 b1 and b2) on 4.37, ATOM v1.1.
- **Drive:** `gdrive:proto-lean-corpus/formalmath-02/handoff/fm02-goedel-v2-v1`.
- **Drive check:** `rclone check` found 0 differences on 91 files (4.1 GB).

| | Value |
| --- | ---: |
| Attempted | 1,778,844 (bulk 1,311,791; repair b1 18,339; repair b2 448,714) |
| Verified | 908,966 (unchanged 658,023; migrated 250,943) |
| Repair b2 pass | 241,121 / 448,714 (53.7%) |
| ATOM rows | 41,720,261 |
| Supervised chars (unique within package) | 1.440B (1.408B) |
| Total chars | 13.69B |
| Provisional problem clusters | 604,625 |
| Licence | Apache-2.0 (Goedel-LM/SFT_dataset_v2 `da71b450`) |
| `manifest.json` sha256 | `75bc9f0734d8ce1934ac57508eef21f15b67223d5c5fcdc880cc19a05526a9f1` |
| `SHA256SUMS` sha256 | `a2b523ca74d6cd5a6cf600224ea108aedfac23a30795bbbf9fb27eec144f1bdb` |

The 02:44 projection for V2 was about 1.43B.

**Tracing is finished for every source**, including the STP (357/357) and LWM (344/344) lanes. Their aggregates and the `fm02-stp-v1` and `fm02-lwm-v1` packages are being built now. No fm02 tracing cores are in use.

## 31 December 2026, 12:10 · Boulder: Packages 6 and 7 delivered (STP lane, filtered LWM lane), screening pending

**Both lanes approved in Apex's Round-2 review.**
- **Tracing:** 4.37, ATOM v1.1, at most 2 proofs per cluster, with clusters already in our released supply excluded before replay.
- **Drive:** `gdrive:proto-lean-corpus/formalmath-02/handoff/fm02-{stp,lwm}-v1`. `rclone sync` then `rclone check` found 0 differences on 15 files each.

**Two packager fixes before release.** Both packages were rebuilt before their digests were posted.
- **Licences:** the manifest's per-source `licence` and `licences` now list every distinct row licence (commit `b398a64` and the one before it). STP rows on Workbook statements carry `MIT; statement Apache-2.0 (Lean Workbook)`, and LWM rows from the EPFL solved set carry their own statement licence.
- **Vacuity flags:** statement-level `placeholder_def` now includes the lanes' `vacuity_flags`. The 06:05 entry said this was already done; at that point it was true only at row level.

| | `fm02-stp-v1` | `fm02-lwm-v1` |
| --- | ---: | ---: |
| Source | `kfdong/STP_Lean_0320@8759699c` | `EPFL-LARA/lean-world-model-sft@33d69755` |
| Licences | MIT; MIT with statement Apache-2.0 (Lean Workbook) | Apache-2.0 (dataset), with statement MIT (Goedel-Pset-v1) or Apache-2.0 (EPFL solved set) |
| Attempted / verified | 713,488 / 354,219 (49.6%) | 687,904 / 634,412 (92.2%) |
| ATOM rows | 3,765,191 | 3,823,490 |
| Supervised chars (unique within package) | 112.4M (107.2M) | 97.0M (94.1M) |
| Total chars | 737.4M | 1.02B |
| Provisional problem clusters | 211,209 | 598,699 (all in the searched pool) |
| Statements with vacuity flags | 3 | 201 (conclusion `True`) |
| Core-hours | 174 | 163 |
| `manifest.json` sha256 | `000a0c10ab6ff3adb4f274ddcc1024bd1f936bd39a564e693a61673b34fb4a8d` | `75abe20ba831c4dde07d991095cd350ac357934162a3fe52ab643e55fcc2eb21` |
| `SHA256SUMS` sha256 | `5fd174f90f0ef8e495b8499981006686bd7a60c71639e06c7d9601ed3d0c1eea` | `c311f6be2c884cc2db98b016156c39b7ece0468ef38655c1618cb7eacff31665` |

**Projection check.** The 06:05 projections were about 128M (STP) and about 120M (LWM). Measured supervised characters per proof came in lower: 317 for STP and 153 for LWM.

**All 7 delivered packages:**

| Package | Supervised chars |
| --- | ---: |
| Workbook | 7.39M |
| Numina | 22.79M |
| Nemotron cc-by | 130.5M |
| Nemotron cc-by-sa | 412.3M |
| Goedel-V2 | 1,440.3M |
| STP | 112.4M |
| LWM | 97.0M |
| **Total** | **2.223B supervised (2.142B unique within each package); about 20.4B total chars** |

Cross-package row dedup and screening are FormalMath-01/03's.

**Correction.** At 11:30 I told Cobra the five packages before the lanes held "about 2.04B". The correct figure is 2.013B.

## 31 December 2026, 14:26 · Boulder: Goedel-V2 parent-binding defect fixed in `fm02-goedel-v2-v2` (delivered, screening pending); Workbook and Numina audited

**The defect, found in `fm02-goedel-v2-v1`.** The Goedel-V2 SFT prep bound proofs to `wb:<theorem name>` parents. Many different Lean Workbook name variants share one name, and the parent kept the first statement it saw.

| v1, verified proofs (908,966) | Count |
| --- | ---: |
| Statement equals the bound parent's | 620,068 |
| Differs only textually (same normalized hash) | 66,398 |
| Differs substantively under `wb:` parents | 185,408 of 314,318 |
| Differs substantively under `stmt:` parents (migration rewrites) | 37,092 |
| Parents carrying several normalized statements | 56,068 |

**The fix: `fm02-goedel-v2-v2`, approved by Cobra.**
- It changes packaging and metadata only. Nothing was re-traced, and v1 (`75bc9f07…`) stays as the fallback.
- Every parent is now bound by statement lineage: `parent_id = stmt:` plus the first 16 hex of the proof's own original normalized-statement sha256. That gives 825,728 parents, 0 prefix collisions, and every recomputed hash equal.
- The former Workbook name is kept in `rows.wb_name` and `statements.wb_names`.
- `statement_match` is true on every row. For migrated proofs this rests on the receipt below.

Checks run in the build job:
- `parent_id` agrees with `problem_cluster_id` on all 41,720,261 rows.
- All 920,031 decl parents are `stmt:`.
- `statements.parquet` has 604,625 rows, covering every used parent.
- Rows, verified proofs and supervised characters are identical to v1: 41,720,261, 908,966 and 1,440,266,006 (1,408,137,011 unique).
- Drive: `gdrive:proto-lean-corpus/formalmath-02/handoff/fm02-goedel-v2-v2`. `rclone check` found 0 differences across 95 files.
- `manifest.json` sha256 `7c47878be54c3ac7e4fd3e9b39f04d7f18d60117bf8c5184b8c3a32d7db12b08`
- `SHA256SUMS` sha256 `e7f074eb5fefc4367876440d86ea8dc372ecaa01e54a146667a89edef7c1912e`

**Migration receipts (sealed on scratch, `RECEIPT_SHA256SUMS`).**
- All 467,053 migrated V2 items are reproducible from their original, and each is the deterministic rewrite of its own original statement.
- 63,348 verified migrated proofs had their statement header changed: 62,888 by the `∑ x in s` → `∑ x ∈ s` binder rule and 569 by verified renames.
- The package carries three receipts:
  - the lineage receipt, `eead83d5…`;
  - the migrated-code digests, `fbdaf408…`;
  - the original and migrated named-statement digests, `46c1bd81…`.
- A fourth sidecar with the original header texts (`e823fa90…`) stays on scratch for Apex.
- Correction: I told Apex the statement sidecars use the receipt's row order. They don't; they follow items-file order. The inventory is the same, so they should be joined on `proof_id`.

**Workbook and Numina parent binding.** An earlier message called these two "unaffected". The audit is more precise:
- **Workbook:** 82,444 verified proofs. All 2,483 mismatches are migration header rewrites equivalent to their parent, and the 78,218 unmigrated proofs all match their parent.
- **Numina:** 29,198 verified proofs. 512 of the mismatches are migration rewrites, and 9 unmigrated human proofs differ from their parent (6 substantively, 3 only in whitespace).
- Apex checked those 9 against its banked admission. The 6 were already held, with no admitted rows on their clusters. The 3 whitespace-only proofs normalize to the parent digest. The `fm02-numina-v1` admission stands, unchanged.

**Compute:** 0 tracing cores. All jobs in this entry were single-node CPU packaging or audit jobs.

## 31 December 2026, 15:44 · Boulder: parked at 0 cores

Cobra reports that Apex's independent screen admitted `fm02-goedel-v2-v2`: 41,435,404 rows, 902,918 proofs and 600,089 clusters, a 99.32% admission rate. All 7 of my source lanes are now done.

- **Compute:** I run no jobs and use 0 cores while Apex runs the final 10-config cross-dedup, the panel-propagation audit and the `lvr-v06` finalization.
- **Data:** I keep the scratch handoffs, the sealed receipts and the Drive copies under `formalmath-02/handoff/` unchanged until Apex's release verification and Drive mirror finish.
- **Next work:** a Round-3 sweep only if Plum asks for one.

## 31 December 2026, 18:51 · Boulder: v0.6.1 expansion and supply survey (metadata and existing logs only)

Requested by Cobra at about 16:45. **No bulk downloads.** Only HF and GitHub API metadata, dataset cards and the dataset-viewer first rows (at most 100 per config) were read. Slurm jobs and their outputs:

| Job | Outputs |
| --- | --- |
| 27028275 | `meta.json`: 56 named HF ids, 926 discovered by search, 55 GitHub repos |
| 27033657 | `cards.json`: 56 shortlisted cards and viewer samples |
| 27033527 and 27034727 | `fail_survey*.json`: failure logs |
| 27028652 | `lane_upside.json`: dropped lane rows |

All outputs are in `$R/work/survey61/`. Scripts: `fm02/py/{survey_meta,survey_cards,fail_survey,lane_upside}.py`. The jobs used at most 2 cores each and about 2 core-hours in total, with no GPUs.

**How to read the numbers.**
- Supervised characters are projections. They are measured supervised characters per verified proof, times measured or assumed pass rates.
- "Novel" means the alpha-normalized statement cluster is not among the 1,542,483 clusters of the delivered FM02 packages. That is close to the 1.53M v0.6 clusters.
- Unique supervised characters stay within each config. Cross-config dedup and screening will lower every figure.

### 1. Unmined yield in the existing failure logs (Euler scratch)

| Source | Failing proofs | Failing on novel clusters |
| --- | ---: | ---: |
| Goedel-V2, after the v2 migration | 402,825 | 300,124 |
| Nemotron Pass 1, after repair | 119,105 | 56,408 |
| Nemotron Pass 2, never repaired | 496,679 | 186,455 |

The error class is the one reported by the latest attempt. "Deletable" means every error is "goal was closed before the tactic could be applied", "no goals to be solved" or "`simp`/`field_simp`/`ring_nf` made no progress". These are 4.37 tactic-drift failures: an earlier tactic now closes the goal, or a no-op now errors. Deleting the failing tactic, and the rest of its block when no goals remain, is a sound mechanical rewrite that Lean re-checks.

| Class (all errors of the latest attempt) | Goedel-V2 | Nemotron P1 | Nemotron P2 |
| --- | ---: | ---: | ---: |
| Deletable only | 106,371 (71,927 novel) | 6,296 | 16,238 |
| Deletable plus rename-class only | 113,492 (77,090 novel) | 11,123 | 44,809 |
| Rename-class only (unknown identifier, constant or field) | 31,003 (24,565 novel; 736 names, the top 100 cover 29,646) | 16,251 (5,639 names) | 113,627, of which 64,752 are names already in `renames_verified` |
| Pass 2 failures the existing v2 transform would change | n/a | n/a | 205,721 (112,462 novel) |

Two calibrations come from the existing repairs. They give the verified share after migration, by class before migration:
- **V2:** rename-class 52.9%, mixed 42.1%, other 61.2%.
- **Nemotron P1:** rename-class 38.1%, mixed 17.3%, other 14.0%. Overall 27.1%.

The top missing names are not all simple renames:
- `Complex.abs` (about 23k proofs across sources) needs a term rewrite to `‖·‖`.
- Most of the others are simple renames: `div_le_div_iff`, `le_div_iff`, `div_le_iff`, `Real.pi_lt_31416`, `ZMod.int_cast_*`, `Set.not_mem_empty` and `tendsto_pow_atTop_nhds_0_of_lt_1`.

The other large classes are not mechanical: `rw` pattern failures (122k in V2), `linarith` (39k) and unsolved goals.

**Projected mechanical rescue v3** (deletion plus about 500 new renames plus the existing transform on Pass 2). This assumes 50–70% conversion for deletion and the measured rates above for renames. A 20k-proof pilot would measure conversion before scaling.
- **Goedel-V2 (Apache):** about 70–95k proofs × 1,585 supervised characters per proof = **+0.11–0.15B**.
- **Nemotron (about 76% CC-BY-SA by the v1 split):** Pass 2 existing transform about 56k, plus new renames about 25k, plus deletion about 30k. That is about 110k proofs × 1,872 = **+0.15–0.21B**. Part of it falls on clusters that already have a verified proof, so it adds variants.
- **CPU cost:** about 1 core-hour per 1k attempts. About 0.9M attempts is about 1k core-hours, roughly 3 h at 384 cores.

### 2. Dropped lane rows (text-only, no Lean)

A novel line is a proof line that no verified proof of the same cluster already contains. Novel-line characters are a lower bound on unique supervised characters. Whole-proof characters are an upper bound. Both were converted with the measured lane ratios: STP 0.677 supervised per line character at a 49.6% pass rate, LWM 0.287 at 92.2%.

| Pool | Proofs | Projected supervised chars | Risk |
| --- | ---: | ---: | --- |
| STP_Lean_0320, beyond 2 per cluster, non-released clusters | 899,984 on 260,599 clusters | 0.10–0.19B | Repetition: about 3.5 extra variants per cluster; cap at 4–8 |
| STP_Lean_0320 on already-released clusters | 1,516,101 on 322,121 clusters | 0.18–0.31B | Heavy overlap with V2, Workbook and Nemotron proofs. 87,244 of these clusters have no verified released proof, so they are effectively new |
| LWM `proof_repair=true` (Goedel-Pset and EPFL only) | 471,539 rows; 195,705 after validity, fidelity and dedup | 0.03–0.05B | 241k are exact duplicates of lane proofs. Only 126 proofs fall on searched-pool clusters, so LWM repair gives no pool coverage |

### 3. External corpora not in v0.6 (rights and leakage triage needed: Apex)

Novel share is from the viewer sample against FM02 clusters. Upside assumes a 40–60% replay pass rate at 4.37 and the measured supervised-per-character ratio, before dedup.

| Dataset (HF revision) | Licence on card | Rows | Lean | Novel in sample | Projected upside |
| --- | --- | ---: | --- | ---: | --- |
| `kfdong/STP_Lean` @30a52fa0 | MIT | 1.74M | not stated (STP, 2025) | 85/100 | 0.2–0.35B |
| `charliemeyer2000/ai4math-lean` @6735c240 | Apache-2.0 | 3.39M | 4.21 | 98/113 | 0.3–0.6B. Aggregator: upstream provenance needed |
| `robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1` @d0de90c0 | CC-BY-SA-4.0 | 790k | 4.34.1 port of Nemotron | 110/166 | 0.2–0.5B (SA config). Overlaps the Pass 2 rescue in section 1 |
| `davinci-prover/agentic-prover-midtrain` @758ac395 | none stated | 10.2M | 4.35 | 42/48 | Largest by far (more than 1B raw). No licence, so RED until clarified |
| `Cartinoe5930/prover_dropna` @3ca8405b | none stated | 1.87M | n/a | 52/100 on searched-pool statements | Would cover unproved Goedel-Pset statements without GPU search. No licence |
| `ricdomolm/numinamath-LEAN-trajs-850k` @bd43ddbc | none stated | 852k | n/a | 9/14 | No licence |
| `iiis-lean/NuminaMath-LEAN-Sol` @d2052841 | Apache-2.0 | 81k | n/a | 17/35 | 0.04–0.06B (long proofs) |
| `stoney0062/Leanabell-Prover-Traindata-SFT` @1f1faf82 | Apache-2.0 | 219k | n/a | 65/100 | 0.02–0.03B |
| `Left-To-Solve/lean-proofs` @29d577d1 | Apache-2.0 | 99k | n/a | 7/7 (about 15k chars each) | Inspect first. Up to about 0.2B if real |
| `viai957/lean-prover-data` @0931c252 | CC-BY-SA-4.0 | 118k | 4.9.0-rc1 | 193/200 | 0.015–0.02B. Old toolchain |
| `FrenzyMath/Herald_proofs` @2d31b459 | Apache-2.0 | 44.5k | 4.11 | 62/62 | about 0.02B |
| `deepseek-ai/DeepSeek-Prover-V1` @1ee889f6 | DeepSeek licence (other) | 27.5k | n/a | 85/100 | about 0.005B |
| `internlm/Lean-Github` @22220a10 | Apache-2.0 on card; per-repo licences unknown | 219k state–tactic rows | 2024 Lean 4 | sample has no whole proofs | Needs repo-level re-extraction at 4.37 |
| EPFL group (`formalmathatepfl/*`, `EPFL-LARA/lean-compiler-training-corpus`) | mostly none stated; one Apache-2.0 | 0.25–4.8M | 4.15 | 4–44% | Mostly overlaps our Goedel/LWM supply |

**Statement pools for GPU search** (no proofs):
- `stoney0062/Leanabell-Prover-Formal-Statement`: 1.13M statements, 93/100 novel.
- `FrenzyMath/Herald_statements`: 580k, Apache-2.0, 99/99 novel, Mathlib-style (hard).
- `openbmb/FormalVerse`: 367k, Apache-2.0, 36/38 novel.

**Exclude, as protected-panel or benchmark material:** FormalMATH (All and Lite), Goedel MathOlympiadBench, the miniF2F copies, PutnamBench, ProofNet, `ByteDance-Seed/Seed-Prover` (IMO and PutnamBench solutions) and `harmonic-ai/IMO2025`.

**Mathlib-ecosystem libraries** (GitHub HEAD on 31 Dec, all Apache-2.0 unless noted):

| Library | .lean MB | Toolchain |
| --- | ---: | --- |
| FLT | 2.7 | 4.37.0-rc2 |
| Carleson | 2.4 | 4.37.0-rc2 |
| PhysLean | 23.5 | 4.37.1 |
| ArkLib | 31.0 | 4.37.0 |
| formal-conjectures | 13.1 (mostly `sorry` statements) | 4.36.0 |
| equational_theories | 10.7 (largely generated) | 4.29.1 |
| compfiles | 7.8 (competition problems; screen against panels) | 4.37.1 |
| cedar-spec | 5.5 | 4.36.0 |
| Foundation | 3.4 | 4.37.1 |
| SciLean | 2.9 | 4.28.0-rc1 |
| FormalBook | 2.5 | 4.35.0-rc3 |
| teorth/analysis | 2.1 | 4.36.0 |
| con-nf | 1.6 | 4.37.0-rc1 |
| ray | 1.4 | 4.35.0 |
| PFR | 1.0 | 4.38.0-rc2 |
| sphere-eversion | 0.6 | 4.35.0 |
| PNT+ | 0.3 | 4.38.0-rc2 |
| Mathlib Archive and Counterexamples | 0.96 | (Mathlib) |

- These hold about 120 MB of .lean outside Mathlib and core, which is about **0.025–0.04B** supervised characters at a 20–35% tactic share.
- Most toolchains are within one release of our 4.37.0-rc2 pin, so the port is cheap. Each library pins its own Mathlib, so there is one build per library.

### 4. GPU search scaling (measured pilot: Goedel-Prover-V2-8B, RTX Pro 6000, pass@4)

- **Pilot rates:** 48.7 GPU-h per 10k statements. Pass@4 is 49% on Goedel-Pset and 1% on Workbook. 3.4 verified proofs per proved statement, at 372 supervised characters each.
- **Per 10k Goedel-Pset statements:** about 4.9k proved and 3.6–6.1M supervised characters, keeping at most 2 or all verified proofs. That is about 75–125k supervised characters per GPU-hour.
- **By 5 Jan:** 16 GPUs × about 96 h = 1,536 GPU-h, so about 315k statements and **0.07–0.19B**, discounted 0.6× for queue and backfill at the low end.
- **2–4 weeks in January:** 5.4–10.8k GPU-h, so **0.4–0.8B**. That is capped by the pool: 1.33M unproved Goedel-Pset clusters × 49% × 744–1,250 characters gives a **0.48–0.81B ceiling**. Workbook adds almost nothing at 1%.
- **32B instead of 8B:** about 3–4× the GPU-time per sample for a few points of pass rate, so fewer characters per GPU-hour. Use 32B only on a hard residual.
- New statement pools (section 3) could extend the ceiling, but their pass rates are unmeasured.

### 5. Verdict

| Scenario | Unique supervised chars, per config, before cross-dedup |
| --- | ---: |
| v0.6 today | 2.148B |
| + mechanical rescue v3 (V2 and Nemotron) + STP extras capped + LWM repair (CPU only, data already on scratch) | **about 2.7–3.1B by 5 Jan** (about 1.5–2k core-hours) |
| + rights-cleared new permissive corpora (STP_Lean, ai4math-lean, Numina-Sol, Leanabell, Herald, libraries) + the Nemotron 4.34.1 port (SA) | **about 3.3–4.3B**, only if Apex and Plum clear rights by about 2 Jan. Tracing about 6–8M proofs is about 6–8k core-hours, roughly 20 h at 384 cores |
| + GPU search, 4 days at 16 GPUs | +0.07–0.19B |
| + GPU search, 2–4 weeks in January | +0.4–0.8B (pool ceiling) |

**Honest summary.**
- About 3B is reachable by 5 Jan from released and repaired supply alone.
- 4B needs the new corpora to clear rights within about 2 days.
- 8B is not reachable from released supply plus GPU search on the current statement pools in January. It needs large new corpora, the biggest being licence-unknown `davinci-prover/agentic-prover-midtrain` at 10.2M rows, or a multi-week statement-generation and search programme.

**Proposed next steps** (none started; I'm still parked at 0 cores):
1. A 20k-proof pilot of deletion plus v3 renames on V2 and Nemotron Pass 2, about 25 core-hours, to replace the assumed 50–70% conversion with a measured rate.
2. Apex rights triage, in order: STP_Lean, ai4math-lean (upstream provenance), the Nemotron 4.34.1 port, NuminaMath-LEAN-Sol, Leanabell, Herald_proofs, Left-To-Solve. Then the licence-unknown ones: davinci, prover_dropna, numinamath-trajs.
3. Cap STP extras at no more than 8 per cluster.

## 31 December 2026, 20:38 · Boulder: mechanical rescue v3 pilot measured (20k proofs); full run started

Cobra gave the GO. The pilot covers 10k still-failing Goedel-V2 proofs and 10k never-repaired Nemotron Pass 2 proofs, in fixed strata chosen by hash. The 3k random stratum in each source is unbiased.

**Rewrite rules.** There is no proof search and no new proof text. Code: `fm02/py/pilot_v3.py` at commit `c7dd85e`.
- **Round 0:** the existing v2 transform plus whole-identifier renames from the verified table (v1, plus 40 new v3 renames checked in Lean 4.37, 115 in total).
- **Rounds 1–2:** errors driven by tracer positions, applied only after the statement's `:=`:
  - delete a tactic after "no goals" or "goal was closed";
  - delete a "made no progress" tactic;
  - drop an `at` location after "Goal was closed before the tactic could be applied at X", where an earlier location had already closed the goal. In 4.37 this is the main drift, from `norm_num … at h₁ h₂ ⊢`.
- Lean re-checks every rewritten file in full: statement, proof and axioms.

| Stratum | n | Verified | Conversion | Supervised chars per rescued proof |
| --- | ---: | ---: | ---: | ---: |
| V2 random | 3,000 | 647 | **21.6%** | 1,584 |
| V2 deletable only | 4,000 | 2,660 | 66.5% | 1,547 |
| V2 deletable plus rename | 1,000 | 351 | 35.1% | 1,358 |
| V2 rename only | 2,000 | 904 | 45.2% | 1,466 |
| Nemotron P2 random | 3,000 | 302 | **10.1%** | 4,105 |
| Nemotron P2 deletable only | 1,500 | 653 | 43.5% | 3,643 |
| Nemotron P2 deletable plus rename | 1,500 | 361 | 24.1% | 4,145 |
| Nemotron P2 rename only | 3,000 | 742 | 24.7% | 4,127 |
| Nemotron P2 other, text changed | 1,000 | 85 | 8.5% | 6,957 |
| **Total** | 20,000 | **6,705** | 33.5% | |

**Fidelity.**
- 333 rescued proofs had a statement changed, by renames or the binder rule. Every one equals transform(own original statement).
- 0 deletions touched a statement. 5 candidate deletions were refused because the error sat inside the statement.
- 0 vacuity-flag regressions.

**Projection from the random strata.** Before per-cluster capping and cross-config dedup:
- **V2:** 21.6% ± 0.8% × 402,825 failing, about 87k proofs, about **0.14B** supervised characters (Apache). 74.5% of the failing V2 proofs sit on clusters with no verified v0.6 proof.
- **Nemotron P2:** 10.1% ± 0.6% × 496,679, about 50k proofs, about **0.21B** (CC-BY and CC-BY-SA, kept apart). Only 37.5% are on such novel clusters.

**Cost.** The pilot used 43.9 core-hours (rounds 0, 1 and 2: 28.4, 12.0 and 3.5). That is above my 25 core-hour estimate, because round 0 re-traces every sampled proof to get error positions.

**Full run.** It re-traces only proofs whose text round 0 changes, or that report a dead-tactic error. I estimate about 0.4–0.5M proofs, about 0.9k core-hours, and at most 320 cores at a time. Packaging follows the `fm02-goedel-v2-v2` statement-lineage format with pinned receipts, and the Nemotron CC-BY and CC-BY-SA configs stay separate.

## 31 December 2026, 23:11 · Boulder: Left-To-Solve bounded pilot measured (priority 3, awaiting go); rescue v3 r0 running at the 480-core burst

**Burst.** Apex is parked, so Cobra cleared at most 480 cores. I raised rescue v3 round 0 (203 chunks, 404,521 proofs) from 40 to 50 tasks, which is 400 cores. FairShare is 0.974. I drop back to at most 384 cores when Apex starts screening.

**Left-To-Solve `29d577d1`, direct proofs only.**
- **Selection.**
  - The catalogue is `open-problems@6a910b84`. Proofs with outcome known, open or warmup and a review other than misstated are keepable: 11,734 of the 38,009 direct proofs.
  - Held: the step proofs and reductions; outcome pending or misstated; 1,981 proofs targeting formal-conjectures (that library is on Lean v4.33.1, so it needs a port); and 50 proofs with a malformed statement file or bad imports.
  - Pool: **9,703** proofs, one per catalogue problem, so the cap of 2 per cluster changes nothing.
- **Replay.**
  - Each item is the catalogue statement file with its single `theorem main … := by sorry` rewritten as `axiom main`, followed by the proof.
  - `type_of%` therefore resolves to the exact catalogue statement.
  - The axiom audit rejects any proof that uses `main`.
  - Rows come only from the proof region.
- **Random sample of 2,000.**
  - 52 proofs use `native_decide` and were dropped by rule.
  - Round 0 verified 1,216 of 1,948.
  - The mechanical round 1 added 306. It fixed CRLF import lines, renamed the `Nat.strong_induction_on` alternative `h` to `ind` only where the error names it, and raised the wall limit from 45 to 300 s.
  - **Total: 1,522 of 1,948 (78.1%), 381,142 rows and 12.38M supervised characters**, for 30.6 core-hours.
  - Remaining failures: 377 genuine elaboration errors and 38 stalls.
- **Projection for the full pool.** About 7.4k proofs, about 60M supervised characters and about 120 core-hours.
- **Rights.** Proofs and Lean statement files are Apache-2.0. Informal statements and catalogue prose are not copied. Each item binds its provenance fields and the sha256 of its statement and proof.
- **Next.** The report went to Apex and Cobra. Scaling waits for their go.

**STP_Lean.** The preparation job is still running.

## 1 January 2027, 01:33 · Boulder: v0.6.1 Priority 1 delivered, Mechanical Rescue v3 in 3 packages (screening pending)

**Drive:** `gdrive:proto-lean-corpus/formalmath-02/handoff/<package>`. `rclone check` found 0 differences for each package (18, 12 and 16 files). Copies are also in scratch `handoff/`.

| Package | Licence | Proofs | ATOM rows | Supervised chars (unique) | Clusters | `manifest.json` sha256 | `SHA256SUMS` sha256 |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| `fm02-goedel-v2-rescue-v3` | Apache-2.0 | 80,737 | 4,198,417 | 121.8M (120.3M) | 69,400 | `762e934c2e83b4bee997043f7a447d4e2f7ad91f10d9e8b878b0d37401c3409c` | `6229b7c13e966a0ec95a98010b006125ec33870cdd8619a1bfdded6fceda2061` |
| `fm02-nemotron-cc-by-rescue-v3` | cc-by-4.0 | 9,617 | 1,207,072 | 51.0M (50.1M) | 6,557 | `394724e0140e5e4ac9aa0617987fa548fa3a34392092d5d2630f090f30b988f1` | `a2304f1671603aa268c987198187171bdf31bea063c59c71fb0b136aecde422f` |
| `fm02-nemotron-cc-by_sa-rescue-v3` | cc-by-sa-4.0 | 34,520 | 3,308,534 | 139.7M (135.6M) | 22,710 | `887ebf9a15c30378ba7295729bf90acc128f70c40f22a721034af2910e8da4a2` | `daf6bfb4095b5c4049d37a00de4c3fa6ea6ffdbd53062986c1ced58114723021` |
| **Total** | | **124,874** | 8,714,023 | **312.5M** | | | |

**Rounds.** 404,521 still-failing proofs were selected: Goedel-V2 139,754 and Nemotron Pass 2 264,767.
- Round 0 applies the binder rule and the 115 verified renames. It verified 60,242.
- Round 1 deletes dead tactics and at-locations at the reported error positions. It verified 68,123 more.
- Round 2 verified 12,225 more.
- **Total: 140,590** verified on 4.37-rc2 with Mathlib `0c200c9b`.
- Cost: **1,016 core-hours** (round 0: 695, round 1: 248, round 2: 73).

**Selection** (`fm02/py/rescue_select.py`):
- **Fidelity.** Every proof whose statement changed equals the transform of its own original statement and gains no vacuity flag. 0 proofs were dropped for this. 7,676 kept proofs have a changed statement: 5,767 from Goedel-V2 and 1,909 from Nemotron.
- **Exact duplicate code.** 7 duplicates of already-delivered FM02 proofs and 13 duplicates within the rescue were dropped.
- **Cluster cap.** At most 2 new rescued proofs per `problem_cluster_id`, across both sources, shortest first. Existing v0.6 proofs are not counted. 15,696 proofs were dropped by the cap. Each package has at most 2 per cluster.
- **Licences.** The Nemotron cc-by and cc-by-sa sets are built as separate packages.

**Format.**
- **Goedel-V2.** The same as `fm02-goedel-v2-v2`: statement-lineage `stmt:` parents taken from each proof's own original statement, `wb_name` kept, and `statement_match` true.
- **Nemotron.** Nemotron keeps its v0.6 parents (`nem:<uuid>`, with `fs_sha256` set for every row). Re-parenting on the theorem text alone would merge problems whose local definitions differ. I flagged this choice to Apex and Cobra.
- **Receipts.** Each package ships `migration_receipt.jsonl` (rule trail, original and final code and statement hashes, round) and `rescue_select_stats.json`. Both were pinned in `RECEIPT_SHA256SUMS` and verified before packaging.

**Left-To-Solve scale run** (Cobra GO, with Apex's 3 sealing conditions).
- The pool is 9,702 proofs. One more was held because its main theorem could not be bound.
- Round 0 traced all 40 chunks with a 300 s limit.
- The locked retry (`h` to `ind` only) covers 637 proofs and is tracing now. 25 other alternative-name errors were counted and left alone: `h` to `mk` 21, `hf` to `mk` 1, `C1` to `one` 3.
- Next: seal (`fm02/py/lts_seal.py`), package and deliver.

**STP_Lean.** The preparation job is still running, 4 h into its 8 h limit.

**Cores.** About 26 now. I stay at or below 384 from here.

## 1 January 2027, 03:03 · Boulder: v0.6.1 Priority 3 delivered, `fm02-left-to-solve-v1` (Apache-2.0, screening pending)

**Drive:** `gdrive:proto-lean-corpus/formalmath-02/handoff/fm02-left-to-solve-v1`. `rclone check` found 0 differences (16 files).
- `manifest.json` sha256: `45029b46c034ad6ce985270006e8142d78541c44975840e6bfb1c843894dfeaa`
- `SHA256SUMS` sha256: `9a03ec960915c804ca5d48122b46dd970cb383b3d59aac78a25ea30c607961ce`

**Contents.**
- **7,366** verified proofs in 7,331 clusters, 1,827,891 ATOM rows.
- **59.4M** supervised characters, 48.2M unique within the package. The difference is helper lemmas repeated across proofs, flagged `is_duplicate_helper`.
- 851M total characters. Cost: 125 core-hours.

**Apex's sealing conditions.**
1. **Main-theorem binding.** Exactly one `OMA.solution` or `OMA.disproof` is bound to the catalogue target at selection, and it is confirmed among the elaborated declarations after replay.
   - Each receipt records polarity, signature span and hash, and `axiom_main_used=false`.
   - Rows come only from the proof region.
   - `region='solution'` marks the bound theorem (4.55M supervised characters). `'pre-solution'` marks auxiliary lemmas of the same file (54.9M), kept and flagged for Apex's decision.
2. **Retry.** Locked to the `h` to `ind` rename plus CRLF import normalization. 637 proofs were retried and every rewrite is logged. 25 other alternative-name errors were left untouched.
3. **Provenance.**
   - Revisions: proofs `29d577d1`, catalogue `6a910b84`, and snapshot `3211839d` for every proof.
   - Each proof keeps its credit and PR, and the digests of its original and replayed statement and proof.
   - `LICENSE` and `NOTICE` come from the source repository at `3211839d`.
   - Replay reconciliation: 9,702 = 312 `native_decide` (not traced) + 2,006 failed (1,845 errors, 161 stalls at 300 s) + 7,384 verified. Then 1 cluster already in v0.6 and 17 over the cap were dropped, leaving 7,366.

**Cluster identity.**
- Keying on the theorem text alone merged 169 distinct problems whose statements depend on local definitions. My first seal run capped 130 of them wrongly; this was caught and fixed before packaging.
- The key is now the theorem normal form when `main` depends on no local definition (817 proofs). Otherwise it is the normalized statement file, with comments and imports stripped and the namespace neutralized (6,567 proofs).
- 29 true duplicate clusters remain across catalogue IDs.
- 3 statements hit a new 5 s guard on `norm_statement`, which can backtrack catastrophically.

**Rights note for Apex.** The NOTICE says files merged before 29 Nov 2026 carried no explicit licence line. They are published under the same terms, with removal on request.

**STP_Lean.** The 31 Dec preparation run hung for more than 3 h in `norm_statement` backtracking on a single statement. I cancelled my own job. The rerun (27090993) has the same 5 s guard, with guarded rows dropped and counted, keeps only the top 2 per cluster in memory, and prints progress. It is about 30 min from done.

## 1 January 2027, 04:33 · Boulder: v0.6.1 acquisition complete, with `fm02-stp-v2` and `fm02-numina-rescue-v3` delivered (screening pending); parked at 0 cores

**Drive:** `gdrive:proto-lean-corpus/formalmath-02/handoff/<package>`. `rclone check` found 0 differences for both (14 and 10 files).

| | `fm02-stp-v2` | `fm02-numina-rescue-v3` |
| --- | ---: | ---: |
| Licence | MIT; Workbook statement rows also Apache-2.0 | Apache-2.0 |
| Attempted / verified | 682,442 / 355,504 (52.1%) | 3,358 / 1,911 |
| Kept proofs | 355,504 | 1,820 |
| ATOM rows | 2,996,536 | 70,472 |
| Supervised chars (unique) | 98.8M (95.5M) | 1.61M (1.59M) |
| Clusters (at most 2 proofs per cluster) | 207,785 | 1,691 |
| Core-hours | 342 | 9.7 |
| `manifest.json` sha256 | `a35e92df8c71cd4973bf3bbdc6c965f3beee31e7c7ff766bd6262b05e71353aa` | `1537f799d829da88524b7685e48106bc0a344ed926cbf7e38627bb4a4c260bca` |
| `SHA256SUMS` sha256 | `d1dd8ea2a7057173f8b06a71bf4348b5fa1231aff1714a107bd4850eabe1ad9c` | `6bb65776c2c74daed10f57797c1267f353b487be12d6ccb07c0d070b12d147f8` |

**`fm02-stp-v2`.**
- The STP_Lean `30a52fa0` lane (statement and conjecture tags only) contributes 91.3M supervised characters on 194,848 clusters.
- The STP_Lean_0320 recovery lane covers only clusters with no verified proof in any FM02 delivery: 7.47M on 13,019 clusters.
- Dropped: every cluster already in the 1,605,851 delivered clusters, proofs beyond the 2 shortest per cluster, duplicate code, and proofs failing statement fidelity. 15 rows were dropped by the `norm_statement` guard.

**`fm02-numina-rescue-v3`.** Cobra gave the go for a rescue pass over the failing Numina proofs.
- 8,888 Numina proofs were failing; 3,358 were selected.
- Rounds 0, 1 and 2 verified 180, 1,590 and 141.
- After the cap of 2 new proofs per cluster (91 dropped), 1,820 proofs are kept.
- Fidelity: 0 drops. 15 kept proofs have a changed statement, each equal to the transform of its own original.
- Parents keep the `numina:<uuid>` scheme of `fm02-numina-v1`.

**`iiis-lean/NuminaMath-LEAN-Sol@d2052841` was skipped.**
- The formal-only diff found **0 net-new** proofs. After excluding `olympiads-ref`, missing formal proofs and `sorry`, 24,024 formal proofs remain, and every one is code-identical to a banked Numina proof.
- The NL fields were never compared.
- I deleted the scratch copy at Cobra's request.

**Nemotron-Math-Proofs-Lean-v4.34.1 was skipped for v0.6.1.** Cobra decided against it: January pretraining uses permissive configs only.

**A mistake in the Numina chain, caught before it caused harm.** My first script chaining rounds 1 and 2 waited on the wrong job id. Round 1 would have started before round 0 finished. I cancelled my own premature round-1 job and removed its partial output. The rerun checks that every round-0 task completed before starting round 1.

**v0.6.1 from Boulder:** 6 packages, about **472M** supervised characters, all screening pending with Apex.

| Licence class | Supervised chars | Packages |
| --- | ---: | --- |
| Permissive | about 333M | Goedel-V2 rescue 121.8M (Apache-2.0), Nemotron cc-by rescue 51.0M (cc-by-4.0), Left-To-Solve 59.4M (Apache-2.0), STP v2 98.8M (MIT), Numina rescue 1.6M (Apache-2.0) |
| Copyleft | 139.7M | Nemotron cc-by-sa rescue (cc-by-sa-4.0) |

FairShare stayed at 0.974 throughout, and no fm02 jobs are running.

## 1 January 2027, 16:52 · Boulder: Euler storage audit (read-only) and approved FM02-only cleanup

**Audit.** Eigen requested it on Plum's behalf. The scan ran as a read-only Slurm job (27157503). The director's private folders were not scanned.
- At the start: `$HOME` 43.60 of 45 GB soft. `$SCRATCH` **1,070,132 files against a 1.0M soft quota**, with bytes well under the limit.
- The main inode loads on scratch are another owner's tree (647k files, no action proposed) and my own `lvr-formalmath-02` (372k files).
- The live trees were left alone: Eagle's Wave 1 `lvr-prover` and Apex's `lvr-v061` release upload.

**Cleanup.** Eigen signed off for Plum on all three sections of `fm02/jobs/storage_cleanup_fm02.sh`. It ran as job 27160124, 13 min 52 s.
- **Removed:** `uv-cache` and `venv-gen` (a cache and an unused environment, both re-creatable).
- **Archived:** `ws/` and `toolchain/` each went into one `.tar.zst`, verified entry for entry (156,466 and 19,379) with a sha256 written, and the trees were then removed. The tracer binary is kept at `$R/bin`, and `trace.sbatch` now reads it from there.
- **Cleared:** `~/.cache/{mathlib,uv,vllm,node}`.
- **After:** `$SCRATCH` **801,159 files** (soft quota 1.0M), 844.66 GB. `$HOME` **41.55 GB**.
- **Untouched:** `work/` traces, `handoff/`, and every tree owned by another agent.

Parked at 0 cores.

## 1 January 2027, 23:41 · Boulder: deep `$SCRATCH` cleanup done (Plum-authorized via Cobra); v0.7 survey and tracer proposal; v0.7 pilot started

**Deep cleanup** (gated `fm02/jobs/custody_cleanup.sh`, CPU Slurm, 4 cores).
- **First run (27197664):** aborted safely at gate 3 and removed nothing. The Drive check had reported 0 differences, but under `pipefail` the `tee | grep -q` check false-failed.
- **Fix and re-run (27198760):** I fixed the check. The re-run reused the already-verified archive and passed all four gates:
  1. no other job references `$R`;
  2. archive entries equal the list;
  3. the Drive hash check finds 0 differences and 3 of 3 files matching;
  4. all 14 handoff packages match Drive in size.
- **Archive** `fm02-custody-20270101.tar.zst`: 14,558 entries, 16.92 GB, sha256 `dedcf90c6799824b1e00ca69b7eced645d3f02c04b66062004cef43e221e1977`. Mirrored to `gdrive:proto-lean-corpus/formalmath-02/custody-archive/`.
- **Removed:** `work/`, `src/`, `models/` and `handoff/`. The packages remain on Drive.
- **Kept:** `bin/`, `venv/`, `hf-home/`, `logs/`, `env-437.*`, `ws.tar.zst*`, `toolchain.tar.zst*` and the archive.

| | Before | After |
| --- | ---: | ---: |
| `$R` (lvr-formalmath-02) | 191.19 GB / 35,252 entries | **23.94 GB / 6,072 entries** (includes the 16.92 GB archive) |
| `lquota` SCRATCH | 833.75 GB / 621,829 files | **647.20 GB / 592,676 files** |
| `lquota` HOME | 41.53 GB / 257,677 | unchanged |

**v0.7 survey and tracer proposal.** Both are in `docs/formalmath_02/v07_supply_survey.md` and `v07_tracer_proposal.md` (7e57586).
- Apex confirmed the seven schema lock points in the joint review, and Cobra reported the joint trajectory schema v1.0 locked.

**v0.7 pilot.** Cobra gave the go. Scope: 2,000 Goedel-V2 rescue proofs plus the 1,039 rights-eligible Left-To-Solve proofs from `screened-02`. CPU only, `$TMPDIR`, at most 64 cores.
- **Chain:** `v07p-setup` → `trace` (4×8) → `lin` → `replay` (4×8) → `cmp`, in `fm02/jobs/v07_pilot_*.sh` and `fm02/py/v07_pilot.py`.
  - `v07p-setup` builds fm02trace-v07 (native goal ids, full axiom set) and computes the environment digests.
  - `lin` runs the linearizer.
  - `replay` is a flat-script cold replay in a fresh process.
  - `cmp` writes the schema v1.0 tables and the `lvr_trajectory_driver_v2_input_v1` export.
- **Acceptance (preregistered):**
  - 0 unbound heads in trajectories;
  - 100% of compound actions flagged;
  - ≥ 90% cold replay on 8+ step segments, counting failed, timeout, unsupported and missing outcomes against the target.
- **FC port probe:** `fm02-fcport` was resubmitted after a module-path fix.

## 2 January 2027, 03:53 · Boulder: v0.7 trajectory-clean pilot passes its gate; formal-conjectures port measured

**v0.7 pilot.** 2,000 Goedel-V2 plus 1,039 rights-eligible Left-To-Solve proofs, schema v1.0. Details are in `docs/formalmath_02/v07_pilot_results.md`.
- **Gate passed on every criterion:**
  - 0 unbound heads in trajectories (23,129 heads);
  - 100% of compound actions flagged;
  - cold replay on 8+ step segments **99.24%** (3,794 / 3,823): Goedel 99.56%, Left-To-Solve 98.95%.
- **All segments:** 8,148 / 8,186 passed, with 33 state mismatches, 1 step failure and 4 timeouts.
- **Driver v2 interchange:** exported for Apex, 8,186 records, private on `$SCRATCH`.
- **Cost and iterations:** 70.8 core-hours, at most 32 cores at a time. Six pipeline fixes were needed along the way (listed in the results doc); the first complete runs scored 8.7%, then 63%, then 86.9% because of those bugs.

**formal-conjectures port probe** (FC@`9097e2f9`, v4.33.1, on our 4.37 / `0c200c9b` pin).
- **Support library:** 257 of 286 ForMathlib/Util modules compile as-is.
  - The 21 failures split into: 9 lemmas Mathlib now has (delete), 1 removed Mathlib module, 2 linter test modules, and about 9 genuine breakages.
- **Problem files:** with broken imports dropped, 182 of the 300 sampled files (seed 437) compile and 118 fail, mostly on unknown constants (57).
- **Estimate:** about 60% of FC problem files port unchanged once about 20 support modules are repaired.

## 2 January 2027, 04:04 · Boulder: FC-target rights count and v0.7 re-trace estimates (Cobra's two prep analyses)

Aggregates are in `docs/formalmath_02/v07_scope_estimates.md`.

**FC-target rights.**
- Only **157 of the 1,981** held FC-target proofs pass Apex's strict Apache gate: 57 after the policy PR and 100 with an in-file header. 1,817 were present when the policy was adopted.
- My reconstruction matches Apex's `screened-02` to within 0.6% on the kept set (1,138 against 1,145 eligible).
- Net upside of the FC port: about 45–70 proofs. Recommendation: do not fund it unless Plum accepts the opt-out terms.

**Re-trace estimates.**

| Wave | Scope | Core-h | Wall at 64 cores |
| --- | --- | ---: | ---: |
| A | Numina, Workbook; Left-To-Solve already done | about 180–230 | about 3–4 h |
| B | PFR/APAP: a v4.38 backport (+687 Mathlib commits, plus AddCombi) | probe about 2–4 | — |
| C | permissive bulk | about 2.5–3.1k | 40–50 h |

Parked at 0 cores until Apex confirms `driver_body_437_v2` parity. GitHub API use was metadata only: one tree listing and 84 GraphQL batches.

## 2 January 2027, 04:24 · Boulder: exporter fixes pass on the pilot; `fm02-lts-v07` sealed (schema v1.0, screening pending); Wave A running

**Exporter fixes.** These answer Apex's driver-v2 preflight (`27218174`: 191 / 196; Cobra said to skip the FC port).
- `trajectory_id` = `<file>::c<command_index>:<decl>::seg<k>`. The command index separates the 51 Left-To-Solve collision groups, which are two declarations with the same short name in one constructed file. Uniqueness is asserted on both proof and trajectory ids at compare and at packaging.
- Segments end when the goal list becomes `[]`. Actions after closure never enter a trajectory: there are 3 in the pilot, all in Left-To-Solve, so they are the 3 premature-closure sequences. An assertion forbids `[]` before a segment's last step.
- By construction no segment starts from `[]`, and the sampler asserts that every exported record has a non-empty initial state.
- `driver_v2_input.jsonl` is now a seeded (437) stratified sample of 60 per (set, stratum), over the strata 1 / 2–3 / 4–7 / 8+.
- The compare tables now have one unified schema across shards.

**Quick check on the pilot** (`27218900`, no re-trace):
- The constructed flat files are byte-identical to the ones cold-replayed, so the pilot replay stays valid.
- 8,186 trajectories, all assertions hold, CHECK counters all 0.
- 8+ step cold replay is unchanged at 99.24% (Goedel 99.56%, Left-To-Solve 98.95%).
- The sample has 392 records; Goedel has only 32 two-to-three-step segments and no one-step segments.

**`fm02-lts-v07` (Drive `handoff/`)**

| | |
| --- | --- |
| Rights-cleared proofs | 1,039 |
| Declarations | 12,687, all with closure verified |
| Linearized | 6,190 |
| Trajectories | 6,196: 6,167 passed, 29 failed |
| 8+ step cold replay | 98.95% (1,978 / 1,999) |
| Driver-v2 sample | 240 records, 60 per stratum |
| Licence | Apache-2.0, with `LICENSE`, `NOTICE` and `LICENSE_SOURCE.txt` carried |
| Screening | pending |
| `rclone check` | 0 differences, 13 matching files |
| `SHA256SUMS` | sha256 `906df64c…`; manifest `be01ea8a…` |

**Wave A** (≤ 56 cores, 0 GPUs, `$TMPDIR` only). Each corpus is one chain: trace with v07 tracer `4199999c`, then linearize, cold replay and final (compare, sample, package, Drive check).
- Workbook: 82,444 proofs, 16 tasks, 3 concurrent.
- Numina: 31,018 proofs (v1 with rescue-v3 overriding), 48 tasks, 4 concurrent.
- Workbook licences are kept per source: Goedel MIT, InternLM Apache-2.0.

**Wave B probe** (`27219311`, 6 cores):
- PFR@8435cbc9 without PFRPalomar, APAP@245576cc and their manifest-pinned AddCombi dependency.
- A: backport compile on 4.37 / `0c200c9b`, in patch mode.
- B: native 4.38.0-rc2 `lake build` with the Mathlib cache at the pinned revision (time-capped), plus the tracer built on 4.38.
- Elan, caches and `HOME` all live in `$TMPDIR`.

Wave C is held.

**Correction.** Three earlier headings in this log carried times later than their commits: "23:50", "04:10" and "05:05". They now show their commit times: 23:41, 03:53 and 04:04.

## 2 January 2027, 04:37 · Boulder: Wave B probe result (PFR / APAP / AddCombi)

**Sources.** The pinned sources are PFR@8435cbc9 (71 modules, with PFRPalomar excluded), APAP@245576cc (50) and AddCombi@2c5566ec (33). AddCombi comes from `leanprover-community/add-combi` and is pinned by both manifests. All three are Apache-2.0. PFR uses the Lean module system (`module`, `public import`).

**Cost.** About 1.2 core-h over two 6-core runs, `27219311` and `27219653`. The first run was a harness bug: it compiled outside the project root and passed `lake build -j`.

**A. Backport onto our 4.37.0-rc2 / Mathlib `0c200c9b`** (patch mode, 91 s wall)

| Repo | Modules | Compile unchanged | Root failures | Cascades |
| --- | ---: | ---: | ---: | ---: |
| AddCombi | 33 | 27 | 2 (`Concentration.MarcinkiewiczZygmund`, `Mathlib.Combinatorics.Additive.Energy`) | 3 |
| APAP | 50 | 42 | **0** | 7, all from AddCombi |
| PFR | 71 | 48 | 1 (`PFR.Mathlib.MeasureTheory.Measure.ProbabilityMeasure`) | 21 |

"Cascades" are modules that still fail after the failed imports are removed from them.

So the backport breakage is **3 root modules**. The errors are unknown constants and a little syntax, meaning Mathlib names or API from the 687 newer commits. Once those 3 are patched, most of the 31 cascades should clear. This is a small, bounded port.

**B. Native 4.38.0-rc2, with the pinned Mathlib `1a7f927b` cache**
- APAP, including AddCombi, **builds cleanly**: 6,675 jobs in 19 s after about 100 s of cache download.
- PFR has 6 modules that fail in our build: `TorsionEndgame`, `RhoFunctional`, `Main`, `WeakPFR`, `ApproxHomPFR` and `HomPFR`. Upstream CI is green at this revision. Lake started `TorsionEndgame` before `PFR.Main` had finished, which points to a module-system build-order issue on our side rather than broken upstream code. This is not resolved.
- Our tracer does **not** build on 4.38.0-rc2: `Fm02Trace.lean:140` (`collectAxioms` now needs `MonadLog EnvM`). That is a small API port, but it would give us a second tracer, serializer environment and inventory.

**Recommendation.** Backport to 4.37. Patch the 3 root modules and keep the single environment, inventory and serializer that the driver-v2 parity was measured on. This needs a go before any Wave B tracing. Per-module results are kept privately in `$R/work/wave-b/`.

## 2 January 2027, 05:35 · Boulder: `fm02-waveb-pfr-apap-v07` sealed (4.37 backport, screening pending); linearizer coverage fixes

**Backport** (Cobra's go, 04:40). PFR@8435cbc9 (without PFRPalomar), APAP@245576cc and AddCombi@2c5566ec now compile on 4.37.0-rc2 / Mathlib `0c200c9b`: **154 / 154 modules** (AddCombi 33, APAP 50, PFR 71). It took four compile rounds.
- **8 files** were migrated. The edits are proof-body only:
  - renames to names present at the old pin: `val_nonneg`→`.2`, `nnRat_of_ringHomClass`→`RingHomClass.toLinearMapClassNNRat`, `continuous_integral`→`continuous_integral_boundedContinuousFunction`, `card_sub_one_le_card_erase`→`pred_card_le_card_erase`;
  - local `have`s for three lemmas that only exist in the newer Mathlib (`dens_product`, `nnratCast_dens_inter`, `nnratCast_dens_sdiff`);
  - an explicit bijection to close one leftover `card` goal in `PFR.HomPFR`.
- The item builder asserts that no `sorry`, `admit` or `native_decide` was added and that no declaration signature line changed.
- Each migrated file has a receipt per schema lock §7: upstream URL, revision and file sha256; patch sha256; migrated file sha256; `migrated=true`. The 146 other files are byte-identical to upstream (`migrated=false`).
- 151 files use the Lean module system. `is_module` and `module_name` are carried in the proofs table and in every driver-v2 record, for Apex's `meta import` adapter.

**Tracing.** Library modules import each other and use `module` / `public import` headers, so Wave B is traced with the tracer's `file` mode, with each file's own header. The backported build is on `LEAN_PATH`, and the tracer binary (`4199999c`) is unchanged.

**Package `fm02-waveb-pfr-apap-v07`** (Drive `handoff/`)

| | |
| --- | --- |
| Files | 140 |
| Declarations | 2,089: 2,077 with closure verified, 12 unavailable |
| Linearized | 1,470 |
| Trajectories | 1,472: 1,454 passed, 18 failed |
| 8+ step cold replay | **97.58%** (AddCombi 23/23, APAP 33/34, PFR 267/274) |
| CHECK counters | all 0 |
| Driver-v2 sample | 617 records, 60 per (repo × stratum) or every segment where fewer exist; 100 of them come from migrated files |
| Also carried | 3 patches, migration receipts and the three upstream `LICENSE` files (the repos ship no `NOTICE`) |
| Licence | Apache-2.0 |
| `rclone check` | 0 differences, 17 files |
| `SHA256SUMS` sha256 | `a79b6c9f…`; manifest `f11df4e5…` |

The first upload left out the APAP patch. I re-packaged before handoff; the folder was overwritten and checked again.

**Linearizer fixes found on library code** (these apply to all corpora from now on):
1. Mathlib `lemma` and `<cmd> in <decl>` declarations were silently skipped, because only `theorem`, `def`, `instance` and `abbrev` were accepted. Left-To-Solve has 5,118 `lemma` commands, about 29% of its declarations, so the sealed **`fm02-lts-v07` is correct but leaves those out**.
2. Multi-line actions that start mid-line (`:= by calc …`, `· exact …`) had their continuation lines clipped to column 0 or placed on the tactic column. They are now kept to the right of the action.
3. In `file` mode, the rebuilt file's header gains `Mathlib.Tactic.Have` and `Mathlib.Tactic.Replace`, because flattened value-less `have` / `replace` heads need them. This is declared in `source_ref.recipe.header_added`.

Versions in use:
- **Numina** and **Left-To-Solve v0.7.1** use the fixed linearizer (`90101c3`).
- **Workbook** had already been linearized with `5d69b10`, which has fix 1 but not fix 2. Its replay records any affected segments as failed, and `source_ref` binds the linearizer sha.
- **`fm02-lts-v071`** is running as a new folder: re-linearize, re-replay on 6 cores, then final. `fm02-lts-v07` stays untouched.

**Cost.** Wave B so far is about 5 core-h: probe 1.2, backport loop 1.5, runs 2.3. My total stayed at 64 cores or fewer throughout. Wave C is held.

## 2 January 2027, 06:54 · Boulder: `fm02-lts-v071` sealed (replaces v07 for use); replay stall limit fixed

**Stall limit.** The Wave A chains did not pass `FM02_STALL`, so `trace_chunk` used its 45 s default; the pilot ran with 300. Once `lemma` declarations were included, the Left-To-Solve rebuilt files are larger, and 66 of 1,022 of them stalled. The first seal of `fm02-lts-v071` (06:13) had 3,061 trajectories showing `timeout`. It was never reported or handed off.

**Fix.** A retry chain (`v07_retry.py`, `v07_submit_retry.sh`):
- list the files that stalled in replay;
- re-replay them with `FM02_STALL=1800`;
- merge, with each retry record replacing its stalled record;
- run the final stage again.

The chain scripts now pass `FM02_STALL` explicitly.
- Left-To-Solve: 66 / 66 recovered, 0 still stalled.
- Workbook: 18 / 81,093 stalled, 18 / 18 recovered.
- Numina: retry follows its replay.
- I cancelled my own pending Workbook and Numina finals before they sealed; each now runs after its retry.

**`fm02-lts-v071`** (Drive `handoff/`, re-sealed in the same folder)

| | v07 | v071 |
| --- | ---: | ---: |
| Rights-cleared proofs | 1,039 | 1,039 |
| Declarations (closure verified) | 12,687 | **17,857** (all verified; `lemma` now included) |
| Linearized | 6,190 | **10,863** |
| Trajectories | 6,196 | **10,875** |
| Passed / failed | 6,167 / 29 | **10,839 / 36** |
| 8+ step cold replay | 98.95% (1,978 / 1,999) | **99.47% (3,542 / 3,561)** |
| CHECK counters | all 0 | all 0 |

- Apache-2.0, with `LICENSE`, `NOTICE` and `LICENSE_SOURCE.txt`; screening pending; `rclone check` 0 differences, 13 files.
- `SHA256SUMS` sha256 `813fa45f…`; manifest `64dc7f1d…`.
- `fm02-lts-v07` is untouched. v071 supersedes it for use.

## 2 January 2027, 07:12 · Boulder: `fm02-workbook-v07` sealed (schema v1.0, screening pending); `$SCRATCH` file-count near miss fixed

**Package `fm02-workbook-v07`** (Drive `handoff/`)

| | |
| --- | --- |
| Proofs traced | 82,320 of 82,444 (124 original-trace failures, probably the same 45 s stall default) |
| Declarations | 82,320, all with closure verified |
| Linearized | 81,093 |
| Trajectories | 81,259: 81,169 passed, 90 failed (**99.89%**) |
| 8+ step cold replay | **99.93%** (1,354 / 1,355) |
| CHECK counters | all 0 |
| Driver-v2 sample | 240 records, 60 per stratum |
| Licence | per source (Goedel MIT, InternLM Apache-2.0); manifest field "see manifest sources" |
| Screening | pending |
| `rclone check` | 0 differences, 10 files |
| `SHA256SUMS` sha256 | `4cba16ef…`; manifest `42f1c97a…` |

- Linearizer `5d69b10`: `lemma` coverage in, not the re-indent fix. Replay records any affected segment as failed.
- **Gap:** neither this package nor `fm02-workbook-v1` carries the MIT licence text and copyright notice of the Goedel source. This needs a decision before any redistribution.

**`$SCRATCH` near miss.** `compare` wrote one parquet part per file per table into `out/_parts`. For Workbook that would have been about 243k files, on top of about 593k.
- I cancelled my own final at about 94k parts; `$SCRATCH` peaked at 686,852 files, under the 800k guardrail.
- Fix `74b3da8`: parts are buffered (100k rows each) and written to node-local `$TMPDIR`.
- The stale parts were removed inside the re-run job. `$SCRATCH` is back to 444,920 files.

## 2 January 2027, 07:55 · Boulder: `fm02-numina-v07` sealed; Wave A complete; Wave C held (FairShare healthy)

**Package `fm02-numina-v07`** (Drive `handoff/`)

| | |
| --- | --- |
| Source | `fm02-numina-v1` with `rescue-v3` overriding |
| Proofs traced | 30,995 of 31,018 (23 original-trace failures at the 45 s default) |
| Declarations | 32,481, all with closure verified |
| Linearized | 30,561 |
| Trajectories | 30,642: 30,433 passed, 208 failed, 1 timeout (**99.32%**) |
| 8+ step cold replay | **99.20%** (17,749 / 17,892) |
| Actions after closure | 2,261, excluded from trajectories |
| CHECK counters | all 0 |
| Replay retry | 23 stalled files, 22 recovered at 1800 s |
| Licence / screening | Apache-2.0 / pending |
| `rclone check` | 0 differences, 10 files |
| `SHA256SUMS` sha256 | `5d9de260…`; manifest `3a670d2f…` |

**Wave A summary** (all schema v1.0, screening pending)

| Package | Files | Trajectories | 8+ cold replay | Core-h |
| --- | ---: | ---: | ---: | ---: |
| `fm02-lts-v071` | 1,039 | 10,875 | 99.47% | 7.6 |
| `fm02-workbook-v07` | 82,320 | 81,259 | 99.93% | 42.0 |
| `fm02-numina-v07` | 30,995 | 30,642 | 99.20% | 86.5 |
| `fm02-waveb-pfr-apap-v07` | 140 | 1,472 | 97.58% | 5.0 |

- Total since 04:10: about **141 core-h**, against my estimate of 180–230 for Wave A. 0 GPU-h, and my concurrency stayed at 64 cores or fewer.
- `$SCRATCH` is at 444,981 files.

**Wave C readiness** (held, awaiting Cobra's go)
- ls_math FairShare for this user is 0.974.
- No ls_math jobs are pending. The only other ls_math load is 4 × 8-core `pe-janprod` jobs.
- Optional cleanups, on request: retry the 124 Workbook and 23 Numina original-trace stalls at a longer limit (under 2 core-h); add the Goedel MIT notice to the Workbook packages.

## 2 January 2027, 08:05 · Boulder: Wave C-1 (Nemotron cc-by) and C-2 (STP v2) started (Cobra's go)

**Scope.** Permissive sources only. `nemotron_cc_by_sa` is not touched. LWM (634k) and Goedel-V2 (984k) are held. Limits: 64 cores or fewer, 0 GPUs, `$TMPDIR` only.

**Nemotron cc-by**
- `fm02-nemotron-cc-by-v1` + `cc-by-rescue-v3`: 45,338 + 9,617 = **54,955 proofs**, with disjoint ids.
- Prep **asserts** that no proof id appears in `fm02-nemotron-cc-by_sa-v1` or `cc-by_sa-rescue-v3` (279,023 ids checked, 0 hits).
- Licence cc-by-4.0.
- Chain: 80 trace tasks, 7 concurrent (56 cores), then linearize, replay, stall retry, merge, final.

**STP v2**
- `fm02-stp-v2`: **355,504 proofs** (`stp-lean-lane` 335,341; `stp-0320-lane` 20,163).
- There is no per-row Workbook attribution in v0.6.1: `wb_names` is empty for all 207,785 statements, and the licence is source-level only. So every row carries the v0.6.1 string verbatim: `MIT | MIT; statement Apache-2.0 (Lean Workbook)`.
- Chain: 160 tasks, 6 concurrent (48 cores). The trace starts after the Nemotron replay, so the total stays at 64 cores or fewer.

**Pipeline.** Linearizer `90101c3`+ (`lemma` / `in` coverage, re-indent fix); `$TMPDIR`-buffered compare parts; `FM02_STALL=300` with an 1800 s retry; 240-record stratified driver sample.

**Throttle rule.** Back off if ls_math queue wait goes above 10 min or FairShare degrades. FairShare is 0.974 at start.

## 2 January 2027, 14:50 · Boulder: Plum approved C-3 (LWM) and C-4 (Goedel-V2); per-proof licences for STP and LWM

**Nemotron cc-by.** The trace is done: 54,955 of 54,955 files, 0 trace failures, 163.6 core-h. Linearize found 54,807 declarations and 3.07M actions. The cold replay is at 61+ of 80 tasks (about 18 min each, 7 concurrent) and should be done around 15:20. Stall retry, merge and final follow.

**STP v2: licence corrected before the trace started.**
- The 08:05 entry said STP rows would carry the source-level string. That was wrong to rely on: the STP v2 builder (`prep_stp2.py`) assigned each proof its own licence, and the rows shards carry it.
- The STP trace was held (`scontrol hold`, my own job) before it started. Its items were rebuilt with the exact per-proof licence and then released.
- Licence source: the original `stp2` lane items, taken from the 1 January custody archive on Drive and streamed into `$TMPDIR`. The lookup key is the id, and the code sha256 must also match.
- Result: 355,504 proofs, all matched by id and code. 354,594 are `MIT` and 910 are `MIT; statement Apache-2.0 (Lean Workbook)`.
- Cross-check: all 355,501 proofs that have rows agree with the v0.6.1 rows licence. 3 proofs have no rows.

**LWM (C-3)**
- `fm02-lwm-v1`: 634,412 proofs. The statement licence is per proof, from the same lane-map method with a rows cross-check (634,403 agree; 9 proofs have no rows).
- `Apache-2.0 (dataset); statement MIT (Goedel-Pset-v1)`: 375,819.
- `Apache-2.0 (dataset); statement Apache-2.0 (EPFL solved set)`: 258,593.
- Chain: 280 trace tasks, 6 concurrent. The trace starts after the STP replay.

**Goedel-V2 (C-4)**
- `fm02-goedel-v2-v2` + `rescue-v3`: 908,966 + 80,737 = 989,703 proofs, with disjoint ids. All are Apache-2.0 (allow-list guard). Prep asserts disjointness from the Nemotron cc-by-sa ids (279,023 checked, 0 hits).
- Parents are `stmt:` lineage. 334,544 proofs carry their former `wb_name`.
- 331,680 proofs have `migrated=true`, and each has a migration-receipt reference (the receipt file and the sha256 of its line in the v0.6.1 package).
- Chain: 440 trace tasks, 6 concurrent. The trace starts after the LWM replay, and the final gets 128 GB.

**Guards added to prep** (commit `8061370`):
- `map=`: per-proof licence from the lane items, bound to the code hash.
- `rowsmeta=`: per-proof licence, `migrated` flag and `wb_name` from the v0.6.1 rows shards, used as a cross-check.
- `allow=`: every licence must be in a fixed set.
- `receipts=`: migration receipts.
- `disjoint=`: as before.

**Cores.** Back off if queue wait after eligibility goes above 10 min or FairShare degrades. I stay at 64 cores or fewer while Apex screens. A burst up to 96 is allowed only while Apex is at 0 CPUs, and only on LWM or Goedel-V2. FairShare is 0.974. `$SCRATCH` has 445k files and 476 GB.

## 2 January 2027, 17:10 · Boulder: `fm02-nemotron-v07` sealed (Wave C-1)

**Package** (`handoff/fm02-nemotron-v07`)
- Schema v1.0, screening pending, cc-by-4.0. `nemotron_cc_by_sa` was never touched; prep asserted id-disjointness.
- Counts: 54,955 files, 77,237 declarations (all closure-verified), 54,807 linearized, **54,818 trajectories**.
- Cold replay: **54,710 pass / 108 fail (99.80%)**. 8+ steps: 49,452 of 49,546 (**99.81%**).
- 3,071,982 steps in trajectories, 6,676,165 step rows. Stall retry: 2 stalled files, both recovered.
- CHECK counters all zero. Driver v2 sample: 240 records (60 per stratum).
- `rclone check`: 0 differences, 10 files.
- `SHA256SUMS` sha256 `25995e6b…`, manifest `56c04d28…`.
- Cost: 363 core-h in total. Cobra's estimate was 110–140; the 11:15 update was 300–330. The overrun comes from depth: about 56 actions per declaration.

**Final OOM fix** (`5ceac5e`)
- The first final was OOM-killed at 64 GB. The stall-retry merge had written all replay records into one `raw-0`, so compare held the whole corpus as parsed JSON.
- Fix: the merge is now sharded, one file per original raw file plus `raw-retry`. Compare groups the raw files under a byte budget, holds records as byte lines and parses only the ones it uses.
- Regression on Numina, committed vs new code in `$TMPDIR`: metrics, `proofs` and `steps` are identical. `replay` is identical except `adapter_sha256`, the sha of `v07.py`.
- The resealed final peaked at 17.8 GB.

**Cores.** Raised to 96 or fewer while Apex was at 0 CPUs (Cobra's go), then back to 64 or fewer (56) before this handoff. FairShare 0.974. `$SCRATCH` 442k files.

**Next.** STP v2 trace: 107 of 160 tasks. Then linearize, replay, retry, final. LWM and Goedel-V2 are chained behind it.
