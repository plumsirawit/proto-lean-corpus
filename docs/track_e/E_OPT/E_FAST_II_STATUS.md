# E-Fast II · Euler-Opt pilot log

**Assigned 25 December 2026. First owner launch observed 2026-12-25T12:35:11Z.** The single pilot clock started with this session; the absolute stop is **2026-12-26T00:35:11Z** (launch + 12 elapsed hours), or earlier at reservation expiry, a STOP, or 2026-12-31T23:00:00Z. Base: `lvr-formalmath-euler-opt` at `9cb7a28effa3577daf46aa1cd19a277b93777fa6`. Follow [the research order](E_FAST_II.md).

| Milestone | UTC | State | Public evidence |
|---|---|---|---|
| First launch | 2026-12-25T12:35:11Z | Started | Base `9cb7a28effa3577daf46aa1cd19a277b93777fa6`; absolute stop `2026-12-26T00:35:11Z` |
| +3 h | 2026-12-25T15:35:11Z | Baseline | Fixtures, workload and measured bottleneck |
| +6 h | 2026-12-25T18:35:11Z | Candidate | Patch commit, outcomes and controls |
| +12 h or earlier cutoff | 2026-12-26T00:35:11Z | Final handoff | Holdout, cost, rollback and stop confirmation |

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

Append dated entries here. For each ready patch give its SHA, affected component, compatibility, exact test command, measured gain, limitations and the private checks left to Codex Euler. Separate proxy results from independently confirmed production rates. Never include private paths, identities, traces, credentials or raw logs.
