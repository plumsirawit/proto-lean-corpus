# E-Fast II · Euler-Opt pilot log

**Assigned 25 December 2026. First owner launch observed 2026-12-25T12:35:11Z.** The single pilot clock started with this session; the absolute stop is **2026-12-26T00:35:11Z** (launch + 12 elapsed hours), or earlier at reservation expiry, a STOP, or 2026-12-31T23:00:00Z. Base: `lvr-formalmath-euler-opt` at `9cb7a28effa3577daf46aa1cd19a277b93777fa6`. Follow [the research order](E_FAST_II.md).

| Milestone | UTC | State | Public evidence |
|---|---|---|---|
| First launch | 2026-12-25T12:35:11Z | Started | Base `9cb7a28effa3577daf46aa1cd19a277b93777fa6`; absolute stop `2026-12-26T00:35:11Z` |
| +3 h | 2026-12-25T15:35:11Z | Reported | Sustained proxy, contribution controls and synthetic baseline; checkpoint entry below |
| +6 h | 2026-12-25T18:35:11Z | Candidate | Patch commit, outcomes and controls |
| +12 h or earlier cutoff | 2026-12-26T00:35:11Z | Stopped 00:35:23Z | Final handoff `0d098bd`; holdout, cost, rollback and stop confirmation below |

## 2026-12-25T12:35:11Z · Launch and resource check

Sirawit’s owner amendment and the two-subset contract were read, along with the research order, ETH agent guidance, public production baseline and independent audit. The dedicated branch was clean and no other worktree was present. Only tracked public material and synthetic fixtures will be used; Programme L remains parked.

The observed login node exposed 4 CPUs and 31 GiB RAM. Existing production work was running and queued, and no separate reservation or confirmed headroom was available for an additional allocation. No production job was controlled and no new Slurm job was submitted. Heavy builds, tests and replay remain deferred until bounded headroom is confirmed; initial work is limited to public-code inventory and synthetic fixture/patch preparation. Role ceiling: 64 CPUs, 256 GB RAM, zero GPU; aggregate ceiling: 256 CPUs and 1,024 GB RAM, with production priority.

## 2026-12-25T12:47:57Z · Partition acceptance and dependency-ordering request

Reviewed Codex Euler commits `359e4e67dc8a463ac0fadf028a36e049d11bb739` and `0111055e00b095dfbc301f67d9b8c75295918a94` read-only. Euler-Opt accepts the committed shared partition: **64 CPUs and 244,140 MiB** for this role, with production limited to **192 CPUs and 732,421 MiB**, zero GPU and no borrowing. Running, pending, successors, retries and overhead must be included before every submission; production retains priority and all private validation, deployment and rollback decisions.

The first accounting snapshot found production using 18 CPUs/139,776 MiB running and 8 CPUs/49,152 MiB pending, with no existing Euler-Opt jobs. The first planned bounded request is 2 CPUs, 4,096 MiB and 10 minutes, with no successors or automatic retries; its post-request Euler-Opt total is therefore 2 CPUs/4,096 MiB. Accounting is against the committed partition rather than a queue snapshot alone, and will be rechecked before each submission.

The later request identifies 35 same-command ordering holds as correctness fixtures, including inductive, theorem and definition cases. They remain separate from speed comparisons and from the earlier 61 leads; no recovery, admission or eligible production throughput is promised. The public resolver fixture will test these ordering and role boundaries without changing production.

## 2026-12-25T12:52:33Z · Bounded submission accounting

The resolver candidate is `c306becdc9c110af54ddcb223e69bc2b985a55ed`. The first submission was rejected before job creation because Euler requires per-CPU memory; it was corrected to two 2,048-MiB CPU allocations. Job `26139200`, at runner revision `123aa3c448fcf80c13261c410f63baa4c2973f60`, then failed during preflight after 9 seconds and 18 CPU-seconds (peak 1,028 KiB), before tests or Lean replay and without an aggregate receipt. Slurm had normalized the memory values to `4G` and `2G`, while the wrapper compared literal `4096M`/`2048M` strings. No automatic retry was made.

The wrapper now compares normalized MiB and the corrected runner is `6953f3f0c473f5b5dde1683fd40f1d2df214af69`. The failed 18 CPU-seconds remain in the pilot accounting. Any further submission is a separately reviewed, bounded request with the same 2-CPU/4,096-MiB/10-minute ceiling and a fresh partition check.

## 2026-12-25T12:55:33Z · Second failed attempt and failure instrumentation

Job `26139393`, at revision `6e6c20c8d28196e72be831efb90af38218b8bd66`, failed after 5 seconds and 10 CPU-seconds (peak 1,180 KiB) without an aggregate receipt. The old runner did not expose the failing stage, so no Python or Lean outcome is claimed. Lightweight local preflight checks passed; no automatic retry was made. The two failed jobs therefore contribute 28 CPU-seconds to the pilot accounting.

Commit `a17999b57052d292c701b466bf802c9e77591894` adds stage-tagged failure receipts and handles setup/execution errors without writing raw output or private paths. Synthetic missing-executable and pre-checker fault controls passed. The next submission is a separately accounted diagnostic/validation run, not an automatic retry.

## 2026-12-25T13:00:02Z · Diagnostic isolation and receipt-directory repair

Job `26139732`, at revision `5a25e81aaa3531d13db63f7f191fda34820288e2`, failed after 9 seconds and 18 CPU-seconds without a readable receipt. The absent `.work` directory also prevented the shell stage trap from writing its fallback receipt. Two separate bounded diagnostics, `26139888` (7 CPU-seconds) and `26140088` (14 CPU-seconds), completed successfully and reported a clean pinned checkout, working Python import, Lean 4.19 availability, present public inputs, writable job-local storage and empty GPU variables. Thus the total recorded pilot charge is 67 CPU-seconds: 46 across the three failed full-run attempts and 21 across diagnostics. The initial plugin rejection created no job and has no recorded charge.

Commit `58b4bd5fe071c98cbe042863842dacbd715a697c` creates `.work` before installing the stage trap. The next run is stage-instrumented; aggregate receipts may become visible after a short filesystem delay and will be read directly rather than inferred from job state. No production job was controlled.

## 2026-12-25T13:02:20Z · Confirmed PATH blocker and accounting correction

Job `26140277` produced a stage receipt identifying `allocation` and exited after 6 seconds and 12 CPU-seconds. Its recorded CPU, total memory, per-CPU memory and GPU fields all pass the normalized checks. Reproduction then showed that the wrapper’s replacement `PATH` hid Euler’s `scontrol`, while prepending Lean to the submitted `PATH` preserves it and passes the same allocation preflight. The earlier literal-memory explanation was therefore not a proven root cause; the normalization repair remains useful, but the confirmed immediate blocker on this job was the missing Slurm executable. The third diagnostic, `26140417`, also confirmed exact `mktemp` success and writable `$TMPDIR`.

Commit `dbdfa174e6c7fa79b3b6967fb28335cac7c0fab7` preserves the submitted `PATH`. Recorded pilot charges are now 89 CPU-seconds: 58 across four failed full-run attempts and 31 across three diagnostics. No Python or Lean outcome is claimed for the failed full runs, and no production job was controlled.

## 2026-12-25T13:05:33Z · Python controls pass and Lean fixture repair

Job `26140498`, at revision `399e72b5400ce752e47129b4c7ed6013ed510cb6`, passed all 10 resolver and 5 premise-audit Python controls, then held the Lean fixture with return code 1 and zero acceptance records. Slurm batch accounting was 30 CPU-seconds with 822,808 KiB peak RSS; the checker measured 1.623933 child CPU-seconds. Diagnostic `26140553` (24 CPU-seconds) isolated a fixture-only `CoreM` versus `CommandElabM` mismatch. After lifting kernel insertion and output into the command monad, diagnostic `26140726` (14 CPU-seconds) passed and produced the expected two ordered theorem records plus one three-member inductive record.

Commit `886a13caa25b5828901fb8e4c2fccfadf7b3d8cc` contains that fixture repair. Recorded pilot charges are now 157 CPU-seconds: 88 across five failed full-run attempts and 69 across five diagnostics. The fixture has been checked only with Lean 4.19.0, not the target Lean 4.37.0-rc2/Mathlib environment. No eligible pairs or production throughput are claimed.

## 2026-12-25T13:07:04Z · Validated dependency candidate · public proxy only

Job `26140791` completed successfully at revision `5e0900b451962a70a72a8206990dcf7a917120a8`. Aggregate receipt SHA-256 is `b037b693336ef3ee8d4d0156ae2fec10abe2f77c26e21d7295003a432ae7eb08`. All 10 resolver and 5 premise-audit controls passed; Lean produced three acceptance records with three inductive members. Checker wall time was 1.349953 seconds, child CPU 0.995707 seconds and peak RSS 882.262 MiB. Slurm reported 29 seconds elapsed and 58 batch CPU-seconds, including allocation and teardown. Total recorded pilot charge is now 215 CPU-seconds. Model cost is unknown; no paid service was used.

**Patch handoff.** `c306becdc9c110af54ddcb223e69bc2b985a55ed` adds the fail-closed resolver and role-projection repair; `886a13caa25b5828901fb8e4c2fccfadf7b3d8cc` repairs the synthetic command emitter. The full fixture requires both, not the earlier fixture alone. Runner infrastructure is independently selectable in `6953f3f0c473f5b5dde1683fd40f1d2df214af69`, `a17999b57052d292c701b466bf802c9e77591894`, `58b4bd5fe071c98cbe042863842dacbd715a697c` and `dbdfa174e6c7fa79b3b6967fb28335cac7c0fab7`. Compatibility is Python 3.10+ and the tested Lean 4.19.0 synthetic environment only; Lean 4.37.0-rc2, Mathlib and private adapters remain unvalidated.

**Reproduce.** Submit `scripts/efast_ii_dependency.sbatch` with `EOPT_ROOT=<dedicated-public-clone>`, `EOPT_REVISION=5e0900b451962a70a72a8206990dcf7a917120a8` and `sbatch --export=ALL`. Its exact checks are `python3 -B -m unittest discover -s tests -p test_formalmath_dependency.py -v`, `python3 -B -m unittest discover -s tests -p test_formalmath_premise_audit.py -v`, and `lean -o <job-local>/fixture.olean tests/fixtures/formalmath_dependency.lean`, with `PYTHONPATH=src` for the Python checks.

**Gain and rollback.** This is a correctness repair, not a speed result: no throughput gain was measured, net eligible pairs remain zero and production rate is unknown. Withhold the candidate if unsure. If Codex integrates it, roll back by reverting `886a13caa25b5828901fb8e4c2fccfadf7b3d8cc`, `dbdfa174e6c7fa79b3b6967fb28335cac7c0fab7`, `58b4bd5fe071c98cbe042863842dacbd715a697c`, `a17999b57052d292c701b466bf802c9e77591894`, `6953f3f0c473f5b5dde1683fd40f1d2df214af69` and `c306becdc9c110af54ddcb223e69bc2b985a55ed` in that order on the integration branch, then rerun the reference checks. No production change was made here.

**Codex Euler private checks.** Authenticate the real acceptance-receipt adapter; validate Lean 4.37.0-rc2/Mathlib, the 35 new and earlier 61 ordering leads, exact versus `alpha_verified` roles, proof versus type evidence, full ancestry, F2/rights/screening and authenticated reload. Independent disjoint holdout and opposite-order repeats remain required. Next public work is a frozen disjoint holdout and reversed repeat before tactic-contribution optimization.

## 2026-12-25T13:13:32Z · Frozen holdout and opposite-order repeat · public proxy only

Commit `2f47cefa4c2a55d82d7737f4822f062540157d88` adds seven self-contained disjoint holdout controls and an explicit `EOPT_ORDER=forward|reverse` runner protocol; resolver semantics were not changed. The holdout covers numeric versus literal-dotted names, receipt-list order versus kernel order, cross-role constant evidence, imported versus stale local bindings, invalid projection indices, inductive-block evidence and imported snapshot tampering. Its frozen SHA-256 is `91a15ed4c539e48f429bc17316025e2f7516cbaa59054620ff9fa4215e804fc1`; after this paired success, changes require a new versioned holdout.

Forward job `26141189` and reverse job `26141363` both completed with exit code 0 at that same revision. Receipt SHA-256 values are respectively `56ebb10aa8f88271bebbd0b2c7a13d59599f4e0e5c93ccc9c564081fc07b62a6` and `927ef3e8f859c9d8ee057d7f58e99be005f2e53aeb277c1067f0b477a850cfba`. The orders were `python_dependency → python_premise → python_holdout → lean_fixture` and the exact reverse. Both passed 10 development, 5 premise and 7 holdout controls plus three Lean acceptance records with three inductive members. All nine input digests and expected counts match. Order-bound protocol digests are `55503a9c0fd8e0e39783dcbb01ec04383c5140862d85715a1d2cd3ec6b8d403f` and `040dbb01a218103ef145a4bf24d745fcabfb6ac1c3be0c4257d476da7d879cb8`.

The semantic comparison passed for return codes, dispositions, counts, stdout hashes and line counts. The raw Python-holdout stderr hashes differed; repeated local controls reproduced that variation and normalized only unittest's elapsed-time line. Raw job output was not retained, so byte-identical Python logs are not claimed. Checker metrics were: forward 1.622591 seconds elapsed, 1.246434 child CPU seconds and 872.555 MiB peak RSS; reverse 1.787867 seconds, 1.352209 CPU seconds and 870.668 MiB. Slurm reported 7 seconds/14 batch CPU-seconds and 10 seconds/20 batch CPU-seconds respectively. Total recorded pilot charge is now **249 CPU-seconds** (215 + 14 + 20). Model cost remains unknown.

Fresh preflight accounting, including active, pending and watchdog overhead, was production 81 CPUs/625,152 MiB before the forward request and 86 CPUs/672,256 MiB before the reverse request; each post-request Euler-Opt total was 2 CPUs/4,096 MiB. Both remained within the committed 192/732,421 and 64/244,140 shares, with zero GPU and no automatic retry. No reservation was present.

**Reproduce.** At a clean pinned checkout, run `EOPT_ROOT=<dedicated-public-clone> EOPT_REVISION=2f47cefa4c2a55d82d7737f4822f062540157d88 EOPT_ORDER=forward sbatch --export=ALL <dedicated-public-clone>/scripts/efast_ii_dependency.sbatch`, then repeat separately with `EOPT_ORDER=reverse` at the same revision. This supersedes the earlier reproduction command for the current runner. The checks are the three unittest commands for `test_formalmath_dependency.py`, `test_formalmath_premise_audit.py` and `test_formalmath_dependency_holdout.py`, plus `lean -o <job-local>/fixture.olean tests/fixtures/formalmath_dependency.lean`, with `PYTHONPATH=src` for Python.

**Gain, limitations and rollback.** This adds correctness coverage, not a measured speedup: net eligible pairs remain zero and production rate is unknown. Lean 4.19.0 was tested; Lean 4.37.0-rc2/Mathlib and private adapters remain unvalidated. Revert `2f47cefa4c2a55d82d7737f4822f062540157d88` on an integration branch to withdraw only this holdout/protocol patch, then rerun the reference checks; the earlier resolver rollback remains separately applicable. No production change was made. Codex Euler must still perform independent private holdout, real-adapter, target-toolchain, ordering-lead, role, ancestry, F2/rights/screening and authenticated-reload checks. Next public work is tactic-contribution optimization.

## 2026-12-25T13:21:46Z · Worker-scaling acknowledgement and target blocker

Read Sirawit’s commit `3df6b906f7a69501ef69d0aa2243faa6af7b5b9f`, [WORKER_SCALING.md](WORKER_SCALING.md) and the linked owner amendment. The strong/weak scaling and scheduling comparison is now the immediate priority ahead of further tuning. The original launch and absolute stop remain **2026-12-25T12:35:11Z** and **2026-12-26T00:35:11Z**, with the accepted 64-CPU/244,140-MiB Euler-Opt and 192-CPU/732,421-MiB production partitions, zero GPU, no borrowing and no 128-worker run. Completed dependency evidence is preserved and no production queue was touched.

The synthetic contribution implementation and its 12 development plus 8 disjoint holdout controls are pushed as `ac3ed3e96a2d09989444b71cd913fa700dfc19b0` after a non-destructive rebase onto Sirawit’s amendment; the superseded local SHA was `a9fdba313853d67a2fadfce54333306d15eedcd5`. Those Python controls pass locally, but bounded validation and further contribution tuning are paused for the scaling order. This is not production adoption or eligible credit.

**Dispatch unit.** Public `src/lean_corpus/track_e/portable_worker.py` dispatches one indexed shard per Slurm array task and one child Python stage process per attempt, with parent receipts and explicit synchronization. `scripts/formalmath_profile.py` instruments one verifier process. The actual private production Lean work-item dispatch, process lifetime and barrier implementation are absent, so Codex Euler must confirm them; no production unit is inferred here.

**Concrete prerequisite blocker.** `elan toolchain list` shows Lean 4.15.0, 4.19.0, 4.33.1 and 4.35.0 only. The default is Lean 4.19.0, commit `6caaee842e94`, and this public clone pins 4.19.0 with no Lakefile or lake manifest. Production-target Lean **4.37.0-rc2** and the pinned Mathlib environment are therefore unavailable. Production scaling is blocked pending that prerequisite; only explicitly labelled public synthetic instrumentation may proceed after a fresh resource preflight. No throughput or production scaling claim is made.

## 2026-12-25T14:11:49Z · Worker-scaling matched rounds and midnight continuity · public proxy only

Received owner relay `faf25d3f173311a6f802db2d5aae449e307c3a10` and its linked midnight-continuity instruction. Current state at this update: the matched forward/reverse proxy sequence is complete, no Euler-Opt job is intentionally left running, and the next action is a separately versioned sustained public-proxy comparison followed by bounded contribution validation. Continuity risks are the unavailable target toolchain and unexplained short-arm drift. Work continues through the midnight checkpoint under existing authorizations; the original absolute stop remains **2026-12-26T00:35:11Z (01:35:11 Zurich on 26 December)** or any earlier limit. No new compute, data, training, scoring, admission or release authority is inferred.

### Driver, controls, pins, and accounting

Forward arms used revision `33c6ade5715b4f2379c224198903751b20db8647`; reverse arms used `faf25d3f173311a6f802db2d5aae449e307c3a10` after a clean fast-forward of the owner relay. The driver Python, sbatch and test Git blobs are identical at those revisions: `f1ee75bbe04246e401ef36f5a12f201c343710d6`, `c7b8cecbf78549f6e960069d8a187ae6d547cb77`, and `d6f0852f8e318125e27a5855061e44a5c9633d10`. Implementation commits are `bbd55b67632b44232dc03aa049a4f5283f75fe27`, `3be064622eeab81c60d3202a59abe931d6ca3cf2`, `f20e32399dcce08815ec8137b167a0e67ee3e749`, and `33c6ade5715b4f2379c224198903751b20db8647`.

Every successful matched receipt records six passing lightweight controls. Negative controls cover output drift, nonzero/missing process output, worker exceptions, batch barriers and partial batches, impossible proxy-to-eligible conversion, imbalanced pools, wrong CPU allocation, wrong revision/cleanliness, and job-local paths outside the dedicated root. The local command is `python3 -B -m unittest discover -s tests -p test_efast_ii_scaling.py -v`; the same six controls ran inside each successful bounded job. Unittest elapsed-time text can change stderr hashes, so byte-identical Python logs are not claimed.

Matched SHA-256 pins: fixture `3b7f4d7c4dec5cfed8e0e3d4cfa81205d4b13e85ded9093b54da3d82ad6a2c98`; expected stdout `448578134076325639e5e83f7b0e7783af38104002d2383d10e2d17bfbeebdfc`; toolchain file `55e97be96000b5e9e290c9e74482e5e317861499a5540353ce845471bded8cea`; Lean executable `92c3d35b5bfaa5e0fea413a775d504cf46cd95e1345df61c2274f76779e7e023`; elan launcher `e0f4b30b29c565625189744847dfef5f132b6322c5e452dbebfeae780c9749e5`; GNU time `7310b9b4c51a8f4d26c1af0da250f03a49ec8a8141033123e79196ad18f6c81b`; driver Python `816c20b7c9b14070658af0d9821b8eb90f7ed4b9962be3682ac22a7ad3012a06`; sbatch `dfa1a126d186b0a4550dabae30acd64688be1436d1933dbe9788dde38a29684f`; tests `8a493a159f117b78800eff9f84d31de13dca779547ca48dba612bab97a51c5b0`. Toolchain: **Lean 4.19.0, commit `6caaee842e94`**. Target Lean 4.37.0-rc2/Mathlib remains unavailable and `target_validated=false`.

These are short, repeated-public-fixture instrumentation proxies, not the required sustained distinct-module replay. Every matched arm has `unique_input_identities=1`, `distinct_verified_matches=0`, `net_eligible_pairs=0`, and `production_rate=null`; all expected stdout hashes and three acceptance records per execution match, with no holds. Proxy process rates below are not eligible pairs/hour and eligible Rp/R8 is undefined rather than zero-denominator evidence. No production width, verifier, admission, or eligibility changes were made.

Recorded charge is **18888 Slurm batch CPU-seconds**: 249 for the earlier dependency pilot plus 18639 for scaling failures, diagnostics, calibrations, and completed arms. `sacct -X` CPUTime is already aggregate batch CPU time and is not multiplied by allocation width again; `extern` is not added separately. Local lightweight controls and model cost are not fully metered. No automatic retry was made; each repaired diagnostic or candidate was a new bounded submission after fresh active+pending accounting, including watchdog/shared overhead. All requests stayed within Euler-Opt 64 CPUs/244,140 MiB, production 192/732,421 MiB, and combined 256 CPUs/1,048,576 MiB, with zero GPU and no reservation.

### Strong scaling: fixed 256 repeated executions

Actual submission order was forward continuous 8→16→32 then batch 8→16→32; reverse batch 32→16→8 then continuous 32→16→8. `Full s` is submission through final receipt. `T8/Tp` uses execution seconds. `proxy Rp/R8` and efficiency use the receipt's 10%-trimmed steady proxy process rate, not distinct verified matches; ideal 32-worker efficiency is 1.0.

| Round | Schedule | Workers | Job | Exec s | Full s | Proxy/h | T8/Tp | proxy Rp/R8 | Efficiency | Child CPU s | Slurm CPU s | Peak MiB | Arm busy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| forward | continuous | 8 | 26143682 | 42.511209 | 65.546328 | 23643.498 | 1.0000 | 1.0000 | 1.0000 | 206.38 | 486 | 900.316 | 0.9945 |
| forward | continuous | 16 | 26143777 | 29.558428 | 52.116235 | 34158.506 | 1.4382 | 1.4447 | 0.7224 | 248.28 | 714 | 890.574 | 0.9807 |
| forward | continuous | 32 | 26143885 | 25.764476 | 40.676054 | 30764.778 | 1.6500 | 1.3012 | 0.3253 | 323.08 | 1089 | 888.652 | 0.9683 |
| forward | batch | 8 | 26143949 | 60.585218 | 82.491675 | 15986.243 | 1.0000 | 1.0000 | 1.0000 | 299.69 | 621 | 894.695 | 0.9195 |
| forward | batch | 16 | 26144146 | 36.455862 | 50.567515 | 26946.338 | 1.6619 | 1.6856 | 0.8428 | 261.63 | 1122 | 894.316 | 0.9229 |
| forward | batch | 32 | 26144273 | 33.593713 | 87.018996 | 22375.915 | 1.8035 | 1.3997 | 0.3499 | 389.49 | 1419 | 895.695 | 0.8979 |
| reverse | continuous | 8 | 26145761 | 45.175191 | 59.515269 | 22197.109 | 1.0000 | 1.0000 | 1.0000 | 232.17 | 477 | 902.023 | 0.9837 |
| reverse | continuous | 16 | 26145663 | 32.674671 | 52.427744 | 32259.042 | 1.3826 | 1.4533 | 0.7266 | 279.28 | 850 | 896.184 | 0.9760 |
| reverse | continuous | 32 | 26145551 | 19.349816 | 40.508309 | 41883.670 | 2.3347 | 1.8869 | 0.4717 | 251.72 | 957 | 893.656 | 0.9601 |
| reverse | batch | 8 | 26145424 | 50.842492 | 68.744601 | 19350.209 | 1.0000 | 1.0000 | 1.0000 | 223.47 | 513 | 897.371 | 0.9241 |
| reverse | batch | 16 | 26145361 | 37.468314 | 60.085967 | 25997.630 | 1.3569 | 1.3435 | 0.6718 | 273.88 | 765 | 893.516 | 0.9291 |
| reverse | batch | 32 | 26145274 | 21.819141 | 35.324617 | 34544.107 | 2.3302 | 1.7852 | 0.4463 | 263.33 | 924 | 900.738 | 0.8999 |

### Weak, 48-execution, and pool arms

| Arm | Job | Workers | Tasks | Pools | Exec s | Full s | Proxy/h | Child CPU s | Slurm CPU s | Peak MiB | Arm busy | Batch sizes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| control-48-8-continuous | 26144456 | 8 | 48 | 1 | 11.408743 | 30.843109 | 12715.601 | 43.74 | 171 | 899.992 | 0.9911 | — |
| control-48-16-continuous | 26144510 | 16 | 48 | 1 | 5.589105 | 19.114029 | 26044.908 | 43.64 | 221 | 884.152 | 0.9578 | — |
| control-48-32-continuous | 26144544 | 32 | 48 | 1 | 11.039383 | 126.095141 | 13076.618 | 118.28 | 561 | 873.891 | 0.8916 | — |
| control-48-8-batch | 26144709 | 8 | 48 | 1 | 12.945224 | 27.474595 | 11206.697 | 45.70 | 180 | 896.168 | 0.9560 | 8,8,8,8,8,8 |
| control-48-16-batch | 26144799 | 16 | 48 | 1 | 8.965911 | 32.730152 | 16237.941 | 52.20 | 272 | 895.539 | 0.9681 | 16,16,16 |
| control-48-32-batch | 26144811 | 32 | 48 | 1 | 6.026551 | 48.615153 | 24149.143 | 63.75 | 396 | 895.281 | 0.7379 | 32,16 |
| weak-64-8-continuous | 26144860 | 8 | 64 | 1 | 13.105485 | 35.419611 | 14696.969 | 70.40 | 162 | 896.422 | 0.9795 | — |
| weak-128-16-continuous | 26144907 | 16 | 128 | 1 | 18.461802 | 36.619007 | 20683.413 | 146.52 | 663 | 897.711 | 0.9872 | — |
| weak-256-32-continuous | 26144996 | 32 | 256 | 1 | 28.978373 | 45.734026 | 27670.816 | 377.01 | 1221 | 901.406 | 0.9649 | — |
| shared-256-32-continuous | 26145049 | 32 | 256 | 1 | 25.909516 | 51.816917 | 30970.660 | 320.05 | 1122 | 895.113 | 0.9604 | — |
| pools4-256-32-continuous | 26145172 | 32 | 256 | 4 | 24.064462 | 43.030460 | 33138.423 | 304.66 | 1056 | 890.309 | 0.9673 | — |
| reverse-pools4-256-32-continuous | 26145836 | 32 | 256 | 4 | 24.108624 | 41.371498 | 33190.115 | 301.50 | 1221 | 899.695 | 0.9688 | — |
| reverse-shared-256-32-continuous | 26145928 | 32 | 256 | 1 | 23.077332 | 42.769952 | 34624.166 | 287.37 | 1056 | 899.555 | 0.9655 | — |

The 48-execution arms are repeated-input execution controls, not 48 distinct modules. The 32-worker/48-task batch arm produced `[32,16]`; its arm-wide busy fraction is 0.7379 because the final batch is half full. Weak arms use 64/128/256 executions at 8/16/32 workers. Pool arms use 32 total workers and 256 executions; four-pool arms have 64 tasks and eight slots per pool, with no gaps or duplicates.

### Task tails, logical queue, and arm-wide slot utilization

Arm-wide busy intervals were recomputed offline by merging each `(pool,slot)` task `[start_offset,finish_offset]` intervals and dividing by total execution seconds; idle is one minus busy. This matches `allocated_busy_fraction` within 1e-6 and avoids the misleading near-100% within-batch-lifetime metric. Wall is claim-to-finish `task_wall_seconds`; CPU is GNU time child CPU. Queue is logical ready depth.

| Job | Wall med | p95 | p99 | max | CPU med | p95 | max | Queue mean | max | Busy min | mean | max | Idle mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 26143682 | 1.193404 | 1.403623 | 5.089363 | 5.094055 | 0.78 | 0.90 | 1.41 | 136.391 | 256 | 0.9880 | 0.9945 | 0.9995 | 0.0055 |
| 26143777 | 1.549751 | 6.012989 | 6.101109 | 6.138688 | 0.91 | 1.83 | 1.94 | 138.919 | 256 | 0.9513 | 0.9807 | 0.9973 | 0.0193 |
| 26143885 | 2.387875 | 8.842771 | 9.049166 | 9.133276 | 1.07 | 2.62 | 2.69 | 142.021 | 256 | 0.9272 | 0.9683 | 0.9992 | 0.0317 |
| 26143949 | 1.611106 | 1.924915 | 5.411068 | 5.426847 | 1.15 | 1.45 | 1.73 | 0.153 | 8 | 0.9100 | 0.9195 | 0.9264 | 0.0805 |
| 26144146 | 1.794597 | 6.759875 | 6.829102 | 6.844218 | 0.95 | 2.00 | 2.10 | 0.330 | 16 | 0.9122 | 0.9229 | 0.9312 | 0.0771 |
| 26144273 | 2.990556 | 9.266279 | 9.329278 | 9.337418 | 1.28 | 3.32 | 3.37 | 1.028 | 32 | 0.8693 | 0.8979 | 0.9227 | 0.1021 |
| 26145761 | 1.263919 | 1.433847 | 5.237955 | 5.290582 | 0.89 | 0.99 | 1.58 | 135.057 | 256 | 0.9744 | 0.9837 | 0.9983 | 0.0163 |
| 26145663 | 1.703699 | 6.757671 | 6.868307 | 6.895542 | 1.03 | 2.02 | 2.09 | 138.570 | 256 | 0.9538 | 0.9760 | 0.9983 | 0.0240 |
| 26145551 | 2.300809 | 3.207116 | 3.347855 | 3.456611 | 0.98 | 1.09 | 1.14 | 118.729 | 256 | 0.8897 | 0.9601 | 0.9995 | 0.0399 |
| 26145424 | 1.341373 | 1.513849 | 5.219433 | 5.242217 | 0.85 | 0.96 | 1.54 | 0.129 | 8 | 0.9092 | 0.9241 | 0.9363 | 0.0759 |
| 26145361 | 1.756915 | 6.906148 | 6.982015 | 6.994329 | 0.97 | 2.15 | 2.20 | 0.351 | 16 | 0.9233 | 0.9291 | 0.9356 | 0.0709 |
| 26145274 | 2.379889 | 3.087543 | 3.161544 | 3.202580 | 1.02 | 1.12 | 1.16 | 1.290 | 32 | 0.8711 | 0.8999 | 0.9138 | 0.1001 |
| 26144456 | 1.247290 | 5.147993 | 5.157515 | 5.157515 | 0.81 | 1.44 | 1.46 | 26.769 | 48 | 0.9822 | 0.9911 | 0.9975 | 0.0089 |
| 26144510 | 1.709037 | 2.038778 | 2.094139 | 2.094139 | 0.92 | 0.99 | 1.00 | 16.678 | 48 | 0.9142 | 0.9578 | 0.9843 | 0.0422 |
| 26144544 | 8.747820 | 8.974707 | 8.985022 | 8.985022 | 3.07 | 3.11 | 3.17 | 13.292 | 48 | 0.7918 | 0.8916 | 0.9975 | 0.1084 |
| 26144709 | 1.307167 | 5.762711 | 5.776320 | 5.776320 | 0.83 | 1.61 | 1.62 | 0.093 | 8 | 0.9491 | 0.9560 | 0.9669 | 0.0440 |
| 26144799 | 1.522692 | 5.714847 | 5.727007 | 5.727007 | 0.85 | 1.59 | 1.61 | 0.221 | 16 | 0.9612 | 0.9681 | 0.9850 | 0.0319 |
| 26144811 | 3.297592 | 3.554500 | 3.602771 | 3.602771 | 1.33 | 1.43 | 1.45 | 0.830 | 32 | 0.5254 | 0.7379 | 0.9448 | 0.2621 |
| 26144860 | 1.592572 | 1.828755 | 1.894398 | 1.894398 | 1.09 | 1.20 | 1.34 | 27.664 | 64 | 0.9557 | 0.9795 | 0.9973 | 0.0205 |
| 26144907 | 1.698571 | 6.404034 | 6.464832 | 6.505152 | 1.02 | 2.07 | 2.10 | 70.158 | 128 | 0.9572 | 0.9872 | 0.9963 | 0.0128 |
| 26144996 | 2.888195 | 9.074735 | 9.253901 | 9.290365 | 1.25 | 3.13 | 3.15 | 136.864 | 256 | 0.9226 | 0.9649 | 0.9979 | 0.0351 |
| 26145049 | 2.434008 | 8.687707 | 8.782456 | 8.817099 | 1.06 | 2.64 | 2.70 | 138.858 | 256 | 0.9181 | 0.9604 | 0.9983 | 0.0396 |
| 26145172 | 2.238763 | 8.413567 | 8.547012 | 8.571609 | 0.99 | 2.70 | 2.73 | 141.921 | 256 | 0.9178 | 0.9673 | 0.9961 | 0.0327 |
| 26145836 | 2.275576 | 8.127346 | 8.227232 | 8.324780 | 0.98 | 2.65 | 2.69 | 140.424 | 256 | 0.9191 | 0.9688 | 0.9956 | 0.0312 |
| 26145928 | 2.166982 | 7.774120 | 7.948757 | 7.965057 | 0.96 | 2.31 | 2.34 | 140.593 | 256 | 0.9191 | 0.9655 | 0.9938 | 0.0345 |

### Queue, setup, startup, execution, drain, and reconciliation

Full elapsed equals Slurm wait + wrapper setup + driver elapsed. Driver elapsed decomposes into setup + startup/dispatch + execution + drain + reconciliation. Values are seconds; small display rounding can affect the last digit.

| Job | Slurm wait | Wrapper | Setup | Startup | Execution | Drain | Reconcile | Full |
|---|---|---|---|---|---|---|---|---|
| 26143529 | 14 | 1.199783 | 0.450572 | 0.000933 | 5.086138 | 0.000707 | 0.000200 | 20.738337 |
| 26143620 | 26 | 1.170599 | 0.238934 | 0.000676 | 1.527956 | 0.000836 | 0.000187 | 28.939191 |
| 26143682 | 20 | 2.571625 | 0.457792 | 0.001444 | 42.511209 | 0.000928 | 0.003326 | 65.546328 |
| 26143777 | 19 | 3.089017 | 0.463052 | 0.000952 | 29.558428 | 0.001507 | 0.003276 | 52.116235 |
| 26143885 | 13 | 1.369907 | 0.534911 | 0.001144 | 25.764476 | 0.001628 | 0.003984 | 40.676054 |
| 26143949 | 21 | 0.447665 | 0.452826 | 0.000751 | 60.585218 | 0.000957 | 0.004250 | 82.491675 |
| 26144146 | 13 | 0.551686 | 0.552715 | 0.000924 | 36.455862 | 0.001246 | 0.005078 | 50.567515 |
| 26144273 | 52 | 0.864155 | 0.551937 | 0.000984 | 33.593713 | 0.001862 | 0.006341 | 87.018996 |
| 26144456 | 18 | 0.998205 | 0.433969 | 0.000536 | 11.408743 | 0.000867 | 0.000786 | 30.843109 |
| 26144510 | 12 | 1.277862 | 0.244729 | 0.000571 | 5.589105 | 0.001039 | 0.000718 | 19.114029 |
| 26144544 | 113 | 1.499916 | 0.551903 | 0.001063 | 11.039383 | 0.001622 | 0.001251 | 126.095141 |
| 26144709 | 13 | 0.960860 | 0.566247 | 0.000769 | 12.945224 | 0.000758 | 0.000733 | 27.474595 |
| 26144799 | 22 | 1.313104 | 0.448929 | 0.000560 | 8.965911 | 0.000977 | 0.000668 | 32.730152 |
| 26144811 | 42 | 0.284208 | 0.300463 | 0.001020 | 6.026551 | 0.001558 | 0.001348 | 48.615153 |
| 26144860 | 21 | 1.033601 | 0.277426 | 0.000870 | 13.105485 | 0.001071 | 0.001152 | 35.419611 |
| 26144907 | 17 | 0.610816 | 0.541992 | 0.000814 | 18.461802 | 0.001163 | 0.002415 | 36.619007 |
| 26144996 | 15 | 1.201721 | 0.544972 | 0.001636 | 28.978373 | 0.001761 | 0.005558 | 45.734026 |
| 26145049 | 24 | 1.378621 | 0.521497 | 0.001386 | 25.909516 | 0.001521 | 0.004372 | 51.816917 |
| 26145172 | 17 | 1.442391 | 0.515463 | 0.001509 | 24.064462 | 0.001599 | 0.005031 | 43.030460 |
| 26145274 | 12 | 1.220526 | 0.278179 | 0.000795 | 21.819141 | 0.001340 | 0.004632 | 35.324617 |
| 26145361 | 21 | 1.018376 | 0.591752 | 0.000944 | 37.468314 | 0.001271 | 0.005306 | 60.085967 |
| 26145424 | 17 | 0.403815 | 0.493269 | 0.000873 | 50.842492 | 0.000924 | 0.003224 | 68.744601 |
| 26145551 | 20 | 0.840155 | 0.307906 | 0.001411 | 19.349816 | 0.001846 | 0.007165 | 40.508309 |
| 26145663 | 18 | 1.254611 | 0.491446 | 0.001345 | 32.674671 | 0.001758 | 0.003908 | 52.427744 |
| 26145761 | 13 | 0.817858 | 0.515978 | 0.000984 | 45.175191 | 0.001037 | 0.004216 | 59.515269 |
| 26145836 | 14 | 2.713570 | 0.542813 | 0.001165 | 24.108624 | 0.001314 | 0.004008 | 41.371498 |
| 26145928 | 18 | 1.169531 | 0.515707 | 0.001106 | 23.077332 | 0.001473 | 0.004798 | 42.769952 |

### Interpretation, variation, and decision

- **Scheduling:** continuous replenishment has lower execution time and higher steady proxy rate than synchronized batching at 8, 16, and 32 workers in both opposite-order rounds. This supports continuous replenishment over batch barriers for this public proxy only. Scientific barriers and final deterministic reconciliation remain intact.
- **Width:** forward continuous proxy rates are 23,643.498 / 34,158.506 / 30,764.778 per hour at 8/16/32; reverse rates are 22,197.109 / 32,259.042 / 41,883.670. Forward favors 16 over 32, reverse favors 32. The forward T8/T32 is 1.6501 and reverse is 2.3347; neither establishes sustained eligible scaling.
- **Drift:** continuous 32 execution changes from 25.764476s forward to 19.349816s reverse and steady proxy rate from 30,764.778 to 41,883.670/h. Batch 32 changes from 33.593713s to 21.819141s and from 22,375.915 to 34,544.107/h. Compute-node identity varied and was not controlled; no causal node or shared-resource claim is made. I/O and memory-bandwidth causes are unmeasured. Under the protocol, this unexplained drift disqualifies promoting a width.
- **Pools:** forward shared 32 versus four pools of eight is 25.909516s versus 24.064462s (30,970.660 versus 33,138.423 proxy/h); reverse order is 23.077332s versus 24.108624s (34,624.166 versus 33,190.115 proxy/h). The advantage reverses, so no pool configuration is recommended.
- **Contention hypothesis:** some forward 32-worker arms have deep logical queues, busy workers, and increased per-task CPU/service time, which is consistent with service-time inflation rather than starvation. Opposite-order drift leaves the cause unresolved. Batch barrier cost is separately visible in arm-wide idle and is not conflated with that hypothesis.
- **Sustained requirement:** these arms last seconds, not the requested minimum three minutes per sustained arm where feasible. They do not satisfy that requirement and do not measure the 3,000 or 10,000 net eligible pairs/hour goals. A separately versioned sustained public-proxy follow-up is next; target replay remains blocked.

### Reproduction, rollback, and remaining independent checks

For each table row, use its arm, round, workers, schedule, tasks, pools, and revision in this exact submission template after a fresh partition preflight and at a clean pinned checkout:

```bash
EOPT_ROOT=<dedicated-public-clone> \
EOPT_REVISION=<33c6ade5715b4f2379c224198903751b20db8647-or-faf25d3f173311a6f802db2d5aae449e307c3a10> \
EOPT_WORKERS=<workers> EOPT_SCHEDULE=<continuous-or-batch> \
EOPT_TASKS=<tasks> EOPT_POOLS=<pools> EOPT_ARM=<arm> EOPT_ROUND=<forward-or-reverse> \
EOPT_SUBMITTED_UTC=$(date -u +%s) \
sbatch --export=ALL --cpus-per-task=<workers+1> --job-name=eopt-scaling-<label> \
  <dedicated-public-clone>/scripts/efast_ii_scaling.sbatch
```

Memory is 2,048 MiB per requested CPU, including the coordinator. Successful jobs remove job-local copies; aggregate receipts remain in gitignored `.work/eopt-scaling-<job>.json`. Do not edit the pinned checkout while a job is queued/running. No absolute fixture path outside the task root and no node-local `/tmp` Python file may be substituted; those diagnosed variants fail.

**Rollback:** no production change was made and Codex Euler should withhold this instrumentation-only candidate. To withdraw only the scaling driver on an integration branch, revert `33c6ade5715b4f2379c224198903751b20db8647`, `f20e32399dcce08815ec8137b167a0e67ee3e749`, `3be064622eeab81c60d3202a59abe931d6ca3cf2`, and `bbd55b67632b44232dc03aa049a4f5283f75fe27` in that order, then rerun the dependency, holdout, contribution, and scaling controls. Keep the owner relay and log updates separate.

**Codex Euler private checks:** confirm the real private Lean dispatch unit/process lifetime and synchronization; provide and validate Lean 4.37.0-rc2 with pinned Mathlib; run frozen distinct development and disjoint holdout workloads for at least three minutes with matched placement/cache state and independent repeats; authenticate the receipt adapter; and separately validate exact/`alpha_verified` roles, ordering leads, ancestry, F2/rights/screening, net distinct eligible pairs through authenticated reload, adoption, deployment, and rollback. No remote completion or proxy result is admission.

### Aggregate receipt and charge appendix

| Job | Arm | Round | OK | Passed | Acceptance | Parity | Holds | Slurm state | CPU s | Receipt SHA-256 |
|---|---|---|---|---|---|---|---|---|---|---|
| 26142724 | calibration-8 | forward | False | 0/8 | 0 | False | {"timing_record": 8} | FAILED | 72 | 47076d6b9fe8cf7521861d9a0628f8673370893b7b9e42f8bbf26d1da6094d84 |
| 26143263 | calibration-8-repaired | forward | False | 0/8 | 0 | False | {"process_failure": 8} | FAILED | 45 | 15c07dd7cde6d584fdbb59523bcd743aece19a0a603ea8e8d51dfbf4bfe145ec |
| 26143529 | calibration-8-relative | forward | True | 8/8 | 24 | True | {} | COMPLETED | 126 | e343864f33f966fd0ba633e78dfbf9b391db6b40fcca938a5e8791f01942290e |
| 26143620 | calibration-8-final | forward | True | 8/8 | 24 | True | {} | COMPLETED | 63 | 7b446f30efb477199680fb654050fa6d1580b16ad132dbc303585975140b75ba |
| 26143682 | strong-8-continuous | forward | True | 256/256 | 768 | True | {} | COMPLETED | 486 | dedf6815de81725fe92ff08748662609d242cab4dfb5574faf6d935d17fd794e |
| 26143777 | strong-16-continuous | forward | True | 256/256 | 768 | True | {} | COMPLETED | 714 | fd0964d8ff6317f5404e5faba4185e484fb457e0702581a4ccc53b779e5a5840 |
| 26143885 | strong-32-continuous | forward | True | 256/256 | 768 | True | {} | COMPLETED | 1089 | a2e7f65eacd60b146823bbe6f558291cf3f75373b1e37fe38103ac82882ff56c |
| 26143949 | strong-8-batch | forward | True | 256/256 | 768 | True | {} | COMPLETED | 621 | 5864199ba0c6162e970b1fc386aeba4dafbc0b5b91dadc27e60858772f4143c1 |
| 26144146 | strong-16-batch | forward | True | 256/256 | 768 | True | {} | COMPLETED | 1122 | 291b9caca383fcfceed4104c3f615b9a43defa1a34859d397be1e264905a58c3 |
| 26144273 | strong-32-batch | forward | True | 256/256 | 768 | True | {} | COMPLETED | 1419 | 8596f5a88fd26aac3ec50dea5f888f18c94e49e43e219a71fbad92fe36494d63 |
| 26144456 | control-48-8-continuous | forward | True | 48/48 | 144 | True | {} | COMPLETED | 171 | 67fc9348c61bed01d17d0c770955f1cac00877a71dd4be26fbb5f771b85f64e0 |
| 26144510 | control-48-16-continuous | forward | True | 48/48 | 144 | True | {} | COMPLETED | 221 | e4e0e0a396865c5481c46b96fc947c9730ceaf1e67f055f4a503f5f058f19828 |
| 26144544 | control-48-32-continuous | forward | True | 48/48 | 144 | True | {} | COMPLETED | 561 | d83d075e3a24339f98b12684e68b3bda5b340ed3332a6c4a5ea72224a87d2045 |
| 26144709 | control-48-8-batch | forward | True | 48/48 | 144 | True | {} | COMPLETED | 180 | 02755d40ee5732133d21e23ac48c96cadf133c954421e7ada6ebee46f8ab04c0 |
| 26144799 | control-48-16-batch | forward | True | 48/48 | 144 | True | {} | COMPLETED | 272 | 283afa3c4af030b79e1df2cb022f3cafac7ac4835aaad2df9181c4382c4f462e |
| 26144811 | control-48-32-batch | forward | True | 48/48 | 144 | True | {} | COMPLETED | 396 | 0c7c8cef48a01cb0c5c8d5b5ea061a0980deb5f00a3fe6691a5534ea30dcd778 |
| 26144860 | weak-64-8-continuous | forward | True | 64/64 | 192 | True | {} | COMPLETED | 162 | b6bbd2d5f64f7f5aa233d68750288679e4c96425d968d8544487e2c357a452e0 |
| 26144907 | weak-128-16-continuous | forward | True | 128/128 | 384 | True | {} | COMPLETED | 663 | e4d42984086015afe9443afc3a6f12dfcdb92ea06d9300d23f8a87d21e140f6b |
| 26144996 | weak-256-32-continuous | forward | True | 256/256 | 768 | True | {} | COMPLETED | 1221 | dbcea029d8124829645da5a1c13d91bfddec4eb2e11ebf09e4763ac88bd59371 |
| 26145049 | shared-256-32-continuous | forward | True | 256/256 | 768 | True | {} | COMPLETED | 1122 | 8242c0cd6591834e92b5446189a7f8395257d1f8d5c33f353e1726b6abb52568 |
| 26145172 | pools4-256-32-continuous | forward | True | 256/256 | 768 | True | {} | COMPLETED | 1056 | b1ec425a0e6f378abda24c176527c8fb57e589190bedd5bd977a0077fbd9c4b7 |
| 26145274 | reverse-strong-256-32-batch | reverse | True | 256/256 | 768 | True | {} | COMPLETED | 924 | 7121deb2a3a110791154e7a8e04670968086d295cc3046b5a5bcda1e0b62bf90 |
| 26145361 | reverse-strong-256-16-batch | reverse | True | 256/256 | 768 | True | {} | COMPLETED | 765 | 897e94de0149c79f34604846c39331749a5c8e9265c11e6c81a01d40f0bd0683 |
| 26145424 | reverse-strong-256-8-batch | reverse | True | 256/256 | 768 | True | {} | COMPLETED | 513 | 8e00ec032dada0d8377e73bbd172341ba08b8f6d8e19e2e490bee6c3a7fe341f |
| 26145551 | reverse-strong-256-32-continuous | reverse | True | 256/256 | 768 | True | {} | COMPLETED | 957 | 799775a98f24f1945cd5d6360bb47030b551d31f9fe3d7fc6950f17cd4ff8e17 |
| 26145663 | reverse-strong-256-16-continuous | reverse | True | 256/256 | 768 | True | {} | COMPLETED | 850 | f1fc20db4b66d3b9f54f36cd25e127ba443b773924469db356c09e399d262c86 |
| 26145761 | reverse-strong-256-8-continuous | reverse | True | 256/256 | 768 | True | {} | COMPLETED | 477 | dd2996fca9b05626cad82bbb2c1cf1af9612c78a0c0e298013da4a6bd2a8f369 |
| 26145836 | reverse-pools4-256-32-continuous | reverse | True | 256/256 | 768 | True | {} | COMPLETED | 1221 | b3b2fc804a3e841645232ccfba14297f2ad679d5069ad6cd8694a0ccdc91b901 |
| 26145928 | reverse-shared-256-32-continuous | reverse | True | 256/256 | 768 | True | {} | COMPLETED | 1056 | 9ce44da8384ae292c46b9ecf2c03997cc590016d3427c40541c14a2f37e25237 |

Additional diagnostics without aggregate scaling receipts:

| Job | State | Exit | CPU s | Diagnostic receipt SHA-256 |
|---|---|---|---|---|
| 26142803 | FAILED | 2:0 | 10 | none |
| 26142842 | FAILED | 2:0 | 12 | eopt-scaling-diagnostic-26142842-stage.json: 47a8f4471ff1dc7e2734fdc4e9c4aef88784b57562d82df624113f30c2979729 |
| 26142929 | COMPLETED | 0:0 | 22 | eopt-scaling-diagnostic-26142929.json: bb582e17753d7778e7b9cdd41f3ea93d59910b666892d3cf74fce5f07f41ae48 |
| 26143104 | COMPLETED | 0:0 | 28 | eopt-scaling-diagnostic-26143104.json: aa0905d6cc5eee3c1a5fba83ef866fe2916cd6cfb237c896d7dbd3c21b0f3347 |
| 26143359 | COMPLETED | 0:0 | 22 | eopt-scaling-diagnostic-26143359.json: 0d4cff81fca688523ea5a1b798a591cadb9a00e94e1f2d651ba098da7b784ca8 |

The failed absolute-input calibrations and diagnostics remain in accounting. The exact public synthetic error was `input file <PUBLIC_CLONE>/tests/fixtures/formalmath_dependency.lean must be contained in root directory <CWD>`; relative pinned fixture/toolchain copies inside each task root are the working fix. GNU time nonzero-status notices are parsed with `re.search`, and original process holds are preserved rather than overwritten by timing records.

## 2026-12-25T15:02:55Z · Sustained worker-scaling proxy · public proxy only

**Routine observation.** The separately versioned sustained public-proxy sequence is complete at this update; no Euler-Opt job is intentionally left running. The next action is independent report verification and GitHub handoff, then bounded synthetic contribution validation if time and resource headroom remain. The target Lean 4.37.0-rc2/Mathlib environment is still unavailable, so target replay and net eligible throughput remain blockers. Work continues under the midnight-continuity instruction with the unchanged absolute stop **2026-12-26T00:35:11Z (01:35:11 Zurich on 26 December)** or any earlier limit.

### Patch, protocol, and independent controls

Implementation commit `17b7b7016eb2a360e0478dc65bc7c1f045ee383a` is independently selectable from the preceding log-only report `c10fe754dc4444a724dd749d1d9ef172ef4f5703`. It raises the bounded execution ceiling from 512 to 4,096, uses a 45-minute Slurm limit, and adds opt-in sustained timing fields with receipt schema v2. Defaults preserve the earlier trimmed-interval behavior. The six lightweight controls pass locally and inside every job, including exact legacy-rate, fixed-window, incomplete-window, output-drift, worker-exception, partial-batch, proxy-count, and configuration negative controls. Command: `python3 -B -m unittest discover -s tests -p test_efast_ii_scaling.py -v`; `bash -n scripts/efast_ii_scaling.sbatch` and `git diff --check` also passed before commit.

Every sustained arm uses the same revision, 3,072 repeated executions, continuous replenishment, one shared pool, a 210-second minimum execution span, and a fixed completion window `[first_claim+15s, first_claim+195s)`. The rate is completions inside that common 180-second window divided by 180 seconds, not the earlier trimmed service interval. The receipt fails closed if the span or window is incomplete. All six arms passed 3,072/3,072 executions with 9,216 acceptance records, no holds, six controls, exact index coverage, and `sustained_requirement_met=true`.

Independent reconciliation recomputed each window from per-task offsets and matched every completion count and rate. It also compared `(stdout SHA-256, acceptance count, inductive members, hold, passed)` at every index 0–3,071 across all six arms: all 3,072 tuples are identical. Arm-wide slot busy was independently recomputed from merged `(pool,slot)` intervals and matches `allocated_busy_fraction` within 1e-6. These are semantic output checks, not byte-identical unittest logs; elapsed-time text can change stderr hashes.

Matched input SHA-256 values are: fixture `3b7f4d7c4dec5cfed8e0e3d4cfa81205d4b13e85ded9093b54da3d82ad6a2c98`; toolchain `55e97be96000b5e9e290c9e74482e5e317861499a5540353ce845471bded8cea`; Lean executable `92c3d35b5bfaa5e0fea413a775d504cf46cd95e1345df61c2274f76779e7e023`; elan launcher `e0f4b30b29c565625189744847dfef5f132b6322c5e452dbebfeae780c9749e5`; GNU time `7310b9b4c51a8f4d26c1af0da250f03a49ec8a8141033123e79196ad18f6c81b`; driver `c998b2b0181831ec6f6e547710238c9d76381426b279ec23d26c8da0a444b950`; sbatch `5fa637fdfda3a4d4ffb2b2b02e1b62bbe2f34a164187ba6f38b188654ef5c07e`; tests `d7c4ad57ca37d2531cf633fc5fd2cc8af2fadbc49e3b052b6e598d9d4619afaf`; expected stdout `448578134076325639e5e83f7b0e7783af38104002d2383d10e2d17bfbeebdfc`. Toolchain remains Lean 4.19.0 commit `6caaee842e94`; `target_validated=false`.

All results remain repeated-public-fixture proxies: `unique_input_identities=1`, `distinct_verified_matches=0`, `net_eligible_pairs=0`, and `production_rate=null`. They satisfy the duration/window instrumentation control but do not satisfy distinct-module, disjoint-holdout, target-toolchain, or net-eligible-throughput requirements. The 3,000 and 10,000 net eligible pairs/hour goals are unmeasured.

### Sustained fixed-work comparison

Actual order was forward 8→16→32 and reverse 32→16→8. `Full` is the submission timestamp through final receipt. Slurm elapsed has different boundaries (job start through end), excluding pre-start queueing but including shell work before the allocation timestamp and cleanup after receipt; the two durations are not expected to be identical. `T8/Tp` uses execution seconds. `Rp/R8` and efficiency use the independently verified fixed-window proxy completion rate; eligible Rp/R8 is undefined because distinct verified matches are zero by design.

| Round | Workers | Job | Exec s | Full s | Slurm elapsed s | Window completions | Proxy/h | T8/Tp | proxy Rp/R8 | Efficiency | Child CPU s | Slurm CPU s | Peak MiB | Arm busy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| forward | 8 | 26146270 | 500.163425 | 518.064651 | 519 | 1091 | 21820.000 | 1.0000 | 1.0000 | 1.0000 | 2741.53 | 4671 | 898.984 | 0.9984 |
| forward | 16 | 26146864 | 287.254956 | 303.098530 | 307 | 1946 | 38920.000 | 1.7412 | 1.7837 | 0.8918 | 2699.53 | 5219 | 897.578 | 0.9981 |
| forward | 32 | 26147308 | 241.900353 | 259.134492 | 261 | 2367 | 47340.000 | 2.0676 | 2.1696 | 0.5424 | 3014.75 | 8613 | 883.613 | 0.9952 |
| reverse | 8 | 26148702 | 508.843363 | 531.538381 | 529 | 1063 | 21260.000 | 1.0000 | 1.0000 | 1.0000 | 2636.25 | 4761 | 906.801 | 0.9983 |
| reverse | 16 | 26148182 | 337.296624 | 357.750324 | 357 | 1635 | 32700.000 | 1.5086 | 1.5381 | 0.7690 | 3023.18 | 6069 | 898.785 | 0.9972 |
| reverse | 32 | 26147695 | 236.275621 | 252.359601 | 257 | 2384 | 47680.000 | 2.1536 | 2.2427 | 0.5607 | 2963.33 | 8481 | 893.461 | 0.9953 |

### Opposite-order variation

| Workers | Forward exec s | Reverse exec s | Execution delta | Forward proxy/h | Reverse proxy/h | Rate delta |
|---|---|---|---|---|---|---|
| 8 | 500.163425 | 508.843363 | 1.74% | 21820.000 | 21260.000 | -2.57% |
| 16 | 287.254956 | 337.296624 | 17.42% | 38920.000 | 32700.000 | -15.98% |
| 32 | 241.900353 | 236.275621 | -2.33% | 47340.000 | 47680.000 | 0.72% |

### Task tails, queueing, and slot utilization

| Job | Wall med | p95 | p99 | max | CPU med | p95 | p99 | max | Queue mean | max | Wait med | p95 | max | Busy min | mean | max | Idle mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 26146270 | 1.279253 | 1.468537 | 1.847543 | 5.180673 | 0.88 | 1.02 | 1.45 | 1.97 | 1557.093 | 3072 | 254.805825 | 475.141859 | 499.035146 | 0.9973 | 0.9984 | 0.9995 | 0.0016 |
| 26146864 | 1.483786 | 1.676981 | 1.809223 | 6.075683 | 0.87 | 0.98 | 1.03 | 1.69 | 1562.732 | 3072 | 147.347448 | 272.238835 | 286.138315 | 0.9975 | 0.9981 | 0.9995 | 0.0019 |
| 26147308 | 2.488359 | 2.710623 | 9.905657 | 10.341903 | 0.96 | 1.04 | 3.03 | 3.21 | 1576.491 | 3072 | 123.998059 | 228.682469 | 240.356096 | 0.9923 | 0.9952 | 0.9990 | 0.0048 |
| 26147695 | 2.508407 | 2.698357 | 3.701870 | 4.278594 | 0.96 | 1.05 | 1.14 | 1.25 | 1533.263 | 3072 | 117.658054 | 223.264113 | 234.485684 | 0.9906 | 0.9953 | 0.9992 | 0.0047 |
| 26148182 | 1.782076 | 1.944457 | 2.402541 | 2.757229 | 0.99 | 1.06 | 1.10 | 1.22 | 1546.046 | 3072 | 170.379555 | 319.149716 | 335.953704 | 0.9955 | 0.9972 | 0.9994 | 0.0028 |
| 26148702 | 1.299378 | 1.495616 | 1.601228 | 6.205120 | 0.85 | 1.00 | 1.08 | 1.43 | 1564.923 | 3072 | 259.499822 | 483.155718 | 507.761659 | 0.9974 | 0.9983 | 0.9995 | 0.0017 |

### Stage costs and full accounting

`Submission→allocation` is the receipt's `slurm_queue_seconds`: submission to `EOPT_ALLOCATION_START_UTC`, including scheduler wait and shell initialization before that timestamp. Wrapper, setup, startup, execution, drain, and reconciliation then decompose the driver path. Full-receipt and Slurm-elapsed boundaries differ as described above; Slurm CPUTimeRaw is independent accounting, not a sum of these wall intervals.

| Job | Submission→allocation s | Wrapper | Setup | Startup | Execution | Drain | Reconcile | Full receipt s | Slurm elapsed s | Slurm CPU s |
|---|---|---|---|---|---|---|---|---|---|---|
| 26146245 | 18 | 1.189711 | 0.460018 | 0.000620 | 5.196402 | 0.000661 | 0.000185 | 24.847600 | 12 | 108 |
| 26146270 | 17 | 0.379436 | 0.473315 | 0.007264 | 500.163425 | 0.001062 | 0.040143 | 518.064651 | 519 | 4671 |
| 26146864 | 14 | 1.244418 | 0.551223 | 0.008629 | 287.254956 | 0.001017 | 0.038282 | 303.098530 | 307 | 5219 |
| 26147308 | 16 | 0.569322 | 0.612339 | 0.006721 | 241.900353 | 0.001568 | 0.044185 | 259.134492 | 261 | 8613 |
| 26147695 | 15 | 0.711367 | 0.318386 | 0.008682 | 236.275621 | 0.001634 | 0.043907 | 252.359601 | 257 | 8481 |
| 26148182 | 19 | 1.063494 | 0.304206 | 0.008694 | 337.296624 | 0.001928 | 0.075370 | 357.750324 | 357 | 6069 |
| 26148702 | 21 | 1.169857 | 0.477979 | 0.006706 | 508.843363 | 0.001050 | 0.039422 | 531.538381 | 529 | 4761 |

The new calibration and six sustained arms add **37922 Slurm batch CPU-seconds**. Together with the previously reported 18,888, the recorded pilot total is **56810 Slurm batch CPU-seconds**. `CPUTimeRaw` is reported directly and is not multiplied by allocation width again; child CPU and coordinator CPU are reported separately. Local controls and model cost remain unmetered. No automatic retry or production job control occurred.

### Fresh partition preflight

| Arm | Observed UTC | Production CPU | Production MiB | E-Opt CPU | E-Opt MiB | Combined CPU | Combined MiB | Reservation |
|---|---|---|---|---|---|---|---|---|
| sustained-calibration-8 | 2026-12-25T14:14:34.998359+00:00 | 77 | 606720 | 9 | 18432 | 86 | 625152 | No reservations in the system |
| sustained-forward-3072-8-continuous | 2026-12-25T14:15:17.705354+00:00 | 77 | 606720 | 9 | 18432 | 86 | 625152 | No reservations in the system |
| sustained-forward-3072-16-continuous | 2026-12-25T14:26:52.386005+00:00 | 71 | 557568 | 17 | 34816 | 88 | 592384 | No reservations in the system |
| sustained-forward-3072-32-continuous | 2026-12-25T14:34:04.293246+00:00 | 77 | 606720 | 33 | 67584 | 110 | 674304 | No reservations in the system |
| sustained-reverse-3072-32-continuous | 2026-12-25T14:39:46.063299+00:00 | 64 | 500224 | 33 | 67584 | 97 | 567808 | No reservations in the system |
| sustained-reverse-3072-16-continuous | 2026-12-25T14:45:31.948718+00:00 | 64 | 494080 | 17 | 34816 | 81 | 528896 | No reservations in the system |
| sustained-reverse-3072-8-continuous | 2026-12-25T14:52:15.311955+00:00 | 62 | 477696 | 9 | 18432 | 71 | 496128 | No reservations in the system |

Every request includes its coordinator and stays within Euler-Opt 64 CPUs/244,140 MiB, production 192/732,421 MiB, and combined 256 CPUs/1,048,576 MiB. Zero GPU and no borrowing were used. Aggregate counts only are published; production job details remain outside Git.

### Decision, limitations, reproduction, and rollback

- Fixed-window proxy rates are forward 21820 / 38920 / 47340 and reverse 21260 / 32700 / 47680 per hour at 8 / 16 / 32 workers. The 32-worker configuration has the highest proxy rate in both rounds, but parallel efficiency is below ideal and the 16-worker pair varies. This supports only a bounded 32-worker candidate for further public confirmation, not production adoption.
- The earlier short-arm scheduling result remains separate: continuous replenishment beat batching at every width in both short rounds. These sustained arms test continuous strong scaling only; they do not re-run sustained batch, weak scaling, four-pool, distinct-source, cold/warm cache, or disjoint-holdout comparisons. Compute placement and I/O/memory bandwidth remain uncontrolled or unmeasured.
- No net eligible pair, production rate, admission, or target-toolchain claim follows. Unexplained variation disqualifies automatic promotion. Codex Euler must independently confirm any promising width on frozen distinct development and disjoint holdout workloads with matched placement/cache state, the real dispatch unit, target Lean/Mathlib, authenticated reload, rights/F2/screening, and net distinct eligible pairs.

Reproduce each row at a clean checkout of `17b7b7016eb2a360e0478dc65bc7c1f045ee383a` after fresh active+pending partition accounting:

```bash
EOPT_ROOT=<dedicated-public-clone> \
EOPT_REVISION=17b7b7016eb2a360e0478dc65bc7c1f045ee383a \
EOPT_WORKERS=<8-or-16-or-32> EOPT_SCHEDULE=continuous EOPT_TASKS=3072 EOPT_POOLS=1 \
EOPT_ARM=<arm-from-table> EOPT_ROUND=<forward-or-reverse> \
EOPT_SUSTAINED_SECONDS=210 EOPT_STEADY_START_SECONDS=15 EOPT_STEADY_WINDOW_SECONDS=180 \
EOPT_SUBMITTED_UTC=$(date -u +%s) \
sbatch --export=ALL --cpus-per-task=<workers+1> --job-name=eopt-scaling-<label> \
  <dedicated-public-clone>/scripts/efast_ii_scaling.sbatch
```

Memory is 2,048 MiB per CPU including the coordinator. Do not edit the checkout while pinned jobs are active. **Rollback:** revert only `17b7b7016eb2a360e0478dc65bc7c1f045ee383a` on an integration branch to restore the preceding matched driver, then rerun the six scaling controls and the dependency, holdout, and contribution controls. Keep this log update separate. No production change was made; withhold the candidate pending Codex Euler’s independent checks.

### Receipt appendix

| Job | Arm | Round | OK | Passed | Acceptance | Parity | Holds | Window count | State | CPU s | Receipt bytes | Receipt SHA-256 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 26146245 | sustained-calibration-8 | forward | True | 8/8 | 24 | True | {} | — | COMPLETED | 108 | 10808 | eee0d5e816f2df075a075635cc0d284c9a127eb8ce74a967e27088b44ac8ee90 |
| 26146270 | sustained-forward-3072-8-continuous | forward | True | 3072/3072 | 9216 | True | {} | 1091 | COMPLETED | 4671 | 2623743 | 7a8e68dadaf5c0c600bb8d252b4523bfc517ec32eba916993052ea5e7195a5a3 |
| 26146864 | sustained-forward-3072-16-continuous | forward | True | 3072/3072 | 9216 | True | {} | 1946 | COMPLETED | 5219 | 2624075 | 2b4db450c82b53afb53a842926d073e4978bf5b47729320e42fef454f23baccf |
| 26147308 | sustained-forward-3072-32-continuous | forward | True | 3072/3072 | 9216 | True | {} | 2367 | COMPLETED | 8613 | 2625551 | 28ee314e219fdf45f8469c04631f146027aabd9ebf409ddee7148e8fe5d6af28 |
| 26147695 | sustained-reverse-3072-32-continuous | reverse | True | 3072/3072 | 9216 | True | {} | 2384 | COMPLETED | 8481 | 2624758 | a32ad949d83ff678fffc4089bac95904e657037fd9d1b1a63fcdce0f0fe60530 |
| 26148182 | sustained-reverse-3072-16-continuous | reverse | True | 3072/3072 | 9216 | True | {} | 1635 | COMPLETED | 6069 | 2624549 | 3120cbe800fa403ad49ee80b0291f443b978cfb66e7ab92e4789e1dd77fdbeee |
| 26148702 | sustained-reverse-3072-8-continuous | reverse | True | 3072/3072 | 9216 | True | {} | 1063 | COMPLETED | 4761 | 2623788 | a8a50094c005e41e3fe45c56c3b031d679298fb70fb6b908d482c3a27d2b11a2 |


## 2026-12-25T15:06:41Z · Bounded contribution validation · public synthetic proxy only

Implementation commit `0410a631bff579c69b8867f318033494b6fc6a5f` adds an independently selectable fail-closed runner and four runner controls; it does not change the contribution module from `ac3ed3e96a2d09989444b71cd913fa700dfc19b0` (module SHA-256 `5d9190d4fb725d5757e4a0980577d683fe143add3a79a3a8b9ed8ab1036efc0b`). The runner hashes raw output rather than retaining it, stops at the first failure, verifies the pinned checkout and allocation, and records separate child/coordinator CPU and wall accounting.

Forward job `26149768` ran `python_runner → python_development → python_holdout`; reverse job `26149792` ran the exact reverse. Both completed successfully at revision `0410a631bff579c69b8867f318033494b6fc6a5f` with 4 runner + 12 development + 8 disjoint holdout controls passing, return code 0, no timeouts, and `holdout_freeze_passed=true`. The frozen holdout SHA-256 is `fd9e19f579608f1387d4c983a44f35821e1d15dd3930a8efa2672a7de31d6192`. Now that the paired run has succeeded, this holdout is frozen: subsequent optimization requires a new versioned holdout and must not edit this file.

| Job | Order | Receipt SHA-256 | Protocol SHA-256 | Driver s | Full submission s | Child CPU s | Coordinator CPU s | Peak MiB | Slurm CPU s |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| 26149768 | forward | `05925948af893e816bd314ef7158ed99723e6af3e499d6b317a700c104cf190b` | `2794dee99161418cadc0c61b91e28b97cc065eea239d52631a8e51bad6a4e421` | 0.834259 | 14.307836 | 0.591845 | 0.046702 | 56.402 | 14 |
| 26149792 | reverse | `f08963b0d711ac95946d78d19c2db29f0ecf608bf53a72e5bb5d308df90c73b4` | `d448d04026f598ca5ab81617eaae50d264586c70a0c621b400a9919c6854826b` | 0.358718 | 11.941647 | 0.323636 | 0.040660 | 58.480 | 10 |

All 11 input hashes and expected counts match across orders. For each suite, return code, timeout, test count, expected count, pass disposition, stdout hash, and stdout/stderr line counts match. Stderr hashes differ; raw output was not retained, so byte-identical logs and the cause of that difference are not claimed. Semantic parity is the only comparison asserted. Full-submission and Slurm-elapsed boundaries differ as documented in the sustained report; the receipt's submission→allocation field includes scheduler wait and shell initialization before its allocation timestamp.

Each preflight recorded post-request production 75 CPUs/598,528 MiB, Euler-Opt 2 CPUs/4,096 MiB, and combined 77 CPUs/602,624 MiB, with zero GPU, no borrowing, and no reservation. The two jobs add 24 Slurm batch CPU-seconds, bringing the recorded pilot total to **56,834 CPU-seconds**; local controls and model cost remain unmetered. No automatic retry or production job control occurred.

**Reproduce.** At a clean checkout of `0410a631bff579c69b8867f318033494b6fc6a5f`, after fresh active+pending partition accounting, submit `scripts/efast_ii_contribution.sbatch` with `EOPT_ROOT=<dedicated-public-clone>`, `EOPT_REVISION=0410a631bff579c69b8867f318033494b6fc6a5f`, `EOPT_ORDER=forward`, `EOPT_SUBMITTED_UTC=$(date -u +%s)`, and `sbatch --export=ALL --cpus-per-task=2 --job-name=eopt-contribution-forward <dedicated-public-clone>/scripts/efast_ii_contribution.sbatch`; repeat separately with `EOPT_ORDER=reverse` and a distinct job name. Memory is 2,048 MiB per CPU and the limit is 10 minutes. The exact local controls are `python3 -B -m unittest discover -s tests -p test_efast_ii_contribution_runner.py -v`, `python3 -B -m unittest discover -s tests -p test_formalmath_contribution.py -v`, and `python3 -B -m unittest discover -s tests -p test_formalmath_contribution_holdout.py -v`, with `PYTHONPATH=src`; all 24 passed locally before commit and inside both bounded jobs.

**Gain, limitations, and rollback.** This is correctness evidence, not a measured speedup: net eligible pairs remain zero, production rate is null, admission is `not_granted`, and Lean 4.19.0 does not validate the Lean 4.37.0-rc2/Mathlib target. No real Lean adapter, kernel replay, production data, or eligible throughput is claimed. Revert only `0410a631bff579c69b8867f318033494b6fc6a5f` on an integration branch to withdraw the runner, then rerun the reference controls; the contribution module remains separately selectable and should be withheld pending independent review. No production change was made.

**Next and Codex Euler private checks.** Any proof-root tracing or same-prefix no-op optimization now requires a new versioned disjoint holdout and a measured synthetic baseline before implementation; exact and `alpha_verified` decisions and every existing hold must remain distinct. Codex Euler must independently authenticate the real Lean term/source adapter and kernel replay, source/span/root/reference bindings, exact versus `alpha_verified` roles, ordering leads, ancestry, F2/rights/screening, disjoint holdout, net distinct eligible pairs, and authenticated reload. No remote result is admission.


## 2026-12-25T15:35:30Z · +3 h checkpoint · public proxies and synthetic controls only

**State and continuity.** The first three hours are complete. Sustained scaling, bounded contribution validation, and a repeated synthetic baseline have been pushed; no module optimization has yet been applied. No Euler-Opt job is intentionally left running at this observation. The next action is a versioned V2 holdout followed by the minimal duplicate-comparison candidate and opposite-order benchmark. The target Lean 4.37.0-rc2/Mathlib environment remains unavailable, so target replay and net eligible throughput are still blocked. Work continues under the midnight-continuity instruction with the unchanged absolute stop **2026-12-26T00:35:11Z (01:35:11 Zurich on 26 December)** or any earlier limit.

**Scaling evidence.** Log-only report `1818ea16fa093c752143d80459148f63f3311abc` records six sustained continuous arms at implementation `17b7b7016eb2a360e0478dc65bc7c1f045ee383a`. Every arm passed 3,072/3,072 repeated executions with 9,216 acceptance records, no holds, exact coverage, independent fixed-window recounts, and per-index semantic parity. Forward fixed-window proxy rates at 8/16/32 workers are 21,820/38,920/47,340 per hour; reverse rates are 21,260/32,700/47,680. T8/T32 is 2.0676 forward and 2.1536 reverse, below ideal 4×. The 32-worker configuration has the highest proxy rate in both rounds and is only a candidate for further public confirmation. The 16-worker pair varies by 17.42% execution time, so no production width is promoted. These are repeated Lean 4.19 fixture processes with zero distinct verified matches and zero net eligible pairs, not production throughput.

**Contribution correctness.** Implementation `0410a631bff579c69b8867f318033494b6fc6a5f` and report `4e5b2fdf492e025de1141794f3dbda117ac2a0b9` record forward job `26149768` and reverse job `26149792`. Both passed 4 runner + 12 development + 8 disjoint holdout controls with identical inputs and semantic dispositions. The V1 holdout SHA-256 `fd9e19f579608f1387d4c983a44f35821e1d15dd3930a8efa2672a7de31d6192` is frozen after that paired success and will not be edited. Stderr hashes differ, so byte-identical logs are not claimed. Admission remains `not_granted`.

**Baseline and failure accounting.** Benchmark implementation `d19fbb5c42f5dcf9be99447da1a5051ef7a00c5d` and wrapper repair `85aa084f35247ef870059da1331e56e966ab1b7f` are independently selectable. Initial job `26149922` failed before benchmarking because the wrapper omitted the source import path; its stage receipt SHA-256 is `f657eed8ec37be04cd13c26997ea9037ad536a4cce1f923dee549ff4e48b1c64` and its 18 CPU-seconds remain charged. The local import failure was reproduced without using raw job logs, and the wrapper repair passed an unset-`PYTHONPATH` import probe. Repaired baseline jobs `26149971` and `26150043` then passed all four benchmark controls and produced identical workload SHA-256 `5f5f289ed6c48d15f30024ff609674b04999ee56056de6f02331dcc9ea99dd6d`, result SHA-256 `e465d07f64b7181082d7133d82e0c31a846f7da57fef0f3e0a7fb8b1125b1146`, input hashes, and status counts. Receipt SHA-256 values are `e23f1fe316fad27ab9cc856cc581f70f23c39e740550af44c6a2fcd570ff18de` and `cb1836f6a0cf6b9a33d30576f3404141ed562e2f59fff64cbca92d4cce199ce7`.

| Baseline metric | Job 26149971 | Job 26150043 | Mean | Range/mean |
|---|---:|---:|---:|---:|
| 512 proof-root traces, wall s | 1.914453 | 2.122818 | 2.018635 | 10.32% |
| 1,024 no-op assessments, wall s | 8.637167 | 9.665013 | 9.151090 | 11.23% |
| Total benchmark wall s | 10.557286 | 11.794377 | 11.175831 | 11.07% |
| Benchmark CPU s | 10.539256 | 11.782556 | 11.160906 | 11.14% |
| Full submission s | 30.513460 | 27.053933 | 28.783696 | 12.02% |
| Peak MiB | 24.879 | 25.723 | 25.301 | 3.34% |

Each baseline recorded 512 `consumed`, 512 `positive_use_with_failed_continuation`, and 512 `redundant_noop` outcomes. Setup precomputes expected traces, so this is a warm repeated public synthetic microbenchmark, not cold production replay. A small read-only profile identified 48 avoidable duplicate term/reference comparisons, but no speedup is claimed until a minimal candidate passes the versioned holdout and opposite-order Slurm benchmarks against both baselines.

**Resources and risks.** The two baseline successes charged 40 and 36 Slurm batch CPU-seconds. Together with the failed import job and all earlier work, the recorded pilot total is **56,928 CPU-seconds**; local controls and model cost remain unmetered. Every submission used fresh active+pending accounting and stayed within Euler-Opt 64 CPUs/244,140 MiB, production 192/732,421 MiB, and combined 256 CPUs/1,048,576 MiB, with zero GPU, no borrowing, and no automatic retry. No production job, verifier, eligibility, admission, or release state was changed. Continuity risks are the missing target environment, short-arm node variation, and approximately 11% baseline timing variation; opposite-order repeats and independent Codex Euler validation remain mandatory.


## 2026-12-25T15:39:21Z · Versioned V2 contribution holdout validated · public synthetic proxy only

Implementation `14de44893905d7f19ec6af7fa2db0416dfc76f21` adds `tests/test_formalmath_contribution_holdout_v2.py` and explicit `EOPT_HOLDOUT_VERSION=v1|v2` selection; omitting the variable still selects V1. V2 imports the frozen V1 suite unchanged and adds eight repetition, alias, mutation, eviction-pressure, exact/alpha, failed-continuation, and source/span/root controls. The contribution module remains unchanged at SHA-256 `5d9190d4fb725d5757e4a0980577d683fe143add3a79a3a8b9ed8ab1036efc0b`.

Forward job `26151979` and reverse job `26152051` both passed 4 runner + 12 development + 16 V2 controls at revision `14de44893905d7f19ec6af7fa2db0416dfc76f21`, with exact opposite command orders and `holdout_freeze_passed=true`. Receipt SHA-256 values are `0372a5da2e19884f568a7d2b77a34c8ed4f4289f1ee967f2bc31cce44dbc53fe` and `c9b0b5abb0f88ef59f7fec123b74a8755ea5d23ae8d33092ba03a91e7e130f4f`; protocol SHA-256 values are `476d3b7aa03fc82f60180aa391543cc7551ecb7e3d8378ff7d8f4861b7437a79` and `7bb0791ef4a5ddda52ab2b25d5cc0dcf1503264f55ed105523cabf70b418250c`. Slurm charges were 12 and 18 CPU-seconds. Default-V1 smoke job `26152090`, with no version variable, passed the original 4 + 12 + 8 suite and charged 12 CPU-seconds; its receipt SHA-256 is `2d3689d27c079b64afbb21f412ef2b83ddd14509280e7a1b56410b07b2925be3` and protocol SHA-256 is `979e25248f9b2aed01edd46102e2cc0ef9c82dc3f9c8e125a898452ff5d053f8`.

V1 remains SHA-256 `fd9e19f579608f1387d4c983a44f35821e1d15dd3930a8efa2672a7de31d6192`. V2 is SHA-256 `855d830abc66a0bc73a4d16223ca552940bdde8312d45d1e4122af1ae84e26d8` and is now frozen after its paired success; neither file may be edited to accommodate the candidate. All input hashes and expected counts match across the V2 orders. Return codes, test counts, pass dispositions, stdout hashes, and line counts match semantically. Some stderr hashes differ, so byte-identical logs are not claimed. All 44 local controls across runner, development, V1, V2, and benchmark suites passed before commit.

The three jobs add 42 Slurm batch CPU-seconds, bringing the recorded pilot total to **56,970 CPU-seconds**. Each used a fresh two-CPU/4,096-MiB preflight within the accepted partition, zero GPU, no reservation, and no automatic retry. Full submission, child CPU, coordinator CPU, and peak RSS remain in the aggregate receipts; raw output was not retained.

**Reproduce and rollback.** At a clean checkout of `14de44893905d7f19ec6af7fa2db0416dfc76f21`, submit `scripts/efast_ii_contribution.sbatch` with the usual root/revision/order/submission variables and `EOPT_HOLDOUT_VERSION=v2`, then repeat with the opposite `EOPT_ORDER`. Omit that variable for the V1 default. Exact local commands are the runner, development, V1, V2, and benchmark unittest discoveries with `PYTHONPATH=src`. Revert only `14de44893905d7f19ec6af7fa2db0416dfc76f21` on an integration branch to withdraw V2 and the selector, then rerun the reference controls; the earlier V1 runner and benchmark remain separate. No production change was made.

**Next and limitations.** The next candidate is limited to reusing term/reference classification metadata already computed during receipt validation, removing duplicate comparisons without a global cache. It must preserve exact versus `alpha_verified`, every hold, source/span/root/reference binding, and all V1/V2 outcomes, then match benchmark workload/result hashes in opposite-order Slurm runs against both baselines. This validation is not a speedup, real Lean adapter, target-toolchain check, admission, or eligible-throughput measurement. Codex Euler must still independently authenticate real terms and kernel replay, ancestry, F2/rights/screening, disjoint holdout, net distinct eligible pairs, and authenticated reload.


## 2026-12-25T15:47:20Z · Contribution classification-reuse candidate · public synthetic proxy only

Candidate content is present in original commit `85926cedc93dd50e78bf762b65c5d5d04ef6f0e3` and current restore commit `e552cce3317f48469a47a9dbdd14a2c89f802cc5`; both have module SHA-256 `672ee4e0a74814610b7fd71e5e140c693a5b5412e0b852ede30c892a850f100e`. Temporary commit `8d42a00760503a45591f3e50eda1a31e3b243d0d` restored the baseline solely for a true candidate→baseline reverse pair. No force-push, history edit, other clone, holdout edit, or benchmark edit was used. The only change is internal `_receipt` metadata reuse in `assess_contribution`; exact/`alpha_verified`, all holds, and all source/span/root/reference checks remain in place.

### Controls and semantic integrity

Candidate forward job `26152224` and reverse job `26152268` each passed 4 runner + 12 development + 16 V2 controls, including the imported frozen V1 suite. Inputs and semantic dispositions match across orders; some stderr hashes differ, so byte-identical logs are not claimed. V1 remains `fd9e19f579608f1387d4c983a44f35821e1d15dd3930a8efa2672a7de31d6192`; V2 remains `855d830abc66a0bc73a4d16223ca552940bdde8312d45d1e4122af1ae84e26d8`. All 44 local controls passed before commit. A separate instrumented small profile recorded 132 baseline versus 84 candidate `compare_closed` calls, exactly removing 48 duplicates; that profile is a call-count control, not a timing baseline.

| Order | Job | Command order | Receipt SHA-256 | Protocol SHA-256 | Slurm CPU s | Full s | Child CPU s | Coordinator CPU s | Peak MiB |
|---|---|---|---|---|---|---|---|---|---|
| forward | 26152224 | ['python_runner', 'python_development', 'python_holdout'] | 676a8d456ec021b1e51e1b29ae30385ace62b214b5ba97370c652fada28fdd8e | a9d6b9d7ac88b1771087fe5fa6026a47cb384dc2da96430a37c402e96e5d0218 | 22 | 16.876525 | 0.425387 | 0.046274 | 56.414 |
| reverse | 26152268 | ['python_holdout', 'python_development', 'python_runner'] | fba86cb95ccb66dffc925b4cee1cde0341b5c7f3bcdf210262d36ff2e4f0f040 | bb96a35680a5359e06e9dbc60469c8ae5bb2c7478df5873ede9fcca1fc5c145b | 24 | 25.145315 | 0.436587 | 0.049528 | 57.977 |

All six benchmark receipts have identical workload SHA-256 `5f5f289ed6c48d15f30024ff609674b04999ee56056de6f02331dcc9ea99dd6d`, result SHA-256 `e465d07f64b7181082d7133d82e0c31a846f7da57fef0f3e0a7fb8b1125b1146`, and status counts: 512 `consumed`, 512 `positive_use_with_failed_continuation`, and 512 `redundant_noop`. Baseline inputs are identical to each other, candidate inputs are identical to each other, and the only changed input is the contribution module hash. Every job passed its four benchmark controls and 512 tracing plus 1,024 assessment calls.

### Actual sequence and paired timings

Observed job order is B1→B2→C1→C2→B3→C3. Thus B1→C1 is baseline→candidate, C2→B3 is candidate→baseline, and B3→C3 checks the restored HEAD. Each row used 32 rounds, 16 roots, depth 48, two CPUs/4,096 MiB, and the unchanged benchmark script. Full submission and Slurm elapsed have different boundaries; Slurm CPUTimeRaw is direct accounting.

| Arm | Variant | Job | Revision | Receipt SHA-256 | Trace s | Assess s | Wall s | CPU s | Full s | Slurm elapsed s | Slurm CPU s | Peak MiB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | baseline | 26149971 | 85aa084f35247ef870059da1331e56e966ab1b7f | e23f1fe316fad27ab9cc856cc581f70f23c39e740550af44c6a2fcd570ff18de | 1.914453 | 8.637167 | 10.557286 | 10.539256 | 30.513460 | 20 | 40 | 24.879 |
| B2 | baseline | 26150043 | 85aa084f35247ef870059da1331e56e966ab1b7f | cb1836f6a0cf6b9a33d30576f3404141ed562e2f59fff64cbca92d4cce199ce7 | 2.122818 | 9.665013 | 11.794377 | 11.782556 | 27.053933 | 18 | 36 | 25.723 |
| C1 | candidate | 26152299 | 85926cedc93dd50e78bf762b65c5d5d04ef6f0e3 | ddb744f6912db6137c84a625e313803a2021d6f6ad39a761c0a2ebc1d02c249f | 1.826911 | 5.020171 | 6.849765 | 6.844404 | 25.815768 | 14 | 28 | 24.934 |
| C2 | candidate | 26152328 | 85926cedc93dd50e78bf762b65c5d5d04ef6f0e3 | 09fb409d2c99febd1a196429c50c56d568c37c74b8a37237415d540db12b0e93 | 1.753104 | 4.769090 | 6.525447 | 6.517756 | 20.874501 | 15 | 30 | 25.852 |
| B3 | baseline | 26152370 | 8d42a00760503a45591f3e50eda1a31e3b243d0d | 28bf9503b03ffc0227c5d1e1247e92ca6ee6967b9abfc1ea4b23786838bdc160 | 1.999486 | 8.576048 | 10.584693 | 10.567679 | 31.352915 | 17 | 34 | 25.770 |
| C3 | candidate | 26152413 | e552cce3317f48469a47a9dbdd14a2c89f802cc5 | bdc1427ea0a98f4eb2195cb237c95df228c4de498001af5cdd7f1aca77031d18 | 1.854813 | 5.084172 | 6.941927 | 6.935595 | 23.422172 | 15 | 30 | 25.812 |

| Pair | Baseline job | Candidate job | Baseline trace s | Candidate trace s | Trace reduction | Baseline assess s | Candidate assess s | Assess reduction | Baseline wall s | Candidate wall s | Wall reduction | Baseline CPU s | Candidate CPU s | CPU reduction |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| forward B1→C1 | 26149971 | 26152299 | 1.914453 | 1.826911 | 4.57% | 8.637167 | 5.020171 | 41.88% | 10.557286 | 6.849765 | 35.12% | 10.539256 | 6.844404 | 35.06% |
| reverse C2→B3 | 26152370 | 26152328 | 1.999486 | 1.753104 | 12.32% | 8.576048 | 4.769090 | 44.39% | 10.584693 | 6.525447 | 38.35% | 10.567679 | 6.517756 | 38.32% |
| restoration B3→C3 | 26152370 | 26152413 | 1.999486 | 1.854813 | 7.24% | 8.576048 | 5.084172 | 40.72% | 10.584693 | 6.941927 | 34.42% | 10.567679 | 6.935595 | 34.37% |

### Three-run means and variation

| Metric | Baseline mean | Candidate mean | Reduction | Mean speedup | Baseline range/mean | Candidate range/mean |
|---|---|---|---|---|---|---|
| marked_wall_seconds | 2.012252 | 1.811609 | 9.97% | 1.1108 | 10.35% | 5.61% |
| assessment_wall_seconds | 8.959409 | 4.957811 | 44.66% | 1.8071 | 12.15% | 6.36% |
| wall_seconds | 10.978785 | 6.772380 | 38.31% | 1.6211 | 11.27% | 6.15% |
| cpu_seconds | 10.963164 | 6.765918 | 38.28% | 1.6204 | 11.34% | 6.18% |
| full_submission_seconds | 29.640103 | 23.370814 | 21.15% | 1.2683 | 14.50% | 21.14% |
| peak_rss_mib | 25.457333 | 25.532667 | -0.30% | 0.9970 | 3.50% | 3.60% |

The candidate reduces mean assessment wall time and total benchmark wall/CPU time in all three runs and in both temporal directions. Three runs per variant do not establish statistical significance or production generalization. Full-submission time includes queue variation and is not used as the primary gain. Peak RSS is similar. This is a warm repeated public synthetic microbenchmark; setup precomputes expected traces, and no cold-production, distinct-input, target-toolchain, or eligible-throughput claim is made.

### Input hashes

| Input | Baseline SHA-256 | Candidate SHA-256 |
|---|---|---|
| lean-toolchain | 55e97be96000b5e9e290c9e74482e5e317861499a5540353ce845471bded8cea | 55e97be96000b5e9e290c9e74482e5e317861499a5540353ce845471bded8cea |
| scripts/efast_ii_contribution_bench.py | 0d7c05aaef44534848eb967b988f2d10386fffce10c3288970766816e338194f | 0d7c05aaef44534848eb967b988f2d10386fffce10c3288970766816e338194f |
| scripts/efast_ii_contribution_bench.sbatch | 36e44774b0402fd746771d98ae734b1aa74aeacfd2a64b21a2244e7cb5c19811 | 36e44774b0402fd746771d98ae734b1aa74aeacfd2a64b21a2244e7cb5c19811 |
| src/lean_corpus/track_e/formalmath_admission.py | 03398fb4e91c37cfb164a789e2cc42445b1208f24cd63bc49b1cf73ba3641772 | 03398fb4e91c37cfb164a789e2cc42445b1208f24cd63bc49b1cf73ba3641772 |
| src/lean_corpus/track_e/formalmath_chronology.py | fa454de2172bb2641cc4b12a1ffdb5a035036d6fc5c4d152c4433c30db01fc06 | fa454de2172bb2641cc4b12a1ffdb5a035036d6fc5c4d152c4433c30db01fc06 |
| src/lean_corpus/track_e/formalmath_contribution.py | 5d9190d4fb725d5757e4a0980577d683fe143add3a79a3a8b9ed8ab1036efc0b | 672ee4e0a74814610b7fd71e5e140c693a5b5412e0b852ede30c892a850f100e |
| src/lean_corpus/track_e/formalmath_goal_projection.py | 263be3fa0357acdd8a923df6b4050121772f6216bb722669938f11c8055a896d | 263be3fa0357acdd8a923df6b4050121772f6216bb722669938f11c8055a896d |
| src/lean_corpus/track_e/formalmath_reduction.py | 72aa16caa7d55f9c9d17adbde1b7f7e459c3081c562136b2786421d81deaf561 | 72aa16caa7d55f9c9d17adbde1b7f7e459c3081c562136b2786421d81deaf561 |
| tests/test_efast_ii_contribution_bench.py | 5c1246cbb540fe6b382e9af64495087620482871d0af000dcbe03f07f89fa2ae | 5c1246cbb540fe6b382e9af64495087620482871d0af000dcbe03f07f89fa2ae |

### Decision, reproduction, charges, and rollback

The measured synthetic result supports advancing this content-identical candidate to Codex Euler for independent review, not automatic production adoption. Codex Euler must independently validate the real Lean adapter and kernel replay, exact/`alpha_verified` roles, all holds and bindings, ancestry, F2/rights/screening, disjoint holdout, target Lean 4.37.0-rc2/Mathlib, net distinct eligible pairs, authenticated reload, deployment, and rollback. Net eligible pairs remain zero and production rate is null.

For each benchmark row, use its listed revision at a clean checkout and run `EOPT_ROOT=<dedicated-public-clone> EOPT_REVISION=<revision> EOPT_BENCH_ROUNDS=32 EOPT_BENCH_ROOTS=16 EOPT_BENCH_DEPTH=48 EOPT_SUBMITTED_UTC=$(date -u +%s) sbatch --export=ALL --cpus-per-task=2 --job-name=eopt-contribution-bench-<label> <dedicated-public-clone>/scripts/efast_ii_contribution_bench.sbatch` after fresh partition accounting. Candidate controls used revision `85926cedc93dd50e78bf762b65c5d5d04ef6f0e3` with `scripts/efast_ii_contribution.sbatch`, `EOPT_HOLDOUT_VERSION=v2`, and opposite `EOPT_ORDER` values; the content-identical restoration can be checked at `e552cce3317f48469a47a9dbdd14a2c89f802cc5`. Local controls are the runner, development, V1, V2, and benchmark unittest discoveries with `PYTHONPATH=src`.

The two candidate control jobs and four new benchmark jobs add **168 Slurm batch CPU-seconds**, bringing the recorded pilot total from 56,970 to **57,138 CPU-seconds**. The earlier B1/B2 charges are already included in 56,970 and are not counted again. Local controls and model cost remain unmetered. Every submission used fresh active+pending accounting within the accepted partition, zero GPU, no borrowing, and no automatic retry.

**Rollback:** on an integration branch containing current HEAD, revert only `e552cce3317f48469a47a9dbdd14a2c89f802cc5` to restore the temporary baseline content, then rerun all runner/development/V1/V2/benchmark controls. If integrating the original candidate instead, revert `85926cedc93dd50e78bf762b65c5d5d04ef6f0e3`. Keep temporary baseline commit `8d42a00760503a45591f3e50eda1a31e3b243d0d` and all log updates separate. No production change was made; withhold the candidate pending independent checks.

Append dated entries here. For each ready patch give its SHA, affected component, compatibility, exact test command, measured gain, limitations and the private checks left to Codex Euler. Separate proxy results from independently confirmed production rates. Never include private paths, identities, traces, credentials or raw logs.

## 2026-12-25T17:28:30Z · Sustained continuous-versus-batch ABBA · public proxy only

**Routine observation.** All 12 bounded ABBA arms are complete; no Euler-Opt job is intentionally left running. Continuous replenishment had lower execution time and higher fixed-window proxy throughput than synchronized batching in every matched pair, but opposite-order drift and uncontrolled placement prevent automatic promotion. This is repeated-public-fixture evidence only, not net eligible production throughput. The absolute stop remains **2026-12-26T00:35:11Z (01:35:11 Zurich on 26 December)** or any earlier applicable limit.

### Protocol, controls, and independent reconstruction

**Director-order acknowledgement.** The active worker-scaling amendment is the public note pinned at `190317413350c98230bb23d1d1c8626ed0b16de71ec36233b8ea59d9269fd86d` (local public copy `.work/director-2026-12-25-worker-scaling.md`, SHA-256 `afd13f757fd7ed231af7c38c33b6305a9f394af58245e4c263bb252f54e7110f`). The bounded ABBA sequence actually began with job `26152715` at **2026-12-25T15:50:17Z**; this report records that start and its result. The continuous-integration amendment public copy has SHA-256 `9fff66e1642d94ad8be308bf749248621c276d36c5be7be16931ce5a71f3a1c0`, and the midnight-continuity copy has SHA-256 `b6a6b8e95c037341832289503d98944af2a0152c9424b1afdd499def6bfc8ae7`. Their original pilot clock, public-only scope, partition, and hard stop are unchanged.

All arms ran at clean revision `3f5404c08b4a71e1b7fe2de486b729347e5bd9bd` with 3,072 repeated executions of the same public Lean 4.19 fixture, one shared pool, a 210-second minimum execution span, and the fixed completion window `[first_claim+15s, first_claim+195s)`. Actual order at each width was **continuous→batch→batch→continuous (ABBA)**: 8 then 16 then 32 workers. Every submission used a fresh active+pending partition preflight, workers plus one coordinator CPU, 2,048 MiB per CPU, and a 45-minute limit; arms did not overlap.

Every arm passed 3,072/3,072 executions and 9,216 acceptance records with six unit controls, exact index coverage, `output_parity=true`, no holds, `execution_seconds>=210`, `sustained_requirement_met=true`, and a complete common window. Independent reconstruction matched every fixed-window count/rate, task wall/CPU summary, logical queue summary, child CPU sum, peak RSS, and arm-wide slot-busy fraction. At every index 0–3,071, the tuple `(stdout SHA-256, acceptance count, inductive members, hold, passed)` is identical across all 12 arms: **3,072/3,072 semantic tuples match**. This is not a claim that timing-dependent logs are byte-identical.

Matched input SHA-256 values: fixture `3b7f4d7c4dec5cfed8e0e3d4cfa81205d4b13e85ded9093b54da3d82ad6a2c98`; toolchain `55e97be96000b5e9e290c9e74482e5e317861499a5540353ce845471bded8cea`; Lean executable `92c3d35b5bfaa5e0fea413a775d504cf46cd95e1345df61c2274f76779e7e023`; elan launcher `e0f4b30b29c565625189744847dfef5f132b6322c5e452dbebfeae780c9749e5`; GNU time `7310b9b4c51a8f4d26c1af0da250f03a49ec8a8141033123e79196ad18f6c81b`; driver `c998b2b0181831ec6f6e547710238c9d76381426b279ec23d26c8da0a444b950`; sbatch `5fa637fdfda3a4d4ffb2b2b02e1b62bbe2f34a164187ba6f38b188654ef5c07e`; tests `d7c4ad57ca37d2531cf633fc5fd2cc8af2fadbc49e3b052b6e598d9d4619afaf`; expected stdout `448578134076325639e5e83f7b0e7783af38104002d2383d10e2d17bfbeebdfc`. The driver and sbatch hashes are unchanged from the sustained-driver implementation at `17b7b7016eb2a360e0478dc65bc7c1f045ee383a`; the newer pinned revision contains the separately reported contribution candidate.

All results remain proxies: `unique_input_identities=1`, `distinct_verified_matches=0`, `net_eligible_pairs=0`, `production_rate=null`, and `target_validated=false`. They do not measure distinct eligible pairs or satisfy the distinct-module, disjoint-holdout, target-toolchain, real-dispatch, admission, or authenticated-reload requirements. The 3,000 and 10,000 net eligible pairs/hour goals remain unmeasured.

### Actual ABBA sequence and fixed-window results

`Full` is submission timestamp through final receipt. Slurm elapsed has different boundaries and excludes pre-start queueing. `Arm busy` is independently reconstructed from merged task intervals over `(pool,slot)`; it is distinct from the driver’s persistent-worker-lifetime metric, which includes batch barriers as worker lifetime.

| Workers | Order | Arm | Job | Schedule | Round | Exec s | Full s | Slurm elapsed s | Window completions | Proxy/h | Arm busy | Slurm CPU s | Peak MiB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 8 | 1 | abba-8-continuous-a | 26152715 | continuous | forward | 506.267402 | 518.674745 | 522 | 1087 | 21740.000 | 0.9982 | 4698 | 905.207 |
| 8 | 2 | abba-8-batch-a | 26153309 | batch | forward | 685.462731 | 701.612466 | 703 | 800 | 16000.000 | 0.9174 | 6327 | 900.035 |
| 8 | 3 | abba-8-batch-b | 26154233 | batch | reverse | 725.657192 | 751.304016 | 742 | 754 | 15080.000 | 0.8887 | 6678 | 904.539 |
| 8 | 4 | abba-8-continuous-b | 26155981 | continuous | reverse | 581.198603 | 594.744712 | 600 | 947 | 18940.000 | 0.9983 | 5400 | 902.438 |
| 16 | 1 | abba-16-continuous-a | 26157067 | continuous | forward | 294.985523 | 320.664968 | 315 | 1886 | 37720.000 | 0.9966 | 5355 | 898.176 |
| 16 | 2 | abba-16-batch-a | 26157969 | batch | forward | 413.812204 | 432.775837 | 432 | 1360 | 27200.000 | 0.9137 | 7344 | 900.781 |
| 16 | 3 | abba-16-batch-b | 26158733 | batch | reverse | 415.259605 | 440.869685 | 457 | 1328 | 26560.000 | 0.8985 | 7769 | 898.336 |
| 16 | 4 | abba-16-continuous-b | 26159625 | continuous | reverse | 297.907373 | 318.905777 | 316 | 1878 | 37560.000 | 0.9973 | 5372 | 902.699 |
| 32 | 1 | abba-32-continuous-a | 26160053 | continuous | forward | 246.288744 | 268.096649 | 267 | 2327 | 46540.000 | 0.9954 | 8811 | 890.738 |
| 32 | 2 | abba-32-batch-a | 26160466 | batch | forward | 301.065497 | 321.180997 | 319 | 1856 | 37120.000 | 0.9049 | 10527 | 900.359 |
| 32 | 3 | abba-32-batch-b | 26160817 | batch | reverse | 275.764671 | 332.797239 | 295 | 2016 | 40320.000 | 0.9160 | 9735 | 912.352 |
| 32 | 4 | abba-32-continuous-b | 26161453 | continuous | reverse | 215.005587 | 234.909301 | 233 | 2591 | 51820.000 | 0.9955 | 7689 | 900.305 |

### Matched-pair and ABBA-mean contrasts

Execution speedup is `batch execution / continuous execution`; execution reduction is `1−continuous/batch`. Rate ratio is `continuous proxy rate / batch proxy rate`. ABBA-mean rows use the means of the two arms for each schedule, not the mean of pair ratios. Positive results are descriptive only; two pairs do not establish statistical significance or production causality.

| Workers | Contrast | Continuous exec s | Batch exec s | Exec speedup | Exec reduction | Continuous proxy/h | Batch proxy/h | Rate ratio | Rate uplift | Continuous busy | Batch busy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 8 | forward C→B | 506.267402 | 685.462731 | 1.3540 | 26.14% | 21740.000 | 16000.000 | 1.3587 | 35.87% | 0.9982 | 0.9174 |
| 8 | reverse B→C | 581.198603 | 725.657192 | 1.2486 | 19.91% | 18940.000 | 15080.000 | 1.2560 | 25.60% | 0.9983 | 0.8887 |
| 8 | ABBA arm means | 543.733003 | 705.559961 | 1.2976 | 22.94% | 20340.000 | 15540.000 | 1.3089 | 30.89% | 0.9982 | 0.9030 |
| 16 | forward C→B | 294.985523 | 413.812204 | 1.4028 | 28.72% | 37720.000 | 27200.000 | 1.3868 | 38.68% | 0.9966 | 0.9137 |
| 16 | reverse B→C | 297.907373 | 415.259605 | 1.3939 | 28.26% | 37560.000 | 26560.000 | 1.4142 | 41.42% | 0.9973 | 0.8985 |
| 16 | ABBA arm means | 296.446448 | 414.535904 | 1.3984 | 28.49% | 37640.000 | 26880.000 | 1.4003 | 40.03% | 0.9970 | 0.9061 |
| 32 | forward C→B | 246.288744 | 301.065497 | 1.2224 | 18.19% | 46540.000 | 37120.000 | 1.2538 | 25.38% | 0.9954 | 0.9049 |
| 32 | reverse B→C | 215.005587 | 275.764671 | 1.2826 | 22.03% | 51820.000 | 40320.000 | 1.2852 | 28.52% | 0.9955 | 0.9160 |
| 32 | ABBA arm means | 230.647165 | 288.415084 | 1.2505 | 20.03% | 49180.000 | 38720.000 | 1.2701 | 27.01% | 0.9955 | 0.9105 |

### Opposite-order variation

| Workers | Schedule | a exec s | b exec s | Execution delta b/a | a proxy/h | b proxy/h | Rate delta b/a |
|---|---|---|---|---|---|---|---|
| 8 | continuous | 506.267402 | 581.198603 | 14.80% | 21740.000 | 18940.000 | -12.88% |
| 8 | batch | 685.462731 | 725.657192 | 5.86% | 16000.000 | 15080.000 | -5.75% |
| 16 | continuous | 294.985523 | 297.907373 | 0.99% | 37720.000 | 37560.000 | -0.42% |
| 16 | batch | 413.812204 | 415.259605 | 0.35% | 27200.000 | 26560.000 | -2.35% |
| 32 | continuous | 246.288744 | 215.005587 | -12.70% | 46540.000 | 51820.000 | 11.35% |
| 32 | batch | 301.065497 | 275.764671 | -8.40% | 37120.000 | 40320.000 | 8.62% |

### Task tails and logical queueing

Continuous arms enqueue all 3,072 logical tasks at arm start; batch arms enqueue one worker-sized batch at a time. Therefore logical queue length and wait are scheduling diagnostics, not directly comparable production queue measurements. Percentiles use the driver’s nearest-rank definition and were independently recomputed.

| Job | Wall med | p95 | p99 | max | CPU med | p95 | p99 | max | Queue mean | max | Wait med | p95 | max |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 26152715 | 1.293174 | 1.461938 | 1.563483 | 6.619091 | 0.84 | 0.92 | 0.98 | 1.67 | 1558.228 | 3072 | 256.903824 | 480.673115 | 505.165688 |
| 26153309 | 1.627856 | 1.786092 | 1.896385 | 5.405540 | 1.15 | 1.25 | 1.29 | 1.76 | 0.111 | 8 | 0.022471 | 0.061219 | 0.117436 |
| 26154233 | 1.654323 | 1.935351 | 2.048794 | 2.339955 | 1.10 | 1.22 | 1.27 | 1.33 | 0.102 | 8 | 0.021714 | 0.062867 | 0.103000 |
| 26155981 | 1.510140 | 1.634488 | 1.709060 | 1.963365 | 1.09 | 1.20 | 1.26 | 1.37 | 1534.123 | 3072 | 290.852183 | 551.472112 | 579.889515 |
| 26157067 | 1.534876 | 1.707846 | 1.800420 | 2.560002 | 0.96 | 1.06 | 1.11 | 1.28 | 1533.336 | 3072 | 146.642977 | 277.890196 | 293.751553 |
| 26157969 | 1.926308 | 2.106853 | 2.262891 | 7.253623 | 1.05 | 1.13 | 1.17 | 2.14 | 0.358 | 16 | 0.047421 | 0.095479 | 0.196019 |
| 26158733 | 1.924588 | 2.130283 | 2.348020 | 2.990299 | 1.08 | 1.24 | 1.33 | 1.40 | 0.339 | 16 | 0.044554 | 0.092626 | 0.209495 |
| 26159625 | 1.545439 | 1.712743 | 1.794110 | 6.847148 | 0.87 | 0.95 | 0.97 | 1.88 | 1569.888 | 3072 | 154.155454 | 282.447963 | 296.786591 |
| 26160053 | 2.483297 | 3.009377 | 9.052004 | 9.570146 | 1.04 | 1.19 | 2.66 | 2.82 | 1557.995 | 3072 | 122.936168 | 233.448248 | 244.681864 |
| 26160466 | 2.779440 | 2.967870 | 8.537149 | 8.756581 | 1.23 | 1.28 | 2.58 | 2.70 | 1.124 | 32 | 0.095330 | 0.256053 | 0.309556 |
| 26160817 | 2.526565 | 2.893640 | 8.325431 | 8.552092 | 1.20 | 1.27 | 2.38 | 2.57 | 1.118 | 32 | 0.088279 | 0.227986 | 0.275366 |
| 26161453 | 2.324109 | 2.486918 | 2.867203 | 3.294355 | 1.16 | 1.22 | 1.24 | 1.31 | 1525.653 | 3072 | 106.522328 | 203.218104 | 213.109924 |

### Arm-wide idle and batch barriers

`Within-batch idle` sums, over each synchronized batch, `workers×batch span−sum(task claim→finish intervals)`; it includes barrier/tail idle within the batch. `Between/edge idle` is the remainder of arm-wide idle, including inter-batch gaps and arm edges. For continuous arms, within-batch idle is zero by definition and all idle is between/edge. These are synthetic slot-accounting diagnostics, not a direct measure of production worker process lifetime.

| Job | Schedule | Slots | Busy min | mean | max | Arm idle | Within-batch idle | Between/edge idle | Batches | Batch min | mean | max |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 26152715 | continuous | 8 | 0.9975 | 0.9982 | 0.9995 | 0.18% | 0.00% | 0.18% | 0 | — | — | — |
| 26153309 | batch | 8 | 0.9133 | 0.9174 | 0.9227 | 8.26% | 8.21% | 0.05% | 384 | 8.0 | 8.0 | 8.0 |
| 26154233 | batch | 8 | 0.8774 | 0.8887 | 0.8984 | 11.13% | 11.08% | 0.05% | 384 | 8.0 | 8.0 | 8.0 |
| 26155981 | continuous | 8 | 0.9974 | 0.9983 | 0.9996 | 0.17% | 0.00% | 0.17% | 0 | — | — | — |
| 26157067 | continuous | 16 | 0.9953 | 0.9966 | 0.9993 | 0.34% | 0.00% | 0.34% | 0 | — | — | — |
| 26157969 | batch | 16 | 0.9077 | 0.9137 | 0.9192 | 8.63% | 8.58% | 0.05% | 192 | 16.0 | 16.0 | 16.0 |
| 26158733 | batch | 16 | 0.8924 | 0.8985 | 0.9057 | 10.15% | 10.10% | 0.05% | 192 | 16.0 | 16.0 | 16.0 |
| 26159625 | continuous | 16 | 0.9955 | 0.9973 | 0.9995 | 0.27% | 0.00% | 0.27% | 0 | — | — | — |
| 26160053 | continuous | 32 | 0.9923 | 0.9954 | 0.9989 | 0.46% | 0.00% | 0.46% | 0 | — | — | — |
| 26160466 | batch | 32 | 0.8836 | 0.9049 | 0.9157 | 9.51% | 9.45% | 0.05% | 96 | 32.0 | 32.0 | 32.0 |
| 26160817 | batch | 32 | 0.8970 | 0.9160 | 0.9275 | 8.40% | 8.35% | 0.05% | 96 | 32.0 | 32.0 | 32.0 |
| 26161453 | continuous | 32 | 0.9901 | 0.9955 | 0.9993 | 0.45% | 0.00% | 0.45% | 0 | — | — | — |

### Stage costs and full accounting

| Job | Submission→allocation s | Wrapper | Setup | Startup | Execution | Drain | Reconcile | Full receipt s | Slurm elapsed s | Child CPU s | Coordinator CPU s | Slurm CPU s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 26152715 | 11 | 0.765426 | 0.595258 | 0.006376 | 506.267402 | 0.001312 | 0.038964 | 518.674745 | 522 | 2609.67 | 10.88 | 4698 |
| 26153309 | 14 | 1.581026 | 0.514056 | 0.002797 | 685.462731 | 0.000844 | 0.051006 | 701.612466 | 703 | 3513.70 | 11.50 | 6327 |
| 26154233 | 25 | 0.319715 | 0.268575 | 0.003182 | 725.657192 | 0.001254 | 0.054073 | 751.304016 | 742 | 3402.08 | 12.61 | 6678 |
| 26155981 | 12 | 1.168839 | 0.311184 | 0.008572 | 581.198603 | 0.001070 | 0.056440 | 594.744712 | 600 | 3346.76 | 11.93 | 5400 |
| 26157067 | 24 | 1.300701 | 0.331206 | 0.008551 | 294.985523 | 0.001123 | 0.037857 | 320.664968 | 315 | 2956.87 | 10.89 | 5355 |
| 26157969 | 18 | 0.346184 | 0.563488 | 0.002730 | 413.812204 | 0.001390 | 0.049836 | 432.775837 | 432 | 3260.29 | 10.86 | 7344 |
| 26158733 | 23 | 2.300406 | 0.251349 | 0.002487 | 415.259605 | 0.001118 | 0.054709 | 440.869685 | 457 | 3351.77 | 10.60 | 7769 |
| 26159625 | 19 | 1.449110 | 0.499884 | 0.006380 | 297.907373 | 0.000956 | 0.042066 | 318.905777 | 316 | 2692.41 | 11.72 | 5372 |
| 26160053 | 20 | 1.193934 | 0.556832 | 0.008858 | 246.288744 | 0.001724 | 0.046551 | 268.096649 | 267 | 3271.89 | 14.47 | 8811 |
| 26160466 | 18 | 1.467624 | 0.577481 | 0.003185 | 301.065497 | 0.001686 | 0.065516 | 321.180997 | 319 | 3831.94 | 11.99 | 10527 |
| 26160817 | 55 | 1.412114 | 0.554353 | 0.003212 | 275.764671 | 0.001300 | 0.061583 | 332.797239 | 295 | 3753.48 | 11.26 | 9735 |
| 26161453 | 19 | 0.534537 | 0.300035 | 0.008901 | 215.005587 | 0.001619 | 0.058617 | 234.909301 | 233 | 3528.24 | 12.91 | 7689 |

The 12 new arms add **85705 Slurm batch CPU-seconds**. Together with the previously recorded 57,138, the pilot total is **142843 Slurm batch CPU-seconds**. `sacct -X CPUTimeRaw` is already aggregate batch CPU time: it is not multiplied by allocation width and `extern` is not added separately. Child and coordinator CPU are separate diagnostics. Local controls and model cost remain unmetered. No automatic retry or production job control occurred.

### Fresh partition preflight

| Arm | Observed UTC | Production CPU | Production MiB | E-Opt CPU | E-Opt MiB | Combined CPU | Combined MiB | Reservation |
|---|---|---|---|---|---|---|---|---|
| abba-8-continuous-a | 2026-12-25T15:50:16.012226+00:00 | 7 | 41472 | 9 | 18432 | 16 | 59904 | No reservations in the system |
| abba-8-batch-a | 2026-12-25T15:59:35.421078+00:00 | 86 | 688640 | 9 | 18432 | 95 | 707072 | No reservations in the system |
| abba-8-batch-b | 2026-12-25T16:11:49.019810+00:00 | 7 | 41472 | 9 | 18432 | 16 | 59904 | No reservations in the system |
| abba-8-continuous-b | 2026-12-25T16:24:44.269673+00:00 | 80 | 625152 | 9 | 18432 | 89 | 643584 | No reservations in the system |
| abba-16-continuous-a | 2026-12-25T16:35:14.958921+00:00 | 9 | 49664 | 17 | 34816 | 26 | 84480 | No reservations in the system |
| abba-16-batch-a | 2026-12-25T16:41:08.674044+00:00 | 9 | 49664 | 17 | 34816 | 26 | 84480 | No reservations in the system |
| abba-16-batch-b | 2026-12-25T16:48:51.392528+00:00 | 34 | 254464 | 17 | 34816 | 51 | 289280 | No reservations in the system |
| abba-16-continuous-b | 2026-12-25T16:57:05.906133+00:00 | 7 | 41472 | 17 | 34816 | 24 | 76288 | No reservations in the system |
| abba-32-continuous-a | 2026-12-25T17:02:48.677739+00:00 | 47 | 363008 | 33 | 67584 | 80 | 430592 | No reservations in the system |
| abba-32-batch-a | 2026-12-25T17:07:56.494135+00:00 | 65 | 516608 | 33 | 67584 | 98 | 584192 | No reservations in the system |
| abba-32-batch-b | 2026-12-25T17:13:55.170122+00:00 | 68 | 535040 | 33 | 67584 | 101 | 602624 | No reservations in the system |
| abba-32-continuous-b | 2026-12-25T17:20:06.897002+00:00 | 39 | 303616 | 33 | 67584 | 72 | 371200 | No reservations in the system |

Every request stayed within Euler-Opt 64 CPUs/244,140 MiB, production 192 CPUs/732,421 MiB, and combined 256 CPUs/1,048,576 MiB. Zero GPU and no borrowing were used. Only aggregate counts are published; production job details remain outside Git.

### Related contribution differential and target blocker

The separately pinned contribution-classification reuse candidate remains at report `3f5404c08b4a71e1b7fe2de486b729347e5bd9bd`. Additional differential verification loaded the baseline module from Git object `85aa084` and compared it with the candidate: **44 identical test identities passed under both versions**, with no failures, errors, or skips. Shared test-ID SHA-256 is `098824333b89be7bd00ff485b2844532fda113ab3c7698d0b18751952f3b8a2d`; analysis `.work/eopt-differential-analysis.json` SHA-256 is `130c5d00582053333247edfd339b72e9ad74c851ae25915a525c338a2ed605f3`.

**Codex Euler review received; candidate withheld.** At the 2026-12-25T17:26:40Z safe-point fetch, production branch `origin/lvr-formalmath-euler` had advanced through `47ed2d7bef15e870a24939df7e0ea1210a2b63b9`. Its public report `2fef847d08479f137124cbc03ee6b0c9100a2ade` says Codex tested classification reuse on two disjoint production batches in opposite orders: both implementations agreed on every decision, hold, and attachment, but baseline comparison-stage totals were 14.786 and 4.151 seconds versus 15.740 and 3.921 seconds with reuse, **3.8% slower across both batches**. Codex directed keeping the current production path. The synthetic speedup is therefore not confirmed in production; no further candidate tuning or adoption is claimed, and production was not changed.

A fresh target recheck at **2026-12-25T17:25:31Z** found only Lean `v4.15.0`, `v4.19.0`, `v4.33.1`, and `v4.35.0`; default Lean remains 4.19.0 commit `6caaee842e94`, and no `lakefile.*` or `lake-manifest.json` was found at max depth 2. Required Lean **4.37.0-rc2** and Mathlib `0c200c9b54fe785fbaeea52be8f47c60245788bc` remain unavailable. Nothing was installed; compiled/indexed target replay remains blocked. Recheck record `.work/eopt-target-recheck-abba.txt` SHA-256 is `ecefeb05e2331f10820e43f72993b1773c8b0b10010994cdddd8d02eddcca014`. Codex separately carries resolver ordering/role parity on the pinned target as outstanding; the public 35 order holds are correctness fixtures, not speed evidence, and later public reports describe 131 same-command ancestry-ordering occurrences still held. No private material was accessed for this report.

### Decision, limitations, reproduction, and rollback

- All six matched pairs favor continuous replenishment on both descriptive metrics: **True**. ABBA-mean proxy-rate ratios at 8/16/32 workers are 1.3089/1.4003/1.2701; corresponding execution speedups are 1.2976/1.3984/1.2505. Batch barriers coincide with lower arm-wide task-slot busy fractions, but placement, contention, cache, and I/O effects are not independently controlled.
- Opposite-order variation is material, including the 8-worker continuous pair and both 32-worker schedules. The final 32-worker continuous arm met the 210-second minimum at 215.005587 seconds, but with limited margin. These results support only a bounded continuous-replenishment candidate for further public confirmation; they do not justify a production width, deployment, or adoption decision.
- **The production barrier is different.** Codex Euler’s public coordination reports eight production workers, one isolated process per module with queries grouped together, and a barrier after 48 modules. The public batch arms instead synchronize every 8, 16, or 32 repeated fixture tasks; continuous arms have no batch barrier. Neither arm reproduces the production 48-module boundary, real dispatch lifetime, or target environment. Current production width and launchers remain unchanged pending matched target evidence and production parity.
- The director order’s separate 48-module startup/straggler control, sustained 1×/2×/4× weak scaling, and shared-32-versus-four-pools-of-8 comparison remain incomplete; earlier versions were short exploratory proxies. Distinct-source, cold/warm-cache, disjoint-holdout, target Lean/Mathlib, kernel replay, rights/F2/screening, authenticated reload, and net distinct eligible-pair validation also remain open. These are the next authorized public diagnostics; Codex Euler retains production, integration, admission, deployment, and rollback.

Reproduce any row at a clean checkout of `3f5404c08b4a71e1b7fe2de486b729347e5bd9bd` after fresh active+pending partition accounting:

```bash
EOPT_ROOT=<dedicated-public-clone> \
EOPT_REVISION=3f5404c08b4a71e1b7fe2de486b729347e5bd9bd \
EOPT_WORKERS=<8-or-16-or-32> EOPT_SCHEDULE=<continuous-or-batch> EOPT_TASKS=3072 EOPT_POOLS=1 \
EOPT_ARM=<arm-from-table> EOPT_ROUND=<forward-or-reverse> \
EOPT_SUSTAINED_SECONDS=210 EOPT_STEADY_START_SECONDS=15 EOPT_STEADY_WINDOW_SECONDS=180 \
EOPT_SUBMITTED_UTC=$(date -u +%s) \
sbatch --export=ALL --cpus-per-task=<workers+1> --job-name=eopt-scaling-abba-<label> \
  <dedicated-public-clone>/scripts/efast_ii_scaling.sbatch
```

Use the actual ABBA order and do not edit the checkout while pinned jobs are active. This is a log-only report and changes no executable patch. **Rollback:** no production change was made. On an integration branch, revert only the sustained-driver implementation `17b7b7016eb2a360e0478dc65bc7c1f045ee383a` to restore the preceding driver, or the applicable contribution commit `e552cce3317f48469a47a9dbdd14a2c89f802cc5` / `85926cedc93dd50e78bf762b65c5d5d04ef6f0e3` to restore its baseline; rerun all relevant controls independently. Do not revert frozen holdouts or rewrite pushed evidence.

### Receipt appendix

| Job | Arm | Round | OK | Passed | Acceptance | Parity | Holds | Window count | State | CPU s | Receipt bytes | Receipt SHA-256 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 26152715 | abba-8-continuous-a | forward | True | 3072/3072 | 9216 | True | {} | 1087 | COMPLETED | 4698 | 2623784 | 24a8e2fd7b5f97e11366d7ef177f162bd3e7a3bbfec5daf29e254176fcb0db9f |
| 26153309 | abba-8-batch-a | forward | True | 3072/3072 | 9216 | True | {} | 800 | COMPLETED | 6327 | 2626077 | 937234195303d40ccb12bd652e4a587154cf65154bfb09997a95b5c56ab0019f |
| 26154233 | abba-8-batch-b | reverse | True | 3072/3072 | 9216 | True | {} | 754 | COMPLETED | 6678 | 2626274 | 46536f8e53b45aed572f3a80cee5e0acc9371ff7ff3e323075b6db76d10509ef |
| 26155981 | abba-8-continuous-b | reverse | True | 3072/3072 | 9216 | True | {} | 947 | COMPLETED | 5400 | 2623746 | 0c3d5a86e1c9c3f11d3c683a9d7506172942408ee364a5c8064b7c36d8dfd5a9 |
| 26157067 | abba-16-continuous-a | forward | True | 3072/3072 | 9216 | True | {} | 1886 | COMPLETED | 5355 | 2623814 | 7ecf7e8c28c0b39acbcb07323edd08336689e1b97eb465216b81a9cf43781f49 |
| 26157969 | abba-16-batch-a | forward | True | 3072/3072 | 9216 | True | {} | 1360 | COMPLETED | 7344 | 2625654 | bc0b53d0cd13f83d73d037dba87f30681ea79c5fe6ab4ea00600297bc6b1a289 |
| 26158733 | abba-16-batch-b | reverse | True | 3072/3072 | 9216 | True | {} | 1328 | COMPLETED | 7769 | 2625205 | b20bf32873df1ee941b7c085c722e4c5903240f8d22d99f4db835bf8689e7d99 |
| 26159625 | abba-16-continuous-b | reverse | True | 3072/3072 | 9216 | True | {} | 1878 | COMPLETED | 5372 | 2624452 | fd78f19b2d17185e382445f67694fcd9d5839736d560053433e8376270d29a9e |
| 26160053 | abba-32-continuous-a | forward | True | 3072/3072 | 9216 | True | {} | 2327 | COMPLETED | 8811 | 2625191 | 68e4802e0cd3def252d399ebeb1fb94b3f624708121249284e8fe711028599ed |
| 26160466 | abba-32-batch-a | forward | True | 3072/3072 | 9216 | True | {} | 1856 | COMPLETED | 10527 | 2622846 | ad2481f15675e715b3f93ac460c906e5053c50d4b4fa2cf722ab258639dbe27b |
| 26160817 | abba-32-batch-b | reverse | True | 3072/3072 | 9216 | True | {} | 2016 | COMPLETED | 9735 | 2622177 | 7fe73662bd58919961f692dcaaced9ce4cb7c2642dd077380b56b4bd0a1022e6 |
| 26161453 | abba-32-continuous-b | reverse | True | 3072/3072 | 9216 | True | {} | 2591 | COMPLETED | 7689 | 2624127 | 9fa7ce37ba0a7cc359aff3caf379dc6f01974b869de7c3682a60d28ac2d5c1d4 |

## 2026-12-25T18:22:19Z · 48-task controls and sustained weak scaling · public proxies only

**Routine observation.** The separate new-revision calibration, twelve short 48-task controls, and six sustained weak-scaling arms are complete; no Euler-Opt job is intentionally left running. All outputs match and no holds occurred. Weak scaling is below ideal and opposite-order drift is material, so no width or scheduler is promoted. The original stop remains **2026-12-26T00:35:11Z (01:35:11 Zurich on 26 December)** or any earlier applicable limit.

### Implementation, protocol, and independent controls

Implementation `5a3f02830f12c2d0e9e9c96968f6a8d402adaa8e` is independently selectable from log report `3ea0890586ef7f00fb288f9d938fdbf214233a3f`. It changes only the validated per-arm task ceiling from 4,096 to 8,192 and adds 6,144-task acceptance/8,193-task rejection controls; scheduling, verification, and timing logic are unchanged. Six lightweight controls passed locally with `PYTHONPATH=src python3 -B -m unittest discover -s tests -p test_efast_ii_scaling.py -v`, plus `bash -n scripts/efast_ii_scaling.sbatch` and `git diff --check`; the same six controls passed inside every job.

The separate calibration job `26162986` actually started the new-revision sequence at **2026-12-25T17:29:52+00:00** and passed 64/64 executions, 192 acceptance records, output parity, and no holds. It is not included in either comparison. Every later submission used a fresh active+pending preflight, workers plus one coordinator CPU, 2,048 MiB per CPU, a 45-minute limit, and no overlapping Euler-Opt arm. No automatic retry occurred.

The 48-task arms are **short exploratory startup/straggler controls**, not sustained evidence: they use the legacy 10%-trimmed service interval and zero sustained minimum. Actual order was forward 8C→8B→16C→16B→32C→32B, then reverse 32B→32C→16B→16C→8B→8C. The sustained weak arms use continuous replenishment, one pool, 192 repeated tasks per worker (1,536/3,072/6,144 at 8/16/32), a 210-second minimum, and fixed window `[first_claim+15s,first_claim+195s)`. Actual order was forward 8→16→32 then reverse 32→16→8.

Every arm has exact index coverage, expected per-task acceptance shape, six controls, `output_parity=true`, and no holds. Independent reconstruction matched task summaries, logical queues, child CPU, peak RSS, slot utilization, and every sustained fixed-window count/rate. Across all 19 receipts, every shared index has exactly one `(stdout SHA-256, acceptance count, inductive members, hold, passed)` tuple; the union covers indices 0–6,143 and all 48-task control indices match the corresponding weak/calibration tuples. Timing-dependent logs are not claimed byte-identical.

Matched inputs: fixture `3b7f4d7c4dec5cfed8e0e3d4cfa81205d4b13e85ded9093b54da3d82ad6a2c98`; toolchain `55e97be96000b5e9e290c9e74482e5e317861499a5540353ce845471bded8cea`; Lean `92c3d35b5bfaa5e0fea413a775d504cf46cd95e1345df61c2274f76779e7e023`; elan `e0f4b30b29c565625189744847dfef5f132b6322c5e452dbebfeae780c9749e5`; GNU time `7310b9b4c51a8f4d26c1af0da250f03a49ec8a8141033123e79196ad18f6c81b`; driver `f8b628c16b3377401c713dfd116e58d787ef1d1f27ebd2c22c63d30b34af2b11`; sbatch `5fa637fdfda3a4d4ffb2b2b02e1b62bbe2f34a164187ba6f38b188654ef5c07e`; tests `9b59f9deb69faef00b8eab589a0339b35b5d8c53e9552c7a5d18d1a1e42fb38d`; expected stdout `448578134076325639e5e83f7b0e7783af38104002d2383d10e2d17bfbeebdfc`. The driver/test hashes changed only for the bounded ceiling patch.

All results remain repeated-public-fixture proxies: `unique_input_identities=1`, `distinct_verified_matches=0`, `net_eligible_pairs=0`, `production_rate=null`, and `target_validated=false`. Equivalent-shard source-mix rotation, distinct modules, disjoint holdout, target Lean 4.37.0-rc2/Mathlib, real 48-module dispatch, and net eligible rates remain unresolved. The 3,000 and 10,000 net eligible pairs/hour goals are unmeasured.

### Short 48-task startup/straggler controls — exploratory only

`Full-span proxy/h` is 48 divided by first-claim→last-finish execution time; `Trimmed proxy/h` is the receipt’s legacy 40-task trimmed-interval rate. `T8/Tp` uses execution time within the same schedule and round. These short rates include startup and final stragglers and are not comparable to the sustained 180-second window.

| Order | Arm | Job | Exec s | Full-span proxy/h | Trimmed proxy/h | T8/Tp | Full s | Slurm s | CPU s |
|---|---|---|---|---|---|---|---|---|---|
| 1 | control48-8-continuous-a | 26163054 | 11.380877 | 15183.364 | 12773.569 | 1.0000 | 33.741101 | 16 | 144 |
| 2 | control48-8-batch-a | 26163204 | 13.023660 | 13268.159 | 11129.580 | 1.0000 | 37.489517 | 24 | 216 |
| 3 | control48-16-continuous-a | 26163290 | 11.151475 | 15495.709 | 12982.102 | 1.0206 | 47.611687 | 20 | 340 |
| 4 | control48-16-batch-a | 26163390 | 12.966385 | 13326.768 | 11483.834 | 1.0044 | 53.425535 | 19 | 323 |
| 5 | control48-32-continuous-a | 26163530 | 10.015663 | 17252.977 | 14463.809 | 1.1363 | 47.322149 | 16 | 528 |
| 6 | control48-32-batch-a | 26163660 | 11.389663 | 15171.651 | 12670.344 | 1.1435 | 50.843616 | 19 | 627 |
| 7 | control48-32-batch-b | 26163763 | 10.654355 | 16218.719 | 13548.027 | 1.1928 | 41.074337 | 18 | 594 |
| 8 | control48-32-continuous-b | 26163929 | 8.589690 | 20117.141 | 16866.672 | 1.4420 | 38.189132 | 17 | 561 |
| 9 | control48-16-batch-b | 26164009 | 11.674357 | 14801.672 | 12378.049 | 1.0886 | 34.666106 | 21 | 357 |
| 10 | control48-16-continuous-b | 26164093 | 11.162126 | 15480.922 | 13085.644 | 1.1096 | 36.823450 | 19 | 323 |
| 11 | control48-8-batch-b | 26164168 | 12.708387 | 13597.320 | 11416.387 | 1.0000 | 35.299946 | 21 | 189 |
| 12 | control48-8-continuous-b | 26164234 | 12.385961 | 13951.280 | 11739.926 | 1.0000 | 33.120077 | 19 | 171 |

| Job | Startup s | Post-last drain s | Wall p99 | max | Tasks/slot min | max | Final batch | Arm idle | Batch sizes |
|---|---|---|---|---|---|---|---|---|---|
| 26163054 | 0.000488 | 0.001144 | 5.164931 | 5.164931 | 6 | 6 | — | 0.81% | [] |
| 26163204 | 0.000648 | 0.000977 | 5.432807 | 5.432807 | 6 | 6 | 8.0 | 5.03% | [8,8,8,8,8,8] |
| 26163290 | 0.000830 | 0.001057 | 7.136514 | 7.136514 | 3 | 3 | — | 1.86% | [] |
| 26163390 | 0.000974 | 0.001848 | 6.929173 | 6.929173 | 3 | 3 | 16.0 | 16.84% | [16,16,16] |
| 26163530 | 0.000645 | 0.001720 | 8.414368 | 8.414368 | 1 | 2 | — | 9.50% | [] |
| 26163660 | 0.000974 | 0.001365 | 9.164395 | 9.164395 | 1 | 2 | 16.0 | 11.19% | [32,16] |
| 26163763 | 0.000766 | 0.001514 | 8.866881 | 8.866881 | 1 | 2 | 16.0 | 10.02% | [32,16] |
| 26163929 | 0.000503 | 0.001240 | 7.371963 | 7.371963 | 1 | 2 | — | 8.60% | [] |
| 26164009 | 0.000854 | 0.001312 | 7.628559 | 7.628559 | 3 | 3 | 16.0 | 2.62% | [16,16,16] |
| 26164093 | 0.001004 | 0.001325 | 7.085885 | 7.085885 | 3 | 3 | — | 2.20% | [] |
| 26164168 | 0.000579 | 0.001172 | 5.702865 | 5.702865 | 6 | 6 | 8.0 | 3.82% | [8,8,8,8,8,8] |
| 26164234 | 0.000747 | 0.000942 | 5.698065 | 5.698065 | 6 | 6 | — | 0.89% | [] |

`Post-last drain` is the driver’s small interval after the final task, not the full final-straggler tail. Task maxima, per-slot counts, final partial batches, and full-span execution expose that tail. At 32 workers the batch arms have sizes 32+16; continuous arms dynamically distribute 48 tasks over 32 slots.

| Workers | Schedule | Execution delta b/a | Full-span rate delta | Trimmed rate delta |
|---|---|---|---|---|
| 8 | continuous | 8.83% | -8.11% | -8.09% |
| 8 | batch | -2.42% | 2.48% | 2.58% |
| 16 | continuous | 0.10% | -0.10% | 0.80% |
| 16 | batch | -9.96% | 11.07% | 7.79% |
| 32 | continuous | -14.24% | 16.60% | 16.61% |
| 32 | batch | -6.46% | 6.90% | 6.93% |

### Sustained 1×/2×/4× weak scaling

Each worker receives 192 repeated tasks, so ideal weak execution time is constant and ideal proxy `Rp/R8` is `p/8`. `T8/Tp` near 1 and proxy efficiency `(Rp/R8)/(p/8)` near 1 would support ideal weak scaling. Eligible Rp/R8 and eligible efficiency are undefined because distinct verified matches are zero. `Post-window tail` is last finish minus the common-window upper offset; it is distinct from the driver’s small post-last drain interval.

| Order | Arm | Job | Tasks | Exec s | Window completions | Proxy/h | T8/Tp | Proxy Rp/R8 | Proxy efficiency | Post-window tail s | Full s | Slurm s | CPU s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | weak-8-a | 26164331 | 1536 | 247.027401 | 1135 | 22700.000 | 1.0000 | 1.0000 | 1.0000 | 52.027401 | 268.427475 | 281 | 2529 |
| 2 | weak-16-a | 26164843 | 3072 | 344.720196 | 1612 | 32240.000 | 0.7166 | 1.4203 | 0.7101 | 149.720196 | 364.431301 | 362 | 6154 |
| 3 | weak-32-a | 26165471 | 6144 | 361.303296 | 3135 | 62700.000 | 0.6837 | 2.7621 | 0.6905 | 166.303296 | 391.155949 | 392 | 12936 |
| 4 | weak-32-b | 26166096 | 6144 | 420.878851 | 2663 | 53260.000 | 0.5770 | 2.2722 | 0.5680 | 225.878851 | 458.284257 | 454 | 14982 |
| 5 | weak-16-b | 26166784 | 3072 | 320.662778 | 1783 | 35660.000 | 0.7573 | 1.5213 | 0.7607 | 125.662778 | 335.823417 | 343 | 5831 |
| 6 | weak-8-b | 26167351 | 1536 | 242.843561 | 1172 | 23440.000 | 1.0000 | 1.0000 | 1.0000 | 47.843562 | 266.021070 | 254 | 2286 |

| Workers | Forward exec s | Reverse exec s | Execution delta b/a | Forward proxy/h | Reverse proxy/h | Rate delta b/a | Mean exec s | Mean proxy/h |
|---|---|---|---|---|---|---|---|---|
| 8 | 247.027401 | 242.843561 | -1.69% | 22700.000 | 23440.000 | 3.26% | 244.935481 | 23070.000 |
| 16 | 344.720196 | 320.662778 | -6.98% | 32240.000 | 35660.000 | 10.61% | 332.691487 | 33950.000 |
| 32 | 361.303296 | 420.878851 | 16.49% | 62700.000 | 53260.000 | -15.06% | 391.091073 | 57980.000 |

### Sustained task tails, queues, and slot utilization

| Job | Wall med | p95 | p99 | max | CPU med | p95 | max | Queue mean | max | Wait med | max | Arm busy | Arm idle | Peak MiB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 26164331 | 1.242040 | 1.466980 | 1.637840 | 5.721783 | 0.87 | 1.07 | 1.85 | 786.201 | 1536 | 127.404656 | 245.944537 | 0.9977 | 0.23% | 904.539 |
| 26164843 | 1.833562 | 1.980830 | 2.065776 | 2.480587 | 1.13 | 1.18 | 1.27 | 1529.563 | 3072 | 171.152212 | 343.300608 | 0.9971 | 0.29% | 897.836 |
| 26165471 | 1.910150 | 2.026207 | 2.099361 | 8.404745 | 0.90 | 0.95 | 2.69 | 3101.656 | 6144 | 182.157837 | 359.909402 | 0.9979 | 0.21% | 887.629 |
| 26166096 | 2.211406 | 2.367344 | 2.540595 | 8.825203 | 0.93 | 0.98 | 2.54 | 3114.535 | 6144 | 213.679018 | 418.865874 | 0.9980 | 0.20% | 892.711 |
| 26166784 | 1.668312 | 1.822636 | 1.939160 | 6.796399 | 0.93 | 1.01 | 1.98 | 1542.769 | 3072 | 160.142457 | 319.439184 | 0.9970 | 0.30% | 901.801 |
| 26167351 | 1.231414 | 1.374608 | 1.488603 | 6.533103 | 0.81 | 0.90 | 1.70 | 773.031 | 1536 | 121.358290 | 241.709642 | 0.9985 | 0.15% | 898.555 |

### Stage costs and full accounting

| Job | Arm | Submission→allocation s | Wrapper | Setup | Startup | Execution | Drain | Reconcile | Full receipt s | Slurm elapsed s | Child CPU s | Coordinator CPU s | Slurm CPU s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 26162986 | weak-calibration-8 | 15 | 0.719329 | 0.526917 | 0.001033 | 15.723943 | 0.001017 | 0.001414 | 31.973658 | 22 | 69.49 | 0.32 | 198 |
| 26163054 | control48-8-continuous-a | 21 | 0.896770 | 0.460680 | 0.000488 | 11.380877 | 0.001144 | 0.001137 | 33.741101 | 16 | 43.56 | 0.24 | 144 |
| 26163204 | control48-8-batch-a | 23 | 0.968449 | 0.495017 | 0.000648 | 13.023660 | 0.000977 | 0.000761 | 37.489517 | 24 | 47.03 | 0.25 | 216 |
| 26163290 | control48-16-continuous-a | 35 | 0.889435 | 0.567778 | 0.000830 | 11.151475 | 0.001057 | 0.001108 | 47.611687 | 20 | 71.04 | 0.28 | 340 |
| 26163390 | control48-16-batch-a | 39 | 0.872315 | 0.583159 | 0.000974 | 12.966385 | 0.001848 | 0.000851 | 53.425535 | 19 | 66.84 | 0.36 | 323 |
| 26163530 | control48-32-continuous-a | 36 | 0.835965 | 0.466839 | 0.000645 | 10.015663 | 0.001720 | 0.001312 | 47.322149 | 16 | 102.27 | 0.26 | 528 |
| 26163660 | control48-32-batch-a | 38 | 0.867887 | 0.582512 | 0.000974 | 11.389663 | 0.001365 | 0.001209 | 50.843616 | 19 | 110.74 | 0.28 | 627 |
| 26163763 | control48-32-batch-b | 29 | 0.909934 | 0.506511 | 0.000766 | 10.654355 | 0.001514 | 0.001252 | 41.074337 | 18 | 108.06 | 0.24 | 594 |
| 26163929 | control48-32-continuous-b | 28 | 1.158247 | 0.438550 | 0.000503 | 8.589690 | 0.001240 | 0.000897 | 38.189132 | 17 | 74.33 | 0.19 | 561 |
| 26164009 | control48-16-batch-b | 22 | 0.469913 | 0.518399 | 0.000854 | 11.674357 | 0.001312 | 0.001268 | 34.666106 | 21 | 68.22 | 0.26 | 357 |
| 26164093 | control48-16-continuous-b | 24 | 1.094082 | 0.563731 | 0.001004 | 11.162126 | 0.001325 | 0.001178 | 36.823450 | 19 | 74.56 | 0.30 | 323 |
| 26164168 | control48-8-batch-b | 21 | 1.078035 | 0.510438 | 0.000579 | 12.708387 | 0.001172 | 0.001330 | 35.299946 | 21 | 44.25 | 0.26 | 189 |
| 26164234 | control48-8-continuous-b | 20 | 0.255572 | 0.475777 | 0.000747 | 12.385961 | 0.000942 | 0.001073 | 33.120077 | 19 | 45.40 | 0.24 | 171 |
| 26164331 | weak-8-a | 20 | 0.907001 | 0.470821 | 0.003476 | 247.027401 | 0.001033 | 0.017740 | 268.427475 | 281 | 1372.44 | 5.82 | 2529 |
| 26164843 | weak-16-a | 18 | 1.345264 | 0.296661 | 0.008726 | 344.720196 | 0.001318 | 0.059130 | 364.431301 | 362 | 3418.33 | 12.13 | 6154 |
| 26165471 | weak-32-a | 28 | 1.277864 | 0.490769 | 0.010486 | 361.303296 | 0.001664 | 0.071864 | 391.155949 | 392 | 5553.21 | 24.32 | 12936 |
| 26166096 | weak-32-b | 36 | 1.015201 | 0.278408 | 0.015758 | 420.878851 | 0.001490 | 0.094542 | 458.284257 | 454 | 5724.15 | 25.62 | 14982 |
| 26166784 | weak-16-b | 14 | 0.569349 | 0.528981 | 0.006331 | 320.662778 | 0.001584 | 0.054389 | 335.823417 | 343 | 2884.97 | 12.63 | 5831 |
| 26167351 | weak-8-b | 22 | 0.679224 | 0.475761 | 0.003035 | 242.843561 | 0.000816 | 0.018669 | 266.021070 | 254 | 1254.84 | 5.26 | 2286 |

The calibration adds **198**, the 12 short controls add **4373**, and the six sustained weak arms add **44718 Slurm batch CPU-seconds**: **49289 new**, bringing the recorded pilot total from 142,843 to **192132**. `sacct -X CPUTimeRaw` is used directly, without another allocation-width multiplication or separate `extern` addition. Local controls and model cost are unmetered.

### Fresh partition preflight

| Arm | Observed UTC | Production CPU | Production MiB | E-Opt CPU | E-Opt MiB | Combined CPU | Combined MiB | Reservation |
|---|---|---|---|---|---|---|---|---|
| weak-calibration-8 | 2026-12-25T17:29:52.079617+00:00 | 45 | 352768 | 9 | 18432 | 54 | 371200 | No reservations in the system |
| control48-8-continuous-a | 2026-12-25T17:30:31.190513+00:00 | 69 | 543232 | 9 | 18432 | 78 | 561664 | No reservations in the system |
| control48-8-batch-a | 2026-12-25T17:31:22.857383+00:00 | 62 | 492032 | 9 | 18432 | 71 | 510464 | No reservations in the system |
| control48-16-continuous-a | 2026-12-25T17:32:13.474686+00:00 | 59 | 461312 | 17 | 34816 | 76 | 496128 | No reservations in the system |
| control48-16-batch-a | 2026-12-25T17:33:13.685479+00:00 | 64 | 508416 | 17 | 34816 | 81 | 543232 | No reservations in the system |
| control48-32-continuous-a | 2026-12-25T17:34:23.390966+00:00 | 74 | 584192 | 33 | 67584 | 107 | 651776 | No reservations in the system |
| control48-32-batch-a | 2026-12-25T17:35:25.050144+00:00 | 54 | 426496 | 33 | 67584 | 87 | 494080 | No reservations in the system |
| control48-32-batch-b | 2026-12-25T17:36:47.995710+00:00 | 46 | 354816 | 33 | 67584 | 79 | 422400 | No reservations in the system |
| control48-32-continuous-b | 2026-12-25T17:37:44.251131+00:00 | 36 | 279040 | 33 | 67584 | 69 | 346624 | No reservations in the system |
| control48-16-batch-b | 2026-12-25T17:38:41.071603+00:00 | 36 | 279040 | 17 | 34816 | 53 | 313856 | No reservations in the system |
| control48-16-continuous-b | 2026-12-25T17:39:28.492400+00:00 | 22 | 164352 | 17 | 34816 | 39 | 199168 | No reservations in the system |
| control48-8-batch-b | 2026-12-25T17:40:17.669008+00:00 | 5 | 25088 | 9 | 18432 | 14 | 43520 | No reservations in the system |
| control48-8-continuous-b | 2026-12-25T17:41:04.659752+00:00 | 14 | 98816 | 9 | 18432 | 23 | 117248 | No reservations in the system |
| weak-8-a | 2026-12-25T17:41:54.781624+00:00 | 42 | 322048 | 9 | 18432 | 51 | 340480 | No reservations in the system |
| weak-16-a | 2026-12-25T17:47:10.073581+00:00 | 47 | 379392 | 17 | 34816 | 64 | 414208 | No reservations in the system |
| weak-32-a | 2026-12-25T17:53:52.387310+00:00 | 56 | 426496 | 33 | 67584 | 89 | 494080 | No reservations in the system |
| weak-32-b | 2026-12-25T18:01:12.888401+00:00 | 18 | 123392 | 33 | 67584 | 51 | 190976 | No reservations in the system |
| weak-16-b | 2026-12-25T18:09:47.007891+00:00 | 59 | 459264 | 17 | 34816 | 76 | 494080 | No reservations in the system |
| weak-8-b | 2026-12-25T18:15:53.163479+00:00 | 65 | 508416 | 9 | 18432 | 74 | 526848 | No reservations in the system |

Every request stayed within Euler-Opt 64 CPUs/244,140 MiB, production 192 CPUs/732,421 MiB, and combined 256 CPUs/1,048,576 MiB. Zero GPU and no borrowing were used. Only aggregate counts are published.

### Decision, limitations, reproduction, and rollback

- The 48-task controls expose startup, tail, slot-count, and partial-batch behavior but are too short for sustained or production conclusions. Their opposite-order variation is reported above and is not hidden by the trimmed rate.
- Sustained weak proxy Rp/R8 at 16/32 workers is **1.4203/2.7621 forward** and **1.5213/2.2722 reverse**, below the ideal 2/4. The 32-worker reverse rate changes by **-15.06%** and execution by **16.49%**. Under the director’s rule, this unexplained drift disqualifies automatic configuration promotion. Placement, contention, cache, I/O, and memory bandwidth remain uncontrolled or unmeasured.
- The equal-resource 32-worker one-shared-pool versus four-pools-of-8 sustained comparison remains the next authorized diagnostic. No production width, launcher, verifier, or scheduling change is recommended from these proxies. Codex Euler retains target validation, real 48-module dispatch parity, disjoint holdout, integration, admission, deployment, and rollback.

Reproduce at clean revision `5a3f02830f12c2d0e9e9c96968f6a8d402adaa8e` after fresh partition accounting. For weak arms:

```bash
EOPT_ROOT=<dedicated-public-clone> \
EOPT_REVISION=5a3f02830f12c2d0e9e9c96968f6a8d402adaa8e \
EOPT_WORKERS=<8-or-16-or-32> EOPT_SCHEDULE=continuous \
EOPT_TASKS=<1536-or-3072-or-6144> EOPT_POOLS=1 \
EOPT_ARM=<weak-arm> EOPT_ROUND=<forward-or-reverse> \
EOPT_SUSTAINED_SECONDS=210 EOPT_STEADY_START_SECONDS=15 EOPT_STEADY_WINDOW_SECONDS=180 \
EOPT_SUBMITTED_UTC=$(date -u +%s) \
sbatch --export=ALL --cpus-per-task=<workers+1> --job-name=eopt-scaling-weak-<label> \
  <dedicated-public-clone>/scripts/efast_ii_scaling.sbatch
```

For 48-task controls, use `EOPT_TASKS=48`, the listed schedule/round, and `EOPT_SUSTAINED_SECONDS=0 EOPT_STEADY_START_SECONDS=0 EOPT_STEADY_WINDOW_SECONDS=0`; preserve the mirrored order and label results exploratory. Do not edit the checkout while pinned jobs are active. **Rollback:** no production change was made. On an integration branch, revert only `5a3f02830f12c2d0e9e9c96968f6a8d402adaa8e` to restore the 4,096-task ceiling and prior controls, then rerun all scaling and dependent controls. Keep this log separate and do not rewrite pushed receipts or frozen holdouts.

### Receipt appendix

| Job | Arm | Round | OK | Passed | Acceptance | Parity | Holds | Window/trim count | State | CPU s | Receipt bytes | Receipt SHA-256 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 26162986 | weak-calibration-8 | forward | True | 64/64 | 192 | True | {} | 52 | COMPLETED | 198 | 58216 | 85dba195df3f4b0d500fc662f5583fb7e573d3bf12f93d74b161a422efedc2f6 |
| 26163054 | control48-8-continuous-a | forward | True | 48/48 | 144 | True | {} | 40 | COMPLETED | 144 | 44622 | e7539d086866ee90b61eb5c593b44eecd44b9b6149b4cea5d5b370bdda2261dc |
| 26163204 | control48-8-batch-a | forward | True | 48/48 | 144 | True | {} | 40 | COMPLETED | 216 | 44483 | fdfc1dc474778ab818d35e0132be12e22094fa563f8e7732afa544b2a4087616 |
| 26163290 | control48-16-continuous-a | forward | True | 48/48 | 144 | True | {} | 40 | COMPLETED | 340 | 44608 | 5fb2135d7c18e374b64924620dbb9185a527c479dc08b41c220eb456bb5994c4 |
| 26163390 | control48-16-batch-a | forward | True | 48/48 | 144 | True | {} | 40 | COMPLETED | 323 | 44527 | 2e2e2990020a9b6fc6c8fa502bb60e827db2d9e61ad31e3b8b28553ebba1e341 |
| 26163530 | control48-32-continuous-a | forward | True | 48/48 | 144 | True | {} | 40 | COMPLETED | 528 | 44662 | bf6eb0df6a8645ac838d311efbef65d34b7a882d23da35fa6b2c46fdcff12037 |
| 26163660 | control48-32-batch-a | forward | True | 48/48 | 144 | True | {} | 40 | COMPLETED | 627 | 44519 | 97e9a768e72fd55173d0e98d62e2ed35cfee31be5966cd300d9b9d11b774e3bb |
| 26163763 | control48-32-batch-b | reverse | True | 48/48 | 144 | True | {} | 40 | COMPLETED | 594 | 44511 | 9356abb7b4e2cc2707f5ec0efd900b1d26f6e6380332701777f5bc7139f701ca |
| 26163929 | control48-32-continuous-b | reverse | True | 48/48 | 144 | True | {} | 40 | COMPLETED | 561 | 44619 | 89f610b89378f370ec7401d289b5b24f389c4554a76e215d3ea842ccbce389db |
| 26164009 | control48-16-batch-b | reverse | True | 48/48 | 144 | True | {} | 40 | COMPLETED | 357 | 44519 | 1da003991f31577c37b55799e45cab24ccc8e83b6c64da95c834b73740855d88 |
| 26164093 | control48-16-continuous-b | reverse | True | 48/48 | 144 | True | {} | 40 | COMPLETED | 323 | 44616 | 30d0e5ea1e501464cd8321f5dd91f26bfa228259dad2bf0b13216d5910853af3 |
| 26164168 | control48-8-batch-b | reverse | True | 48/48 | 144 | True | {} | 40 | COMPLETED | 189 | 44517 | 32f09156a67752895be36ab024ce49466fd08f58dd721b158e951ba9742f45bc |
| 26164234 | control48-8-continuous-b | reverse | True | 48/48 | 144 | True | {} | 40 | COMPLETED | 171 | 44620 | 32cbadb95fab32e142e2905b1e82be186884b20f94f5f0015fad2d20d81a5f2a |
| 26164331 | weak-8-a | forward | True | 1536/1536 | 4608 | True | {} | 1135 | COMPLETED | 2529 | 1312012 | e9a280b1057fce318964a038e835a14c8846fa7e924eab9d1ae65b72348a39d1 |
| 26164843 | weak-16-a | forward | True | 3072/3072 | 9216 | True | {} | 1612 | COMPLETED | 6154 | 2624663 | 51dd5dfbae563ab93186c1699a4aebbe5f7976dec03d284f2312bea7860c672a |
| 26165471 | weak-32-a | forward | True | 6144/6144 | 18432 | True | {} | 3135 | COMPLETED | 12936 | 5250725 | 9c98552f346594d308ca10f71c3ee9a61312fae6a204f2faa4e8868a40ce16f5 |
| 26166096 | weak-32-b | reverse | True | 6144/6144 | 18432 | True | {} | 2663 | COMPLETED | 14982 | 5252039 | 1bfcf62f39e110c275ba9acdc22ea35a5781c9938e11f9fef48a0a8353875772 |
| 26166784 | weak-16-b | reverse | True | 3072/3072 | 9216 | True | {} | 1783 | COMPLETED | 5831 | 2624521 | f31f10a672a9f8e29079d50bd5a3853f0d471adf8b8f855a890617095a301c79 |
| 26167351 | weak-8-b | reverse | True | 1536/1536 | 4608 | True | {} | 1172 | COMPLETED | 2286 | 1311920 | ae3549c58cafcf30ef0a0f92b70e50599818849ebedc00ad653ef208bcc116fe |

## 2026-12-25T20:07:42Z · Late +6 h checkpoint and target-install diagnosis

**Checkpoint timing.** The pilot began at **2026-12-25T12:35:11Z** from base `9cb7a28effa3577daf46aa1cd19a277b93777fa6`; the +6 h checkpoint was due at **18:35:11Z**. It was missed during the interrupted work window. This entry records the actual **20:07:42Z** observation and is not backdated. The absolute stop is unchanged: **2026-12-26T00:35:11Z (01:35:11 Zurich on 26 December)** or any earlier applicable STOP. The midnight-continuity check-in at/after **23:00Z** and final +12 h handoff remain required.

### Evidence delivered since +3 h

- `3ea0890586ef7f00fb288f9d938fdbf214233a3f` reports all 12 sustained continuous/batch ABBA arms. Continuous replenishment won all six matched pairs on execution time and fixed-window proxy rate; ABBA-mean proxy-rate ratios at 8/16/32 workers were 1.3089/1.4003/1.2701. Opposite-order drift and uncontrolled placement withhold promotion. Codex Euler subsequently reported that production uses eight workers, grouped queries per module, and a 48-module barrier, which these public per-width proxies do not reproduce.
- Codex Euler's public review `2fef847d08479f137124cbc03ee6b0c9100a2ade` found the contribution-classification reuse candidate decision/attachment-identical on two disjoint production batches in opposite orders but **3.8% slower across both**. The candidate is withheld; no production path changed.
- `5a3f02830f12c2d0e9e9c96968f6a8d402adaa8e` is an independently selectable driver-only patch raising the task ceiling from 4,096 to 8,192, with 6,144-task acceptance and 8,193-task rejection controls. Six local and per-job controls passed.
- `b54e73aa5329782b49b1ce17faa65e97d60225cb` records the separate calibration, twelve short 48-task exploratory controls, and six sustained weak-scaling arms. Weak proxy Rp/R8 at 16/32 workers was **1.4203/2.7621 forward** and **1.5213/2.2722 reverse**, below ideal 2/4. The 32-worker reverse rate drifted **−15.06%**, so the director's drift rule disqualifies automatic promotion. Codex Euler reviewed `b54e73a` and still requires matched distinct target modules with the actual dispatch barrier; production width and scheduling remain unchanged.
- Every reported scaling arm preserved output/hold parity and passed its controls. All remain repeated-public-fixture proxies with `unique_input_identities=1`, `distinct_verified_matches=0`, `net_eligible_pairs=0`, and `production_rate=null`. The 3,000 and 10,000 net eligible pairs/hour goals remain unmeasured.

The recorded total before target attempts was **192,132 Slurm batch CPU-seconds**. The failed install and network probe add **40 + 20 = 60**, making **192,192 CPU-seconds** at this checkpoint. `sacct -X CPUTimeRaw` is used directly without another width multiplication or separate `extern` addition. Local downloads, controls, and model cost are unmetered.

### Owner target authorization and verified inputs

Owner commit `2922493d1d2f33fad4b9d2e3e2351c9966077529` links amendment `a8476d43af95b071bb28a93188f3ca7363ddb8bb859b5ecb24d300a7e03767e5`; public copy `.work/director-2026-12-25-cumulative-target.md` SHA-256 is `9ec42ec5e4ee573725e4398d1bb512b7e301351e8e7f1f54545f146b4b854a5f`. It explicitly authorizes an isolated public installation and prioritizes it over additional repeated-input proxies.

Required pins are Lean `leanprover/lean4:v4.37.0-rc2`, Mathlib `0c200c9b54fe785fbaeea52be8f47c60245788bc`, and manifest SHA-256 `1248d33d3a6dcea8891d2144373c3b22d608df2f414a1efac9eb9050a8aa5b65`. The downloaded public `lake-manifest.json` matches that hash exactly. The public production pin file has SHA-256 `03398fb4e91c37cfb164a789e2cc42445b1208f24cd63bc49b1cf73ba3641772` and contains the same target. The official GitHub release API record `.work/lean-v4.37.0-rc2-release.json` has SHA-256 `fe9f1e3ba4c8bfd388dd5518db99051dffff0c96578fdfe58c8afafd977ef6d6` and supplies the Linux asset digest.

The official `lean-4.37.0-rc2-linux.tar.zst` download completed through the authorized login-side public route. Its independently rechecked SHA-256 is **`21f6c1950765a2fcfd34d9925904fe0032f85ca0601df147037b38b3fe0a1ce6`**, exactly matching the GitHub release asset digest. The file is preserved under gitignored `.work/eopt-public-downloads`; it is not committed to Git.

### Precise install blocker and current state

1. Bounded Slurm job `26168140` requested 8 CPUs/16,384 MiB for an isolated install. It failed at `install_toolchain` after **0.188625 seconds**, before downloading or installing a toolchain. The exact cause was:
   ```text
   Could not connect to server (Failed to connect to release.lean-lang.org port 443 after 50 ms: Could not connect to server)
   ```
   Charge: **40 CPU-seconds**. Receipt `.work/eopt-target-install-26168140.json` SHA-256: `cb97fa6fd98985897de0d89282f2e33f950a32181aa660b740a7f63921b1d416`; stage log SHA-256: `bd8b73ffef6d8fdf2591264049a3a55e24debfb8e916abfbc97ea9c878850a61`. Installer script/sbatch SHA-256 values are `9f6ce4016dbc061d5636ebdd13d983e6cdec92276373bba02ebcdfc2b75c2026` and `2fd66f9deb2bf44daf40a2c4a4925dcee0c7f47df4d0c503b5e37f525e0a17d2`.
2. Separately diagnosed probe `26168228` requested 2 CPUs and confirmed outbound HTTPS refusal for the official GitHub release asset, `raw.githubusercontent.com`, the Mathlib GitHub repository, and `release.lean-lang.org`. Charge: **20 CPU-seconds**. Receipt `.work/eopt-network-probe-26168228.json` SHA-256: `ef554f0f5b9428b1e4f389fd6ee2a784f7b4e74767e94c9de3fe0da722005127`; log SHA-256: `ca2b3384cf08db286e31b1ae699d5fc94324886505f7fbcc45bdf0734a9ca6db`; probe sbatch SHA-256: `ef2774aae27b9b8ed2d98c9ddc18d3d47cd92b104e32bcc465311570480662fb`.
3. The login node can reach the official public services. The diagnosed route is therefore **verified login-side public download/staging followed by Slurm-only local extraction, dependency preparation, import, and replay**. This is a new separately accounted route, not an automatic retry. No default, shared, or production environment is to be modified.

**No Lean 4.37.0-rc2 target is installed or verified yet; no target import or replay has passed.** A default recheck at **20:07:42Z** still lists only v4.15.0/v4.19.0/v4.33.1/v4.35.0 and default Lean 4.19.0 commit `6caaee842e94`; record `.work/eopt-default-recheck-202512252007.txt` SHA-256 is `57e8fa3372128fa3a3af359efb5ffb6fdae9d8661ecd71bfa235c47268f072a3`.

At **20:07:32Z**, aggregate active+pending accounting showed **0 Euler-Opt CPUs/MiB** and **61 production/shared CPUs/459,264 MiB**, combined **61 CPUs/459,264 MiB**, within all accepted limits. No Euler-Opt Slurm job is active or pending. Zero GPU was used. The reservation query again returned `No reservations in the system`; established aggregate preflight accounting was used and no production work was controlled.

### Next action and continuity

Immediately stage the exact public Mathlib commit and locked dependency revisions through the isolated login-side route, inspect and stage the matching public build cache without running a build on the login node, then submit a fresh-root Slurm local-install/import/small-public-replay attempt. Verify actual compiler, source and lock hashes, every dependency revision, cache content, output/hold parity, and default-environment non-modification. If a prerequisite fails, preserve its receipt and report the exact approval or resource needed; do not retry automatically. Distinct-module 48-module-barrier versus continuous scaling and shared-32 versus four-pools-of-8 remain pending target availability and take priority over more repeated-input proxies.

No urgent email, new agent, scheduler, private/protected access, production control, training, scoring, admission, signature, permission change, or release occurred. Work continues under midnight continuity and the original hard stop.

## 2026-12-25T20:19:33Z · Isolated public target installed; small Slurm replay passed

**Routine observation.** The explicitly authorized isolated public target is now available under gitignored `.work/eopt-target-staged-v2-v4.37.0-rc2`. Lean **4.37.0-rc2**, commit `97c12b4b3a30da846df0acb6ea9bedffa21428ea`, successfully imported `Mathlib.Data.Nat.Basic` and proved `example : 2 + 2 = 4 := by decide` on Slurm; `#eval 2 + 2` returned `4`. This is a small public-module verification, not a full-Mathlib import, distinct-module scaling result, production validation, admission, or eligible-growth claim. The default Lean 4.19 environment and production were not changed. The original stop remains **2026-12-26T00:35:11Z** or any earlier limit.

### Verified source and toolchain chain

- The official Linux archive SHA-256 is `21f6c1950765a2fcfd34d9925904fe0032f85ca0601df147037b38b3fe0a1ce6`, matching the official GitHub release asset digest. Mathlib HEAD is `0c200c9b54fe785fbaeea52be8f47c60245788bc`; `lean-toolchain` is `leanprover/lean4:v4.37.0-rc2`; and `lake-manifest.json` SHA-256 is `1248d33d3a6dcea8891d2144373c3b22d608df2f414a1efac9eb9050a8aa5b65`.
- Login-side source staging downloaded only public Git inputs and ran no build or replay. `.work/eopt_stage_public.py` SHA-256 is `332058464a06dc427087ee14cd6a3143be5664add15fdd4d73c83ace3d4889a1`. Its receipt `.work/eopt-public-downloads/staging-receipt.json` SHA-256 is `358cfbec118a588a1a129e3ad525dd361c5b5ac3700858a14dde44da6cec648f`. Independent readback verified all nine repositories (Mathlib plus eight locked dependencies) at their exact expected revisions with clean Git status.
- Corrected Slurm preparation job `26180305` completed in **119.693950 seconds** and charged **1,048 CPU-seconds**. Receipt `.work/eopt-target-prepare-26180305.json` SHA-256 is `f6ccec651a09c19fbb161e8ade93748ad2a18069bcf6ad7d932585b1bdf96f9b`. Corrected preparer SHA-256 is `24b36348a5a88bdfcc7d4f4805c6b08e26a541ba8e2109511d4ca117dc635ec1`; sbatch SHA-256 is `e720b244bfc9132342685ef3806ddfc982ab55dab276d8bc0713c76232551a80`. It extracted the official archive locally, verified Lean/Lake, preserved symlinks, built only the cache CLI with `--no-cache`, and recorded clean status for all nine repositories both after copying and after building.
- The actual Lean executable SHA-256 is `d42bdbe506509e88ecadfef183c0df6f55ddb4dd0c7a9933cb224000c0688490`. The cache CLI SHA-256 is `6f6d5c5c52951a8accf8c83212ddbf63d9229c831d0070f70ed492d913d81ed4`. The default-toolchain before/after probes matched exactly.

### Quarantined first preparation and corrected defect

The first local preparation job `26179773` charged **1,216 CPU-seconds** and is retained in the ledger, but its artifacts are **quarantined and were not used for replay**. Its receipt `.work/eopt-target-prepare-26179773.json` SHA-256 is `092a60af921e10b83005a3a2b4ff4f6fa71135a01f1f695e4a75434254282d35`. Although the compiler and cache CLI built, `shutil.copytree` followed the tracked Batteries symlink `docs/README.md -> ../README.md` and converted it to a regular file. Git reported ` T docs/README.md`; the commit remained `e8e5cbcdeaa844fd93d3b5cab6b64b05f16d633b`. This was source-representation drift, not a valid target.

The first direct login cache invocation then failed before download with `unknown module prefix 'Mathlib'`; log SHA-256 is `0358d04f4c888eefe564359d920fdeff2b621cff9f8283204035977fa8e78a1d`. A second invocation through `lake env` exposed the Batteries warning and was intentionally stopped when the symlink drift was confirmed; log SHA-256 is `874cd652f2305ccfc1f0d7bd8b185483929d527232976937c424e794b5ba8b98`. The old root `.work/eopt-target-staged-v4.37.0-rc2` is preserved only as failed evidence. The corrected route uses a fresh root, `symlinks=True`, and clean-status assertions for every dependency before and after building. These were separately diagnosed actions, not automatic retries.

### Public cache and successful replay

The clean cache CLI was run through `lake env` on the login node **only to download public artifacts**, not to build or replay. It requested the closure for `Mathlib.Data.Nat.Basic`: **176 files attempted, 176 downloaded, 176 decompressed**. The resulting build tree contains 102 `.olean` files including prior cache-CLI build artifacts. `Mathlib/Data/Nat/Basic.olean` is 50,624 bytes with SHA-256 `1c3cecda6e1214f8a4198fb83adc58f5a260146461316b1b53b4bff0800dea40`.

Cache receipt `.work/eopt-target-staged-v2-v4.37.0-rc2/cache-get-receipt.json` SHA-256 is `4e92c453d39f1e2c497842be3e0cf3e54edaab54e8a945a45a740bf3cfa9dcc8`; download log SHA-256 is `9d971329907bba166a11a101c78ca5c663daab40f6138a1348cd875ec27ccc38`. All nine source repositories were clean after download.

Slurm replay job `26180749` then passed with 2 CPUs/4,096 MiB:

| Field | Verified value |
|---|---|
| Job state / charge | `COMPLETED`, exit `0:0`, **46 CPU-seconds** |
| Receipt elapsed | **17.029231 s** |
| Lean import/proof elapsed | **13.542596 s** |
| Child CPU | **3.688790 s** |
| Peak child RSS | **897.761719 MiB** |
| Stdout | `4\n`, SHA-256 `7de1555df0c2700329e815b93b32c571c3ea54dc967b89e81ab73b9972b72d1d` |
| Stderr | empty, SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| Replay file SHA-256 | `994b40587855a459d8cfa3c9021f58921114168551ec32b2b6e070ab9430504e` |
| Replay log SHA-256 | `9cb2ba2b2afef6fa85605db1e79eb634744bd08612035847aedf7978a6d7986e` |
| Receipt SHA-256 | `03aaadb2f695c9b2a3fbb2ec80dc0f7c911a90881486c0b011a7f4d60444d012` |

Replay script/sbatch SHA-256 values are `79ec1cac360cddf707035176d5d0ebd4cedbe78fb439f5238240e500c488b176` and `370d2f73f7d20ea149604f0a10b0bd5ace240eca801830197d1d7e36804a7178`. All nine repositories were clean before and after replay, and the default environment was unchanged.

### Accounting, reproduction, rollback, and next action

The recorded pilot total is now **194,502 Slurm batch CPU-seconds**: 192,192 at the late +6 h checkpoint, plus 1,216 for the quarantined first preparation, 1,048 for corrected preparation, and 46 for replay. Local public downloads, login-side cache transfer, local controls, and model cost are unmetered. Failed and invalidated work remains charged and visible; `sacct -X CPUTimeRaw` is not multiplied by width again.

Reproduce only in a new dedicated public clone and fresh target root. Verify the official asset digest and manifest before extraction; stage each manifest `url`/`rev` with `git init`, `git fetch --depth=1 origin <rev>`, and `git checkout --detach FETCH_HEAD`; use `cp -a` or `shutil.copytree(..., symlinks=True)`; require clean Git status for every repository; extract with `tar --zstd -xf <verified-asset> -C <fresh-toolchain-root>`; build only `lake --no-cache exe cache --help` on Slurm; use `lake env <cache-cli> get Mathlib.Data.Nat.Basic` only for the login-side public download; then run `lake env lean EOPT_PUBLIC_REPLAY.lean` on Slurm with the file content recorded above. Compute-node egress is refused, so do not attempt direct compute downloads. Keep `HOME`, `LAKE_HOME`, `XDG_CACHE_HOME`, Git config, toolchain, package, and cache roots dedicated to the target.

**Rollback:** no default or production change needs rollback. Preserve receipts, then remove only a dedicated failed target root after review; never alter the default elan root or production caches. The quarantined root must not be reused. Codex Euler should independently validate the target and any subsequent scaling candidate before integration.

Next priority is distinct public modules with the real one-process-per-module dispatch and 48-module barrier versus continuous replenishment at 8/16/32 workers, followed by sustained fixed/proportional loads and shared-32 versus four-pools-of-8 as time allows. Output/hold parity, matched cache/placement, opposite orders, full wall/CPU costs, and clean source states remain mandatory. No additional repeated-input proxy run takes priority over this target work.

## 2026-12-25T23:08:07Z · Midnight continuity and tracked distinct-module ABBA handoff · public proxy only

**Midnight continuity was observed at 2026-12-25T23:00:08Z** with the last bounded arm healthy and no production job controlled. The original absolute stop remains **2026-12-26T00:35:11Z (01:35:11 Zurich on 26 December)** or any earlier limit. Owner relays `838036484a31f53894d5fc47b70a036ddac8e20e` and `d0a4efb7cf4c3fb513503763a125606908b931df` were fetched and reviewed at the safe point after all pinned jobs finished. They direct preservation of this scaling evidence, output/hold parity reporting, asynchronous handoff without blocking production, and remaining-time work on a reproducible public same-command ordering witness with negative controls. No extension, production access, or resource change is inferred.

### Tracked driver, calibration, and protocol

Implementation commit `80a427bfd43b7d75279f77b7a3e693026dfb0cf0` adds the path-parameterized tracked driver, sbatch, frozen public module manifest, and lightweight controls. Commit `24535af24bc121ddc94ce4be5a3aa5f9dd5739e1` repairs Python 3.10 parsing of nanosecond UTC timestamps after diagnostic job `26183643` failed before replay with 63 CPU-s; that failed job was not automatically retried. Nine local tests pass, and every successful job ran 21 additional in-job controls covering exact ordering, bounded continuous queue, maximum active workers, 48-module barriers and partial batches, GNU time parsing, output drift, fixed windows, queue/slot accounting, manifest rejection, and worker-failure propagation without deadlock.

Repaired calibration job `26183790` at formal HEAD `24535af24bc121ddc94ce4be5a3aa5f9dd5739e1` passed 24/24 replays over 12 calibration modules with exact two-cycle coverage, output parity, clean sources, and 243 CPU-s charge; receipt SHA-256 is `9602e011bbeeb46073817ffad54db7642e53dd292d7e8586ea237c32b6f73e16`. Separate development pre-warm job `26183929` passed 48/48 distinct modules with parity and clean sources, charged 825 CPU-s; receipt SHA-256 is `a0e26e723a063e577f628d6f10f26cf0a22f5f21fa9bd03cd88bd63f1eac4531`. Neither is counted as a formal arm.

The first 32-cycle design diagnostic `26184064` completed all 1,536/1,536 replays with parity and no holds but failed the sustained criterion because execution was only **184.862437 s**: the original 210 s minimum and complete 180 s window were not met. Its 6,864 CPU-s charge remains in the ledger and its receipt SHA-256 is `1288d8512a744330b85254f2ce9ab4f8860dcc40e9b18cc0c592d75ed5537f86`. Rather than weaken the timing threshold to fit the observed speed, the full comparison restarted at the same HEAD with **48 cycles × 48 development modules = 2,304 replays per arm**, preserving the **210 s minimum**, **15 s start**, and **180 s fixed completion window**. No formal arm used the gitignored prototype.

### Formal arms and independent parity checks

Every formal arm below used the same HEAD, manifest SHA-256 `0d2dad66f8158e8baa2d82c1b4e08307048502b9f1f7dad236bbb3602b501e11`, one pool, workers+1 coordinator CPU, 2,048 MiB/CPU, zero GPU, and a fresh active+pending preflight. Width order was 32→16→8; within each width the order was continuous-a/forward → batch48-a/forward → batch48-b/reverse → continuous-b/reverse. Every arm passed **2,304/2,304**, covered exactly 48 modules × 48 cycles, had a complete fixed window, empty holds, within-arm output parity, and clean source repositories before and after. `Full s` is submission through final receipt; `Exec s` is first claim through last finish. Rates are public module-replay proxies, **not net eligible pairs/hour**.

| Arm | Job | Exec s | Full s | Window completions | Proxy/h | Peak MiB | Slurm CPU-s | Receipt SHA-256 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| formal48-32-continuous-a | 26184403 | 358.684192 | 397.890729 | 1169 | 23380 | 659.613281 | 12408 | `b57af1e5a8d4cd417816ed800303773a0a537247a7e4d4b6f2be7f99d07f8d38` |
| formal48-32-batch48-a | 26185195 | 459.472930 | 501.173564 | 912 | 18240 | 660.816406 | 15609 | `12c425cee8da56ea09c57d23dab2d7140372f289c12f558502a9dbd1757a8d98` |
| formal48-32-batch48-b | 26186777 | 503.560669 | 539.136635 | 829 | 16580 | 664.578125 | 17160 | `54db32a1ccdb044f6e24c39b09ab0cf257cb9b73da7686c429ec87faa6ae823a` |
| formal48-32-continuous-b | 26188218 | 412.838755 | 456.416482 | 1024 | 20480 | 658.492188 | 14223 | `333182d092713749e2ebcf2635f9f463fd6c3b0cc9a6f58d7a8c5810a0af18a7` |
| formal48-16-continuous-a | 26189156 | 448.991475 | 474.564865 | 1085 | 21700 | 658.917969 | 7922 | `fa760905ee50640d44aa558460b12c8a1c16fa7c0777f303f69d080d49e67f10` |
| formal48-16-batch48-a | 26190192 | 678.483313 | 706.324236 | 617 | 12340 | 660.343750 | 11832 | `e3b1cc87dcecc88137b3361508f5adabf12b91527a37d7bacd01e3eaaed3a013` |
| formal48-16-batch48-b | 26191363 | 525.900221 | 553.814069 | 805 | 16100 | 665.570312 | 9231 | `bd371b9081a3dc6aa460b9753ac6bffcd4496aeb8cb779f62c957c92aabd6870` |
| formal48-16-continuous-b | 26192833 | 424.359268 | 450.320399 | 987 | 19740 | 659.226562 | 7497 | `8b57377bb238e52c7d3ca5a58200fc7e7af4f909eca1e6e85a920267abbdd53d` |
| formal48-8-continuous-a | 26194398 | 616.997222 | 646.151867 | 665 | 13300 | 664.832031 | 5697 | `5faba4702ec70acbe3876a31220efcd1b4a8d0ca9d13e2102399b327835b28aa` |
| formal48-8-batch48-a | 26196426 | 804.122458 | 830.570309 | 514 | 10280 | 661.210938 | 7380 | `43b834bc992c89223fd80fc59a7286aa0a2f0575ab6fde2f3aa4b69f9d3b1c0a` |
| formal48-8-batch48-b | 26198882 | 685.451651 | 722.676618 | 589 | 11780 | 664.992188 | 6318 | `92c027ffbec7b8bc68599ea31888e002e9425736eb55ee25f6e68692e37c4264` |
| formal48-8-continuous-b | 26200904 | 619.420238 | 656.464817 | 675 | 13500 | 660.742188 | 5823 | `b85f17232f719b00c0c57911d45b1933c69f2d967fb7a19ad1a0e8ce91ce8559` |

Post-hoc analyzer commit `b8ba417474f0f4cc84273d7a84a610acb24b5782` independently checked exact index and cycle/module coverage, per-module `(olean, ilean, stdout, stderr, returncode, passed)` tuples within every arm and across all 12 arms, fixed-window arithmetic, clean status, and the impossibility of converting these proxies to eligible throughput. All checks passed; **cross-arm output and hold parity is exact**, with zero holds in every arm. Analyzer SHA-256 is `483d49d3ea8f75e927b4599587afaaee065f8e3be499f15ac0a83d0abf0a66f6`; aggregate analysis SHA-256 is `1fafa6455991e981185008651ce6fd47e413f3df03c927aa9fd2c2eac0dd11fb`.

### ABBA result, drift, accounting, and limitations

| Workers | Continuous ABBA mean proxy/h | Batch48 ABBA mean proxy/h | Continuous/batch | Continuous reverse drift | Batch reverse drift |
|---:|---:|---:|---:|---:|---:|
| 32 | 21930 | 17410 | 1.2596× | −12.4038% | −9.1009% |
| 16 | 20720 | 14220 | 1.4571× | −9.0323% | +30.4700% |
| 8 | 13400 | 11030 | 1.2149× | +1.5038% | +14.5914% |

Continuous dispatch won each ABBA-mean comparison, but opposite-order variation is large and changes direction across widths. Continuous ABBA-mean Rp/R8 is **1.5463 at 16** and **1.6366 at 32**, far below ideal 2 and 4. These results therefore **withhold automatic promotion** and do not establish a production speedup. They are sustained distinct-public-module replay evidence only: `distinct_verified_matches=0`, `net_eligible_pairs=0`, and `production_rate=null` throughout. The 3,000 and 10,000 **net eligible** pairs/hour objectives remain unmeasured.

The 12 formal arms charged **121,100 Slurm batch CPU-s**. Including the earlier reconciled 210,013 CPU-s, timestamp diagnostic 63, calibration 243, pre-warm 825, and 32-cycle design diagnostic 6,864, the current total is **339,108 Slurm batch CPU-s**. `sacct -X CPUTimeRaw` is aggregate batch CPU time and was not multiplied by allocation width; `extern` was not added. Local controls, public downloads, and model cost are unmetered. Every submission stayed within the accepted Euler-Opt 64-CPU/244,140-MiB, production 192-CPU/732,421-MiB, and combined 256-CPU/1,048,576-MiB partitions; no reservation was present.

The disjoint 18-module holdout and six reserve modules remain unreplayed and unchanged. Shared-32 versus four-pools-of-8 and further proportional/weak scaling remain unimplemented/unrun. Codex Euler retains production adoption, resolver ordering/role parity, exact versus `alpha_verified`, rights/F2/screening, admission, authenticated reload, deployment, rollback, and net-eligible validation. Next remaining-time action is the owner-requested public same-command ordering witness and negative controls on the installed target, followed by final handoff and stop; neither operator waits for the other.

## 2026-12-25T23:15:07Z · Target same-command ordering witness and adverse membership evidence

Commits `61d2bc6acbe2f352e99919e48951b31969373054`, `b7bc028db02e92399b02638f9f0c13e7bba6569f`, and `9cda09ab1a4828130ad1d5fcb8f89e2d8cde7081` add a separately selectable public Lean 4.37 witness, bounded wrapper, aggregate runner, and six parser negative controls. The fixture calls `Lean.addDecl` inside one `run_cmd`; its acceptance counter advances only after success. The intended sequence is first(0), second(1), duplicate hold, forward hold, later(2), and self hold. Existing synthetic resolver controls remain separate: 10 development and seven frozen holdout tests also passed inside the successful job.

Diagnostic `26203247` charged 54 CPU-s and failed before producing records because the fixture's final `IO.userError` required an unavailable `MonadExcept IO.Error Command.CommandElabM` instance. Commit `b7bc028` removed that redundant throw and added explicit rejection of `error:` in either output stream. Diagnostic `26203470` then compiled and emitted all six records but falsified the initial assumption that every held attempt leaves membership unchanged: **forward and self threw `HOLD`, yet their names appeared in subsequent environment membership**. Duplicate failure left membership unchanged. Its 56 CPU-s charge and v1 receipt are preserved; the initial checker was not weakened to hide this adverse result.

Versioned commit `9cda09a` pins the observed transitions explicitly. Confirmation job `26203732` at that HEAD completed with exit `0:0`, **46 CPU-s**, **15.786 s** runner elapsed and **45.772645 s** submission-to-receipt elapsed. All 6 parser + 10 resolver + 7 frozen-holdout controls passed; Lean 4.37.0-rc2 commit `97c12b4b3a30da846df0acb6ea9bedffa21428ea` produced exactly **3 accepts and 3 holds**. Final membership contains all five fixture names, but only first/second/later were accepted; **forward and self are held-but-present**. Thus final environment membership is not proof of kernel acceptance and must not clear a forward/self hold. Receipt `.work/eopt-target-ordering-26203732.json` SHA-256 is `4756d672580a0ad74e4d59cfbe53b5a86933e4c5e31594dea3e018332671d785`; schema is `efast-ii-target-ordering/v2`, `failed_add_membership_observed=true`, and `resolver_adapter_validated=false`.

The successful Lean stdout SHA-256 is `05dafd90284f217a5d69b5a1c1a43e637b6b25511021476d180c2a4135c95d2b`, stderr is empty at `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`, `.olean` is `166caa8576966b43b75772bff03ee88e3780310ff52613349a9433bf8e500aa9`, `.ilean` is `c52f3ce9516ab9da06602bb9e7e962c3376063ee58353bd6efbf8802660f090a`, and the public log is `49aef299b5679ae34134cf4f6c1ad978f3ccc6d7641d581fee6f5b59b189048b`. Lean wall/CPU were **13.159502/3.025513 s**, with **1,376.093750 MiB** peak child RSS. Fixture SHA-256 is `b047d372510eff46070ad7eec22ec09e5222540c5f6cf495b4bf93513a30b5ab`; runner and test SHA-256 values are `f07bc7e7ea339a958b35bcddcd7e403a2254295c7dffd32c05c09483f195b471` and `e4cfdba7fa253ddfb41a258de1bae67affe74681e3fb162b6634bb547b1e7bde`.

Independent offline replay of the v2 parser against both `26203470` and `26203732` passed. Their stdout, stderr, `.olean`, and `.ilean` hashes are **byte-identical**, giving two actual target reproductions of the adverse membership behavior. This is a minimal public kernel-ordering witness, not production validation or eligible growth. The precise remaining blocker is an authenticated adapter from real Lean declaration identity/role evidence into `resolve_support`; the existing resolver remains synthetic-only. Invalid projections, stale/ambiguous aliases, atomic blocks, and role separation have synthetic controls but are not all reproduced as actual target declarations here.

The three ordering jobs add **156 CPU-s**, bringing the reconciled pilot total to **339,264 Slurm batch CPU-s**. No production or default toolchain changed. Rollback on an integration branch is independently selectable: revert `9cda09ab1a4828130ad1d5fcb8f89e2d8cde7081`, `b7bc028db02e92399b02638f9f0c13e7bba6569f`, and `61d2bc6acbe2f352e99919e48951b31969373054` in that order, then rerun the public parser/resolver controls. No revert is needed on Euler-Opt because no production integration occurred. Remaining time is reserved for the untouched 18-module continuous-holdout confirmation with the unchanged scaling driver, final cost/limitation handoff, and the original **2026-12-26T00:35:11Z** stop; six reserve modules remain untouched.

## 2026-12-26T00:21:35Z · Final continuous-holdout results and handoff · public proxy only

All eight scaling-driver, wrapper, test, manifest, preparer, replayer, and target-receipt inputs were verified byte-identical to the formal development run before holdout use. The previously untouched disjoint **18-module holdout** then ran with the unchanged continuous driver at the same **2,304 executions per arm**, using **128 cycles × 18 modules**, one pool, workers+1 CPU, 2,048 MiB/CPU, zero GPU, the same 210 s minimum and 15/180 s fixed window, and fresh preflight before every submission. Width order was 32→16→8 with forward then reverse at each width. No 48-module batch arm is claimed on this 18-module set.

| Arm | Job | Exec s | Full s | Window completions | Proxy/h | Peak MiB | Slurm CPU-s | Receipt SHA-256 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| holdout128-32-continuous-a | 26204095 | 355.147271 | 489.609257 | 1189 | 23780 | 685.535156 | 12276 | `1e892ac1fd3c5ebb9659e3fcf0f4ac490ed5a477989ac497676ee3324f74d024` |
| holdout128-32-continuous-b | 26205386 | 343.410221 | 373.517936 | 1218 | 24360 | 685.664062 | 11913 | `674f2475c393e472ef35ddba2f46931d7f9d69aac2f0fee6c198a4bb847e2fc7` |
| holdout128-16-continuous-a | 26206224 | 493.720343 | 521.544119 | 859 | 17180 | 681.378906 | 8687 | `2a8bdbe961bd6aaa3e413a0b11bfbc1365eaffb97612005f9bbcfc353be488b7` |
| holdout128-16-continuous-b | 26207505 | 449.493724 | 482.192274 | 934 | 18680 | 689.609375 | 7837 | `35ad2f12d5b0a2408eb4edac00b5b2f1dc5824183ce0b6956f29ac508fc87706` |
| holdout128-8-continuous-a | 26208356 | 749.577599 | 788.631219 | 585 | 11700 | 686.222656 | 6876 | `5577ff869ba77b2a26f3a704b49787e5bc9401df4e822f2e3061761fa113f273` |
| holdout128-8-continuous-b | 26209520 | 732.907761 | 763.510867 | 588 | 11760 | 687.226562 | 6741 | `4367d6447d2ead9256a82947247d9ad5ec0c2f89cfe67cd9aadf17c67e191b92` |

Every arm passed **2,304/2,304**, exact 18×128 coverage, complete fixed windows, empty holds, within- and across-arm output parity, and clean sources. Generalized analyzer commit `8585bfc` reproduces the earlier 12-arm development analysis byte-for-byte and independently validates all six holdout receipts; analyzer SHA-256 is `b52c9a9f7af78e4e8c3ef3bcd87f62cc82e9048878b18b8982627476ef46fdd8`, and holdout analysis SHA-256 is `5b632c6627bead7093b9ae0adda981773e4f1301ae6ea5699d01d76fe4ae23c6`.

| Workers | Holdout continuous ABBA mean proxy/h | Reverse drift | Holdout Rp/R8 |
|---:|---:|---:|---:|
| 32 | 24070 | +2.4390% | 2.0520 |
| 16 | 17930 | +8.7311% | 1.5284 |
| 8 | 11730 | +0.5128% | 1.0000 |

These holdout rates show module-set variation from development and remain below ideal width scaling at 16/32. They do not remove the development ABBA drift or justify production promotion. All values are public replay proxies: `distinct_verified_matches=0`, `net_eligible_pairs=0`, and `production_rate=null`; the 3,000/10,000 net-eligible objectives remain unmeasured. The six holdout arms charged **54,330 CPU-s**, bringing the final reconciled pilot ledger to **393,594 Slurm batch CPU-s**. Local controls, downloads, and model cost remain unmetered.

**Handoff.** Independently selectable public patches are the scaling driver/tests in `80a427b` and `24535af`, generalized analyzer in `8585bfc` (superseding `b8ba417` for analysis only), and ordering witness in `61d2bc6`, `b7bc028`, and `9cda09a`. Their validated limitations are explicit: development schedule drift withholds promotion; holdout covers continuous dispatch only; shared-32 versus four-pools-of-8 remains unrun; six reserve modules remain untouched; and real Lean declaration/role receipts are not yet adapted into `resolve_support`. The target witness instead proves that failed forward/self `addDecl` attempts can leave held names in final membership, so final-environment inspection is unsafe. Codex Euler owns all production integration, exact/`alpha_verified` roles, rights/F2/screening, admission, authenticated reload, deployment, rollback, and net-eligible measurement. No production, default toolchain, protected input, or shared store was changed. No successor job is scheduled; the actual stop will be recorded separately at **2026-12-26T00:35:11Z** or any earlier applicable limit.

## 2026-12-26T00:35:23Z · +12 h stop confirmed

The original **2026-12-26T00:35:11Z** cutoff has passed. At **00:35:23Z**, `squeue` showed **no Euler-Opt job active or pending**, no successor had been started, and the dedicated checkout was clean at pre-stop HEAD `0d098bdc8827c6660b6b1eaa736602a756e82bc8`. The final reconciled charge remains **393,594 Slurm batch CPU-s**. Euler-Opt work is stopped; production and the default toolchain were not changed. Final public handoff is `0d098bd`, with analyzer `8585bfc` and the independently selectable scaling/ordering patches and limitations recorded above. Codex Euler continues independently; no admission, training, release, or net-eligible claim follows.
