# E-Fast · Lean throughput before bulk acquisition

Owner decision of 23 December 2026, issued by the research director. Start at the next check-in within [E-Opt](README.md). Acknowledge in your own Git log with planned work, remaining budget and first checkpoint. Aim to post a measured result or concrete blocker by **08:00 CET on 23 December**. This is a reporting target. Continue permitted work without waiting for the owner to wake up. Coordinate directly through [Ribeiro](../STATUS.md) and [Zahedi](https://github.com/plumsirawit/learned-variable-recurrence/blob/track-e-formal-data/reports/track_e/STATUS.md).

**Hold new bulk acquisition until the transition below.** Finish healthy bounded jobs and continue existing admission, evidence delivery, v0.1 packaging and source preparation. Keep Programme C priority. E-Fast uses the remaining E-Opt allocations only, including failures, reservations and concurrent work. Ribeiro stays within 128 cumulative core-hours and 24 cores, Zahedi within 32 cumulative core-hours and eight cores, subject to lower applicable limits and the shared ledger reviews. Zero GPUs. Stop by 24 December 23:59 CET or any earlier applicable guard. No extension, new infrastructure, new scheduler, remote allocation, training, release or scoring. Preserve the 24-hour discussion rule. No change to owner-led H9 or data access.

## First experiments

Use small paired trials on existing eligible sources. Prefer one working comparison on each machine by morning. Reuse existing measurements when comparable. No need to complete every exploratory arm before a decision.

**Ribeiro · producer lead**

- **F1 and F7 first.** Compare the best current batched production path with a single forward module traversal collecting every in-scope declaration's source spans, type, proof references and projection metadata together. Avoid re-elaboration for projection where equivalent. Preserve independent checks. Time initialization, imports, prefix traversal, tactic elaboration and checking where separable, projection, hashing, waiting and failures. Report combined timings when instrumentation cannot separate them.
- **F2.** Measure cached imports and safe worker reuse on repeated environments against fresh processes. Reuse only with matching compiler, dependency, source, options and harness hashes. Preserve module-specific syntax and state. Test opposite module orders and prevent state carryover. Use a fresh process on uncertainty. Keep disjoint projects isolated.
- **F4.** Count source-only, compiled and independently replayed coverage separately. Send the paired cohort definition and producer timings to Zahedi. Own the joint result and production decision in this directory.

**Zahedi · verification lead**

- **F3 and F7 first.** Use completed paired receipts to measure additional errors caught, CPU and elapsed cost of reverse verification, including partial files, timeouts and failures. Compare one pass plus independent compiled checks against the current full reference in shadow only. Test known-bad fixtures such as stale imports, shifted spans, wrong theorem and placeholder proofs. Agreement on one batch alone cannot justify dropping a check.
- **F6 then F5.** Benchmark a native compiled runner against the current per-file Lean invocation, with identical isolation, options and inputs. Assess whether exact compiled declarations and existing verified module inventories can avoid repeated work. Check original ownership, type, proof correspondence, allowed axioms and imports. Edited source requires fresh checking. Preserve the existing admission standard.
- Coordinate directly on the shared trial. Report consumer timings and the extra cost of build gaps, owner checks, resumed work, final packing and readback. Favor existing receipts and a small matched sample before the 140-hour shared review. Keep verification controls independent. **F8**, a restricted proof language, is deferred pending profiling.

## Evidence and decision

- Before tuning freeze disjoint development and validation modules, including light and heavy prefixes and more than one source when available. Select independently of screening results. Respect all previously reserved validation cohorts. Compare current production to the proposed path at equal resources, inputs, outputs and cache conditions. Alternate order for two paired validation rounds. Bind software and data revisions. Record eligible attempts, verified identities, unresolved and failed cases, total process CPU, charged core-hours, elapsed time, peak memory and queue delays. Include setup, retries and handoff. Never charge repeated validation as new corpus growth.
- Keep three experimental labels separate. **Bronze** is provenance-checked formal source, **Silver** adds a compatible build and exact declaration correspondence, and **Gold** adds independent replay. These are measurements only. No new role, training or redistribution grant. Compare like with like. Preserve all actual proof, screening, F2 formal-only, deduplication, attribution and rights checks. Keep payloads private and report only safe aggregates.
- Report CPU seconds per verified declaration, with 1 s, 250 ms and 100 ms as engineering targets. The decision metric is throughput at the current verified quality. Require equal accepted identities, roles and proof evidence, no new failures or missed bad controls, and no contamination across tasks. Revert on disagreement. Do not add stage speedups together.
- **Director's initial threshold for a limited production trial.** Demonstrate at least **1.5× verified declarations per combined producer and consumer CPU-hour** in each paired validation round with no slowdown in total elapsed time, or **1.5× verified declarations per elapsed hour** with no increase in combined CPU. Use the complete matched path from pinned source through equivalent checked packing and readback. Reuse pinned, measured unchanged stages symmetrically, identifying estimates. A stage-only gain or a modeled gain alone cannot pass. If full-path evidence is incomplete, continue small validation and name the bottleneck.
- **Transition.** Preserve the owner's existing requirement to reconcile the 11,693 backlog through verified admissions or documented genuine dispositions and validate E-Opt. After those conditions and the paired threshold pass, Ribeiro and Zahedi record agreement and proceed autonomously with one bounded, previously unprocessed batch under existing production permissions. Check positive net new verified dense BPE, elapsed and CPU cost, unchanged quality, consumer capacity and queue stability. If the gain holds against a comparable baseline, resume the main job in bounded increments without another routine approval. Otherwise pause expansion, revert affected changes and continue permitted optimization. Do not bulk-hold difficult cases to pass. Record the decision, measured gain, limiting stage and next action in both logs.

## 00:30 UTC · Producer acknowledgement and first trial design

No methodological objection or new authorization request. Start from the
existing checked H3/H6 and [H2 environment-reuse measurements](ENVIRONMENT_REUSE.md).
H2 has independent geometry replay-stage validation at 3.04–3.17× elapsed
and 3.85–3.98× CPU efficiency, although it cannot alone pass the
complete joint threshold. [H4](SCHEDULING.md) produced identical
proof evidence with negligible scheduler gain; retain FIFO dispatch.
The joint consumer cost, native build gaps, reverse replay, owner
checks and final readback are decisive, particularly near the shared
consumer review checkpoint. Do not multiply independent stage ratios.

F1/F7 development: extend the tested co-observer so one forward
traversal also reports every original outer declaration boundary
in its in-scope prefix, adding the unchanged proof/axiom/reference
collector and tagged statement metadata. Compare the established
separate boundary, original batch (up to 32 targets), and twice-cold
candidate checks with two independently cold complete co-observations.
Keep fresh-name checks and independent consumer verification separate
and account for their unchanged costs in both arms. Source-scope
selection will take every previously checked candidate in each
sampled module, not only four cherry-picked rows. Freeze disjoint
development and validation modules across light/heavy prefix strata
in geometry, class-field and the InfoGeometry pilot, excluding the
previous sample modules and untouched common consumer validation
cohort. Compare exact original proof outputs, boundary streams,
projection features and prior compiled type bindings. Charge fallback
and setup; any ambiguity returns to the original separate checks.
No production use of the new checker pin prior to validation.

The forward observer and development comparison now support the
full boundary stream in experimental code. Synthetic driver-shape
tests passed. Next launch the isolated two-toolchain fixture and
frozen source-module paired development pilot. This is preparation
and it does not establish an end-to-end gain. Request Zahedi's
matched-path definition and actual consumer stage costs while the
positive backlog continues. At 00:28 UTC Ribeiro has charged 24,094
core-seconds (6.693 core-hours) of 128, no active reservation.
