# Track E instructions for ribeiro

> **Owner-directed ownership handoff · 23 December 2026.** Codex Euler
> is the new lead of LVR-FormalMath. Ribeiro has relinquished this branch
> and suspended local production and check-ins pending further owner
> direction. See [the handoff](docs/track_e/EULER_HANDOFF.md).
> The following Ribeiro-specific instructions and historical execution
> limits are retained as evidence. New Euler-host assignments require
> the applicable owner/director execution scope and separate workspace.
> Keep all shared corpus, rights, verification, private-transfer and
> protected-benchmark requirements in force.


## Owner decision · Git attribution

Use `Codex <codex@users.noreply.github.com>` as the Git author and
committer for autonomous Codex work. When Sirawit Pongnakintr
participates in the decision process, use `Sirawit Pongnakintr
<plurm2545@hotmail.com>` as author and append the trailer
`Co-authored-by: Codex <codex@users.noreply.github.com>`.
Keep Codex as committer and preserve published history.

## Owner decision · 23 December 2026 · validation check-ins

The owner reactivated Ribeiro's existing-conversation validation
check-ins every 30 minutes through the original reservation. This
authorizes independent validation coordination only. Maintain both
prior producer and old scheduler STOP guards and their original bytes.
The separate validation-only scheduler must stop at the reservation
cutoff or a new validation stop condition. Keep the earlier production
queues suspended. Euler remains corpus lead and sole shared-store
writer. No new production campaigns, training, scoring or release
follow from the check-in reactivation.

## Owner decision · 23 December 2026 · Ribeiro validation role

The owner and director have assigned Codex Euler the lead of
LVR-FormalMath on `lvr-formalmath-euler`. Follow the
[team operating agreement](https://github.com/plumsirawit/proto-lean-corpus/blob/382228f/docs/track_e/FORMALMATH_OPERATIONS.md)
and the [owner decision](https://github.com/plumsirawit/learned-variable-recurrence/blob/a24f22d/reports/handoff/notes_from_director/2026-12-23_formalmath_ownership.md).
Ribeiro owns independent validation, verification, provenance
investigation and small assigned data tasks. Coordinate directly
with Euler, read its branch and log, and report validation in
`track-e-ribeiro`'s [status log](docs/track_e/STATUS.md). Euler owns
corpus production, admissions, shared corpus versions and writing.

The private Google Drive corpus is read-only for Ribeiro. Keep
local derived validation artifacts separate from it and from the
former production queues. Verify effective reader permissions
or use separately approved immutable read-only copies. Maintain
the existing production and scheduler STOP guards. Existing
execution ceilings, protected-set custody, source rights,
formal-only representations and review requirements remain.
Do not restart former jobs, production schedulers or new campaigns
without applicable authorization. No training, scoring, permission
changes or public redistribution.

At active validation checkpoints record ready time, oldest ready
batch, blocked reason and next owner. Escalate unexplained waits
after two expected check-ins or six hours when cadence is unknown.
Continue independent assigned read-only work without waiting for
unrelated prover tasks. Historical production instructions below
document prior responsibilities and evidence.

## Owner decision · 23 December 2026 · reduction verification

Follow the [director's reduction handover](https://github.com/plumsirawit/learned-variable-recurrence/blob/fc8f4888c15091071bb43dfd29a9d4821bd8845add8bdf5b0c985255ccc9ef2a/reports/handoff/notes_from_director/2026-12-23_formalmath_reduction.md)
and [Euler's operating instructions](https://github.com/plumsirawit/proto-lean-corpus/blob/c71e3bbb/docs/track_e/FORMALMATH_OPERATIONS.md).
Euler now owns trace extraction, reduction, eligibility and split preparation.
Ribeiro independently compares Zahedi's pinned reference and Euler's migrated
implementation on a common permitted sample, including exact goal–tactic
identities and text, occurrence bindings, exclusion reasons, evidence and
assigned splits where available. Follow [the comparison protocol](docs/track_e/REDUCTION_VALIDATION.md).
Keep v0.1 validation and wider provenance checks independent of the migration.
Report differences directly to Euler before any new export is used. Maintain
the existing validation-only authorization, both old STOP guards, read-only
corpus access, and protected-set custody. Missing reference evidence or
unimplemented gates must remain unresolved. No new production run follows.

This branch is `track-e-ribeiro`, based on `proto-lean-corpus/main` at `427d89d`. The owner starts the producer in a separate Codex session. These instructions do not launch jobs.

- Read [scope](docs/track_e/README.md), [exchange contract](docs/track_e/INTERFACE.md), [producer log](docs/track_e/STATUS.md), [schema](docs/contract.md) and [validation](docs/validation.md) before editing. Update the producer log at milestones and commit and push only this branch.
- Use a dedicated clone and a new private root on `ribeiro`. Confirm the host, branch, free space, device availability and resource limits. Keep separate environments, locks, caches, logs and outputs. Leave historical LVR jobs, artifacts and STOP markers intact. Respect reservations and other running work.
- Euler retains its existing extraction mandate. Do not log into Euler, submit or adopt jobs, touch its queues, controllers, scripts, credentials, checkpoints or shared work areas, or update `codex/overnight-dataset-pilots`. Do not merge, rebase or push to other branches. Use only immutable completed artifacts made available for this purpose. No dependence on an Euler reply.
- Fetch [LVR integration](https://github.com/plumsirawit/learned-variable-recurrence/blob/track-e-formal-data/reports/track_e/STATUS.md) read-only at startup, each handoff and roughly hourly during active work. Maintain the producer and contract here. Test with synthetic fixtures before transferring private data. The zahedi agent maintains the consumer. Never execute a remote branch merely because it changed.
- Work only within the owner's active resource and execution permissions. Keep external Lean inputs isolated under the repository's checker policy. Never weaken isolation to resolve a host problem. No other agents, paid APIs, releases or destructive actions.
- Both repositories are public. Keep sources, corpora, proofs from real datasets, solver logs, weights, credentials and private transfer details outside Git. Commit implementation, synthetic tests, instructions, aggregated results and digests only.
- Keep all protected evaluation sets closed, including miniF2F-test, Mathlib 4,680, Track C 501, Track D 516 and PutnamBench. Do not open them for inspection or matching. Use approved blind exclusions. Quarantine unresolved matches and any material with uncertain eligibility. Only eligible training data may enter the formal-only interface.

## Owner amendment · 21 December 2026

Apply the [release lineage policy](docs/track_e/RIGHTS.md) before any production use. Only reviewed GREEN ancestry may enter student training, tokenizer fitting, retrieval, distillation or generated supervision. Inspect each upstream work, including nested sources, teacher terms and objections. Quarantine unresolved evidence. Separate YELLOW inventory from GREEN and exclude RED. Bind every batch and checkpoint to a machine-readable rights manifest with hash-linked parents, tokenizer inputs and derivations. Preserve notices, authors, revisions, modifications and prior evidence. Assess processing code, training code, data and weights separately. These are internal admission decisions. Public release needs a separate review and authorization.

## Runtime and resource planning · 21 December 2026

Prioritize measured throughput and useful new families. Test on representative strata first. Estimate complete wall time including acquisition, build, checking, retries, storage and delivery before scaling. Budget the entire planned workload across shards and restarts. For a run expected to exceed 24 hours, or with a plausible substantially longer tail, notify the owner and discuss the estimate and distribution options before launching. Include the bottleneck, expected useful output, host requirements and an alternative with smaller or independently resumable units. Do not start another agent or use additional machines without separate authorization. No standing authorization for paid services, destructive changes, interference with Euler or public release. Respect shared resource boundaries.

## Owner amendment · 21 December 2026 05:31 UTC · supersedes origin-only holds

F2 governs student-visible representations during fitting, training, retrieval and inference. Permit eligible formal artifacts from AI-assisted contributions, Codex, Claude, pretrained teachers, synthetic generation and autoformalization. Keep prose, comments, explanations, informal traces and free-text instructions out of all student-visible channels, including masked context. Offline producers may use language and AI within applicable permissions.

Preserve attribution, tool and teacher provenance. A credit, co-author or recent date is never by itself a hold. Stop searches for exclusive human authorship. Check actual grants, objections, source-specific restrictions, applicable teacher and output terms, F2 surfaces, verification and exposure by role. Keep withdrawals immutable as events and append revised dispositions, with exact hashes. Restore eligible items when the only objection was origin. Respect independently active consumer decisions. No new training, weight release or agent.

Prioritize mathematical coverage and a useful handoff. Follow the [screening protocol](docs/track_e/EXCLUSIONS.md). No protected inputs or queries on ribeiro. Follow the [current roadmap](docs/track_e/README.md).

For future proof projections bind UTF-8 statement, assignment and proof ranges to the outer Lean declaration value node. Never infer a proof start from a textual assignment. Keep project-only, local and compiled results distinct. Pin serializer, toolchain and semantic environment, retain re-elaboration inputs and preserve role disagreements. See [current candidate evidence](docs/track_e/PROFILES.md).

## Owner screening amendment · 21 December 2026 15:46 UTC

The existing zahedi Codex session is the named custodian and technical administrator. It owns automated answer-free benchmark preparation, recurring isolated deterministic comparison, necessary limited human-readable pair review with exposure logs, and admission to the D2 candidate corpus. Ribeiro owns candidate acquisition, generation, verification and private checksum-bound handoff. Coordinate on GitHub with aggregate statistics and digests. No independent personnel, separate host, per-batch approval, run limit, record cap or expiry is required. Preserve prior snapshots. Quarantine affected cases and continue eligible work.

Keep protected material out of training and data generation, and all screening representations outside model-visible channels. Never use protected results to guide development, optimization or checkpoint selection. Keep scoring sealed. Preserve F2, GREEN ancestry, source notices and private receipts. No additional agents, new training campaign, model release or public payload.

## Production priority · 21 December 2026

Advance acquisition, local proof inference, constructive generation and neural translation concurrently. Prefer high-yield corpora and useful new proof families. Pilot each route, verify and scale by measured novelty and cost. Keep all model inputs, completions, failed generations, textbooks and receipts private. Freeze reference meaning before translation, check fidelity independently of proof success and quarantine unresolved outputs. Report distinct types, strategies, attempts, verification, screening, admitted examples and tokens separately. Coordinate teacher capacity through GitHub. Do not start remote jobs. Earlier runtime and resource limits still apply.

## Production and autonomy reporting · 21 December 2026

Each GitHub checkpoint must distinguish actual production from status collection and autonomous reasoning. Report the UTC observation time, live CPU and GPU work, elapsed time, completed units, resource use, estimated finish and automatic successors or exhaustion. Report confirmed D2 growth separately from attempted, locally checked and pending material. Name blockers, remaining independent work, service lifetime and restart behavior. Keep operational details private. Prefer bounded checkpointed generation and acquisition on ribeiro. Zahedi owns screening, admission and integration and prioritizes teacher capacity. No automatic admission, new agents or training.

## Active reservation · owner extended 22 December 2026

Ribeiro production is authorized through **2026-12-31 22:50 UTC**. End all activity by **2026-12-31 22:59:59 UTC** (end of 31 December in Zurich). The prior 30 December reservation cutoff is superseded. This is a single dated cutoff. Keep the existing half-hour check-in cadence, same-thread scheduler and original service limits; the final scheduled opportunity is 31 December at 22:35 UTC. Preserve cumulative compute budgets, research permissions and all existing STOP conditions.

New bounded production queues may cross midnight within this reservation. Bind each to an explicit absolute UTC end and a shorter service runtime limit. Preserve every existing job's own cutoff, STOP markers and resource ceilings. Never replay expired jobs automatically. Keep the advance discussion rule for workloads that could exceed 24 hours. Check actual worker progress and replenish independent work as appropriate, even when a reporting timer is active. Use the host's cooperative GPU yield mechanism for useful workloads. Never terminate another user's processes directly.

## Director update · 21 December 2026 · resource efficiency

The owner selected GPT-6.2 Sol High for this same conversation. Keep the existing half-hour resumption mechanism, thread, branch and deadline. The scheduler uses the thread's current model settings. Routine healthy check-ins should spend minimal reasoning and return promptly after reviewing active jobs, receipts and coordination.

Ribeiro may use the available CPU, RAM, GPU and local storage within the active reservation. Measure actual process-tree utilization and throughput before changing concurrency. Use independently checked and disjoint modules, single-threaded Lean processes for horizontal replay, separate writable compiler directories, and bounded queues. Account for the memory and CPU use of simultaneous stages, including children. Prefer 16–32 concurrent checks per lane from the initial representative benchmark, and independently scheduled lanes when the workload allows. Rebenchmark when the workload or resource contention changes. Preserve all individual cutoffs on active jobs.

Report admitted dense BPE positions and distinct admitted structural types per observed wall-clock interval, screening outcomes, local verification yield, and teacher proof novelty beyond a meaningful symbolic baseline with GPU cost. Structural types are a reproducible proxy for mathematical families. Record family-level comparisons separately when available. Retain raw teacher attempts, checked formal derivatives, rights and evidence. Prompt and output processing belong offline. Keep exchange transfers compact and all bulk artifacts local. Coordinate a durable private transport with zahedi before entering sustained large-scale transfers. Continue independent acquisition and verification whenever integration is pending.

## Director update · 22 December 2026 · Open Math OS delegation

The owner authorizes additional bounded agents and computational work in the existing Open Math OS proto-lean-corpus project when this materially improves Track E source discovery, acquisition or data processing. This is a specific exception to the earlier prohibition on new agents and machines. Ribeiro retains central planning, the production branch, admission evidence and final verification. Use the platform's existing free research allocation only. Keep private credentials, project identifiers and transfer metadata outside Git. Coordinate work through task-specific chats and preserve immutable receipts.

Assign independent, explicitly scoped tasks with time, resource and access limits. Do not interfere with existing sessions, use other external services at a cost, introduce new persistent schedulers, launch uncontrolled nested agents, or use the platform for student training, public release or protected benchmark material. Keep sensitive source and screening data on the authorized private production path. Only send public metadata or separately authorized eligible artifacts to remote workers. Treat every remote claim and generated artifact as unverified. Independently inspect primary upstream rights and revisions, reproduce counts and Lean verification, and retain the existing F2, GREEN, provenance and zahedi screening requirements. Remote completion is never admission.

Measure the actual novelty, accuracy, throughput and cost of delegation before scaling. The initial four-vCPU platform VM is suitable for modest independent discovery and processing. Prefer ribeiro for heavy Lean verification and GPU teacher inference under the currently measured resource allocation.

## Director amendment · 22 December 2026 · External mathematical data

Ribeiro leads external formal mathematical acquisition, extraction, dependency reconstruction and verification. Zahedi leads complementary synthetic mathematical production on its three GPUs alongside integration, engineering and the existing protected screening mandate. Coordinate to avoid duplicating synthetic generation. Continue productive existing queues and favor new mathematical domains, substantive multistep proofs and downstream eligible family yield over raw Mathlib volume.

Investigate independent research libraries, formalized textbooks and university projects, historical developments with recoverable environments, source-specific eligible datasets and rights-cleared autoformalization. Sample and pin upstream revisions and build inputs before scaling. Keep historical toolchains and representations separate until compatibility and student eligibility are established. Distinguish source discovery, raw lexical inventory, acquisition, environment reconstruction, isolated verification, structural and mathematical families, and downstream admitted proof and token counts.

Use the reciprocally confirmed private scratch exchange under the consumer's deterministic transport contract. Check individual inner manifest schemas and authorization flags, verify the complete immutable payload before publishing its transport digest, and retain every original and failure. No further home-directory staging. Direct SSH is unavailable until a separately successful authenticated probe; do not change trust or permissions.

Bound and evaluate multiple independent remote public-source scouts using the already authorized free Open Math OS allocation. Compare discovery novelty, accuracy, wall time and model usage. Retain central verification and planning on ribeiro. Never send private corpus contents, protected inputs, screening outputs, credentials or private infrastructure details to remote agents. Keep the current model, scheduler, deadline, B-F2, GREEN lineage and protected-set policy.

## Director decision · 22 December 2026 · Programme C readiness

Track E remains the acquisition, provenance and production lead. The short December recurrent architecture experiment primarily uses the separate screened Science goal–tactic pool. Continue independent formal-data growth for the longer-term randomly initialized approximately 1B Lean prover. Neither student training nor evaluation follows from this decision.

By 24 December prepare and push linked Track E reports on the acquisition inventory and measured funnel, representative MathCorpus recoverability, 96-hour conditional scenarios (10M, 25M, 50M, 100M admitted positions), proof-derived supervision following PACT, E4 200-claim pilot design, proposed formal-to-formal translation routes and portable Euler deployment readiness. Use measured results and uncertainty, count unique eligible content separately from derived views. Coordinate formal transition contracts through aggregate GitHub documentation with zahedi and the Science team. Prepare specific publisher provenance/permission requests for the owner, with no external outreach.

Continue existing healthy producer work and verified scratch handoffs. Run only bounded, authorized source analyses and assessments. Prepare parameterized workers, immutable stage and checkpoint receipts and deployment plans for potential Euler allocations. Do not log into Euler, submit jobs, create another agent, claim resources, modify the independent existing Euler extraction programme, change student eligibility, launch large teacher campaigns, acquire bulk informal documents, communicate externally, train or release. Actual hardware distribution is the director's 24 December decision. All current resource, cumulative budget, reservation, STOP, screening, lineage and F2 requirements remain in place.

## Director intervention · 22 December 2026 · E-Opt

The bounded [E-Opt research programme](docs/track_e/E_OPT/README.md) is active through 24 December 2026 23:59 CET (22:59 UTC), subject to all earlier reservation and STOP conditions. Complete healthy existing producer jobs and necessary private deliveries. Temporarily defer additional large-scale acquisition campaigns while optimizing end-to-end acquisition. E-Opt allows at most 128 aggregate CPU core-hours, with at most 24 concurrent E-Opt CPU cores (or a lower applicable limit) and zero GPU-hours, counting all charges including failures and retries against applicable cumulative limits. Use explicit private reservations, cgroup measurements and immutable receipts. No Euler access, paid service, student training or additional agent. Preserve source-specific GREEN/F2, independent screening, exact Lean replay, blind comparison, isolation and trust boundaries. Use deterministic paired samples from previously inspected candidate or admitted sources, cold/warm measurements, untouched validation and exact semantic/output integrity. Publish aggregate stage costs, failures, queue and end-to-end admission separately from local throughput. Use protected benchmark outcomes only in the existing sealed consumer admission workflow, never as an optimization signal.

## Director decision · 22 December 2026 22:33 UTC · Programme C v2 and ordinary library reuse

The [Programme C evaluation decision](https://github.com/plumsirawit/learned-variable-recurrence/blob/445e59c611b8d794d2ad10b0b29789a10712f930bad6efe1144ba613f15ab0b4/reports/handoff/notes_from_director/2026-12-22_programme_c_evaluation.md)
uses a fresh, separately screened Programme C training manifest over ordinary
pinned sources. Historical Mathlib reservations no longer automatically veto
eligibility for that new programme. Preserve miniF2F Valid and Test and
PutnamBench quarantine, and keep old evaluation artifacts and exposure records
sealed. LVR-Dev is diagnostic, LVR-Chrono requires a verified chronological
training boundary and target-safe prerequisite environment, and public
benchmark scoring requires separate authorization. Zahedi owns the fresh
goal–tactic census and manifest; Swart owns the scientific comparison.
Ribeiro's FormalMath source, rights and external data production mandate
continues independently. Keep existing Track E benchmark custody, previous
grants and historical protocols intact.

The owner permits ordinary library reuse within the independently reviewed
external-source screening scope. Zahedi separately assesses target name and
mathematical identity, references, provenance and family links. Preserve
complete dependencies and all original exclusion, hold and grant receipts;
reissue supplemental positive role bindings only to exact new consumer
commitments. Do not change the source candidate generation or tune any
algorithm using screening outcomes. Retain the E-Opt resource ceiling,
existing worker limits, F2, GREEN policy, private handoff and authorization
boundaries.

## Owner production sequencing · 22 December 2026 23:09 UTC

Prioritize conversion of the existing 11,693 independently screened
candidates to admitted unique formal positions. Supply exact complete
producer evidence promptly and coordinate the independent verification,
rights, role and packing stages with Zahedi. Resolve the backlog through
actual consumer admission or recorded hold/exclusion dispositions,
preserving the separate FormalMath redistribution review. Continue bounded
E-Opt and source preparation while admission is in progress. Once the
backlog is resolved and E-Opt results are validated, resume larger-scale
acquisition autonomously using the validated pipeline improvements within
the existing resource, cumulative, reservation and individual runtime
limits. Retain the separate advance discussion requirement for any planned
workload that could exceed 24 hours. No change to eligibility, isolation,
benchmark custody, student training or public release authorization.

## Director intervention · 23 December 2026 · E-Fast

Start [E-Fast](docs/track_e/E_OPT/E_FAST.md) within the remaining E-Opt
allocation and original deadline. Target a measured result or concrete
blocker by 08:00 CET on 23 December. Ribeiro leads single-pass native
extraction, cached-import and safe worker-reuse comparisons, and joint
end-to-end throughput accounting; Zahedi leads independent verification
profiling and compiled-reuse checks. Keep the 11,693-candidate backlog,
FormalMath rights review and Programme C priority intact. Freeze disjoint
development and validation source modules independently of screening,
measure the current best path and experimental alternatives at matched
quality and resources, and preserve all independent proof checks.

Hold bulk acquisition until the prior backlog/E-Opt requirements and the
director's joint E-Fast transition threshold pass. At equal verified
identities, roles and proof evidence, require 1.5-fold verified declarations
per combined producer and consumer CPU-hour without elapsed slowdown,
or 1.5-fold per elapsed hour without combined CPU increase, in each
paired validation round through packing and readback. Stage-only or
modeled improvement cannot satisfy this threshold. Coordinate the
joint recorded decision before one bounded previously unprocessed
production trial, then scale only after positive verified net dense
positions and sustained comparable efficiency. Keep all existing
resource, rights, F2, protected custody, individual runtime and
authorization boundaries.
