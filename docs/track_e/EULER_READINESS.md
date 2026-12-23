# Euler Track E deployment readiness

22 December 2026 · Programme C engineering preparation

**Recommendation:** keep ribeiro as the authoritative producer and acquisition/provenance hub. If confirmed by the director on 24 December, establish a separate Euler compute workstream with its own approved private project workspace and immutable assignment manifests. Zahedi remains the screening custodian and final corpus integrator. The independent original Euler extraction project retains its mandate, jobs, branch, caches and ownership. No login, job submission, storage reservation, new agent or new resource assumption occurred while preparing this report.

## Ready now

- [Portable shard driver](../../src/lean_corpus/track_e/portable_worker.py) is an executable Python module selecting one reviewed manifest index. One task binds a pinned trusted stage script and its exact arguments, source/environment input hashes, explicit host pattern, private workspace, parent tasks, CPU width, fixed absolute UTC deadline and ≤24h individual runtime. The CLI checks the exact software commit and tracked-tree cleanliness. It respects STOP and affinity/Slurm CPU bounds, sets child threading defaults, uses one private per-attempt writable directory and shard lock, records immutable start/completion receipts, rehashes declared outputs, and validates dependent receipts. Exit is successful only after output checksum readback. No student use is authorized by a result. A completed repeated invocation validates the original output without executing a duplicate task.
- The worker handles TERM, INT and USR1 by stopping its own process group, keeping partial evidence. A deliberately resumed interrupted task must have an intact frozen manifest and original cutoff. Timeout, failed output, failed child, expired and uncertain supervisor-loss attempts do not automatically restart. Central assignment must explicitly reconcile stale attempts and actual scheduler cgroup cleanup. It does not submit jobs or inspect external benchmarks.
- [Synthetic fixture tests](../../tests/test_track_e_portable_worker.py) cover dependency waiting, idempotent success, corrupted outputs, STOP, digest drift, failed/invalid output, timeout, original cutoff, immutable attempts, resource and input guards. They passed locally along with existing [serial trusted dispatch tests](../../tests/test_track_e_worklist.py). Cluster behavior and isolation still require authorized host validation.
- Existing independently tested building blocks are [adapters and environment reconstruction](../adapters.md), [checker policy](../validation.md), `track_e/cold.py`, `internal.py`, `boundary.py`, `bridge.py`, `inventory.py`, `source_review.py`, `projection.py`, `original.py`, `teacher.py`, `worklist.py`, and `transport.py`. Reuse them under private, parameterized stage wrappers. The current native acquisition and replay queues use local path/toolchain pins and systemd; they must be translated into reviewed private stage manifests and wrappers for a different host. Existing Euler submission scripts are independent and out of scope.

### Immutable manifest contract (`track-e/portable-work-1`)

A private JSON manifest contains `schema`, exact `software_commit`, authorized `host_pattern`, absolute `expires_utc` (Unix UTC integer), `uses: []`, `training_authorization: false`, and ordered `tasks`. Each task has a unique `id`, trusted relative Python `script` and `script_sha256` (under the checked code root), literal `args`, relative workspace `inputs` mapping to SHA-256, positive `threads`, `seconds` (≤86,400), absolute `deadline_utc` no later than manifest expiry, and earlier `parents` task IDs. Include reviewed stage parameters, source and toolchain receipts in input files, and freeze the manifest exact byte hash separately. The coordinator must ensure disjoint non-overlapping source/module or target assignments before issuing the plan and preserve the overall compute budget and campaign runtime independently of per-job limits.

Each trusted stage reads `TRACK_E_WORKSPACE`, `TRACK_E_TASK_DIR`, `TRACK_E_THREADS`, `TRACK_E_DEADLINE_UTC` from its environment. It performs the existing source, rights and Lean isolation gates, checkpoints completed work within its assigned directory, and writes `result.json` with `files` mapping exact relative regular output paths to SHA-256, `uses: []` and `training_authorization: false`. The driver independently reads and verifies outputs. On interruption a subsequent explicitly allowed restart receives `TRACK_E_PREVIOUS_ATTEMPT`; the stage must validate prior receipt commitments and every reused partial file. Entire partial logs and failure receipts remain private. The worker alone does not guarantee a stage's isolation or mathematical correctness. Stage scripts must invoke the existing sandboxed checker for external Lean. Return held statuses if that isolation is unavailable.

Invocation shape for a future authorized allocation, with all values supplied by the private ledger. This is an illustrative command, not a submission or verified cluster deployment.

```bash
python -m lean_corpus.track_e.portable_worker \
  --workspace "$TRACK_E_PRIVATE_ROOT" \
  --code-root "$TRACK_E_CODE_ROOT" \
  --manifest "$TRACK_E_PRIVATE_MANIFEST" \
  --manifest-sha256 "$TRACK_E_MANIFEST_SHA256" \
  --cpus "$SLURM_CPUS_PER_TASK" \
  --stop "$TRACK_E_STOP"
```

The driver reads `SLURM_ARRAY_TASK_ID` by default, or an explicit `--index` for a single worker. In a future Slurm wrapper request `--ntasks=1`, resource-class-specific `--cpus-per-task`, `--mem`, `--time`, array concurrency and optional `--gres=gpu:1` according to actual partition policy. Use `--signal=B:USR1@60` if supported and verify that the signal reaches this driver. Preserve scheduler cgroup cleanup. Do not enable automatic requeue until explicit recovery behavior and budget/cutoff accounting have passed adversarial tests. Jobs with incomplete parent receipts return waiting and can be considered by the coordinator after dependency completion. [Official Euler Slurm documentation](https://docs.hpc.ethz.ch/batchsystem/slurm/) and [Slurm array semantics](https://slurm.schedmd.com/job_array.html).

## Production DAG and resource shapes

| Stage | Parallel unit | Coordination / receipts |
|---|---|---|
| Discovery and rights review | Sharded source index, public-origin metadata | Centralize deduplicated source-first identities, exact grants and private acquisition plan. Respect explicit restrictions and official retrieval mechanisms. |
| Acquisition and exact environment | Independent repository/toolchain/dependency closure | One writer per build directory. Freeze original source hash tree, dependency locks and reviewed declarative build recipe, compiler/cache binaries and actual import closure. No shared mutable `.lake`. |
| Parse and proof replay | Disjoint original Lean file/module groups | Read-only compiled environment. Batch original prefix elaboration, independently replay fresh targets, exact syntax boundary, type and compiled-owner/axiom checks. Cost-balance by module/prefix bytes, not raw theorem count. |
| Source-only definition/text projection | Disjoint checked type/value spans | Separate source roles, checked formal surfaces, attribution and parent receipt. |
| Teacher generation | Disjoint fixed targets, batches on one approved GPU replica | Immutable model/tokenizer lineage, offline generation, safe loading, no remote code, attempt IDs, generation budgets and fixed target type. CPU proof checks in separate lanes. |
| E4 | Independent claim groups after frozen dependency DAG | Independently assessed meaning and source rights. Shared definitions version-pinned. Separate statement and proof stages. |
| Dedup/transport | Sharded candidate digest maps, immutable deliveries | One ledger merger applies global family/source/type keys, builds positive-only grants after screening, checks transport digest. Zahedi performs protected comparison and admission. |

| CPU allocation example | Regular replay slots | Illustrative RAM at 4 GiB/slot | Heavy source builds |
|---:|---|---:|---|
| 32 | Four 8-core or two 16-core array elements | 128 GiB total | One disjoint build with explicit threads/memory if useful |
| 128 | Eight 16-core or four 32-core elements | 512 GiB total | Several independent closures staged and scheduled to avoid IO saturation |
| 512 | Sixteen 32-core or thirty-two 16-core elements | 2 TiB across allocated nodes | Separate queue for high-RSS and long dependency tails, avoid idle waits in proof replay |

These are resource classes, not confirmed cluster limits. On ribeiro actual InfoGeometry 238-module native build charged 6,711 CPU seconds and corrected parsing charged 4,336 CPU seconds for 228 successful modules and 5,705 proposals. The 24-proof PACT census largest single process RSS was 3.57 GiB. Large proof elaboration can require substantially more. At each shape, measure actual per-process peak and aggregated cgroup RAM, CPU/elapsed duty, storage read/write, file metadata bandwidth, cache hit, timeouts and independent throughput before expanding. Start with the 4/8/16/32/48-slot progression from [SCALING_PLAN](SCALING_PLAN.md), with internal thread count one per Lean check. Measure source/module classes separately and keep long-tail tasks independently checkpointed.

| GPU example | Teacher placement | Planning estimate and constraints |
|---|---|---|
| 1 RTX 4090 24 GB | One Goedel 8B replica, switch formalizer/prover between bounded stages | ~16–17 GiB prior local 8B peak, 80 output tokens/s assumed for planning. Real KV cache, context/batch limit and free memory must be measured. |
| 4 or 8 RTX 4090 | One disjoint target worker per GPU, independent IDs | ~4×/8× serial useful rate only if source staging, CPU checks and consumer capacity sustain it. No synchronized distributed teacher training. |
| 1 RTX PRO 6000 96 GB | One 8B replica with larger tested batch/context, or one 32B replica for a separately evaluated hard subset | 160 output tokens/s for 8B is an unmeasured planning assumption; ~64 GB bf16 32B weights plus cache. Measure separately before changing models. |
| 4 or 8 RTX PRO 6000 | Independent replicas, route hard strata to larger approved teacher only when useful | Compare newly verified proofs beyond symbolic baseline and accepted positions/GPU-hour. Avoid duplicate prompts and parallel shards competing for the same GPU. |

The existing pinned teacher runner is offline and bounded to small batches. It has ribeiro-specific memory headroom policy. Before deployment parameterize documented device-specific limits under an actual reservation, keep its offline/`trust_remote_code=False`/pinned model validation and exact target/repair gates, and test inference against positive candidate fixtures. No new teacher campaign was started here. For the 200-claim E4 projections see [E4_PILOT](E4_PILOT.md).

## Data locality, storage and transport

Use one coordinator-controlled immutable source/environment store on project-authorized storage, split by exact original revision and full compiler/environment/cache pin. Verify staged node-local inputs and mount read-only for independent checks. Use a separate private per-job directory for outputs, logs, temporary files and partial receipts. Native compilation writes in a unique per-build directory, then publishes a complete content-hashed inventory. Never share writable cache directories between concurrent jobs. Stage large weights once per node where policy permits. No raw artifacts go to Git or shared home storage.

For the 512-core/96-hour scenario (3.44M locally checked candidates), assume 10–100 KB per checked candidate of retained receipt/intermediate evidence before compression, roughly 34–344 GB plus acquisition, native packages, retries and independent proof artifacts. At measured 13.5 KB per one previous geometry offered candidate, the corresponding projection scale alone would be about 46 GB. MathCorpus candidate-hinted raw file inventory is 120.36 GB uncompressed, separate from reconstructed environments. Budget 20–100 GB per simultaneously staged environment until measured and ~100–300 GB per GPU node for reviewed model variants. A final 100M flat BPE array might take 200–400 MB for uint16/uint32 indices if vocabulary and representation allow; separate examples, masks, proofs, receipts and source data are larger. These are estimates, not quotas. Avoid inode-heavy copies on shared storage, preserve exact hashes and no new destructive cache policy. [Official Euler storage documentation](https://docs.hpc.ethz.ch/hardware/storage/) describes storage classes and temporary scope; actual `ls_math` quota and filesystem performance remain unknown.

Central work allocation ledger records source revision/path/hash, ownership, exact build and teacher lineage, task ID and plan hash, assigned resource/time bounds, status, local checks, projection, screening and final admitted counts. On each six-hour and daily checkpoint compare local receipt hashes, completed tasks, active reservations, unresolved attempts, duplicate assignment and queue depth. Use deterministic global compare/merge of candidate identities, and one writer for ledger revision and consumer batch manifests. Exchange compact content-addressed private offers with exact end-to-end readback through an owner-approved transport. The existing ribeiro–zahedi scratch route works for compact grants; no Euler route is assumed. Keep benchmark fingerprints, private corpus contents and teacher artifacts outside public Git and unauthorized machines.

## Remaining preflight before any live Euler job

1. Obtain exact owner-authorized allocation, permitted project directory, CPU/GPU types, time limits, scratch/project quota, scheduler/account and institutional operating rules. Confirm separate workstream identity and non-overlap with the historical Euler project.
2. Test Linux isolation on an actual authorized node using the synthetic harmless/adversarial checks. Bubblewrap, namespace, memory and timeout behavior must satisfy the existing checker policy. If unsupported, pause the affected route and resolve equivalent approved isolation with the director. Do not bypass it.
3. Demonstrate compatibility of Python/Lean/compiler runtimes, dynamic libraries, GPU modules and exact dependency environments, deterministic result/receipt equality and read-only cache staging. Validate shared filesystem locking, atomic rename/fsync and scheduler signals including isolated cgroup cleanup. Validate independent task idempotency and partial checkpoint receipt reconciliation under a preemption simulation.
4. Convert the first productive native scope into parameterized private stage scripts, pin all artifact and dependency hashes, canonicalize paths, prove disjoint assignments and verify complete output for a small fixture array. Use measured CPU/RAM/I/O throughput to choose array shape. Confirm independent screenings and actual D2 capacity. Then use [four-day acquisition scenarios](PROGRAMME_C.md) for resource discussions and explicit authorization of the complete multi-day campaign.

No live Euler process, new compute reservation, student training or screening material was created by the readiness work.

## 23 December · confirmed Euler access and revised production sequencing

The owner reports that ETH Euler access is now available. The actual
allocation, CPU and GPU node types, node-local storage, project quota
and permitted isolation implementation remain to be established through
the director's allocation decision. The recommendation below concerns
a separate future Track E workstream within that allocation.

### Why the production sequence should change

The [second geometry intake](https://github.com/plumsirawit/learned-variable-recurrence/blob/0cc03c2/reports/track_d2/e_opt/REUSE.md)
found an avoidable coordination delay of roughly 6 h 38 min between
producer readiness and the consumer role work. The actual rights pass
took 146 s, and the subsequent complete intake charged 423 CPU-s
including an independent reconstruction. From 1,790 locally verified
proofs, 17 formal holds and four duplicates left 1,769 additional
admitted proofs and 553,518 dense positions. Internal supply is now
4,918,067 dense positions and 31,633 proofs. The private 1,289-pair
release-review candidate remains a separate product.

**Recommendation for the director:** permit bounded audited production
at the current proven pipeline performance as soon as source rights,
environment, resource and admission capacity are confirmed. Keep the
E-Fast 1.5× target as a research and implementation acceptance
criterion. Expansion of a validated baseline could proceed under
a separately recorded sequencing decision while E-Fast development
continues. Retain every independent check, exact output comparison
and protected-set boundary. At present the existing bulk hold remains
in force.

The observed intake's rights, packing and registration costs are for
an already verified and screened cohort. They provide a useful local
service measurement. Complete acquisition throughput must include
source discovery, reconstruction, proof replay, screening, holds,
retries, exchange and the elapsed time spent waiting in queues.

### Proposed responsibility split

| Workstream | Recommended owner and placement |
|---|---|
| Source eligibility, revision and grant registry, private source inventory, global assignment ledger | Ribeiro |
| Independent source acquisition, environment reconstruction, isolated Lean parsing/replay and mathematical source projection at scale | Separate Euler Track E compute allocation under centrally issued manifests |
| Bounded eligible teacher inference and formalization | Euler when GPU allocation and teacher terms are confirmed; target-specific independent verification on CPU |
| Consumer blind screening, rights/role reconciliation, deduplication, final admission, private release projection | Zahedi, with independently authorized parallel CPU throughput where justified |
| Programme C human-trace experiment and scientific comparisons | Existing Programme C owners, with its separately authorized data and evaluation protocol |

The original Euler extraction programme retains its own branch, jobs,
artifacts and recovery state. New Track E work needs an explicitly
allocated workspace and source assignments deduplicated against
completed immutable extraction artifacts where permitted. Ribeiro
continues source discovery, provenance, handoff, stage verification
and coordination using the existing private ledger. Do not move the
entire existing workspace or duplicate authoritative ID assignment.

### First measurement and scale decision

- Establish the resource manifest and confirm isolated Lean and
  scheduler signal handling with synthetic controls. Retain the
  current fail-closed checker and test the portable worker's timeout,
  interruption and duplicate-assignment handling in the authorized
  environment.
- Start an independently bounded 32-core baseline on disjoint
  reviewed source modules. Keep build writers separate, stage pinned
  compiler and dependency caches once per node, and use per-task
  writable scratch. Measure throughput, memory, cache reuse, network
  staging and the downstream admission interval.
- Increase to 128 CPU cores when independent shards are ready and
  their measured resource fit and useful output support expansion.
  Consider a 512-core campaign only with adequate rights-cleared
  feedstock and consumer capacity. Use rolling smaller immutable
  offers to detect backlog and underutilization before scaling further.
- Separate CPU replay and GPU inference queues. Use GPU capacity
  for measured novel proof-family yield and faithful formalization
  on eligible inputs. Reserve CPU verification and independent
  admission capacity in proportion to the measured incoming yield.

Maintain one explicit work queue and completion ledger per producer
and consumer stage. On a terminal stage receipt, the next check-in
should promote an eligible downstream task immediately if its inputs,
budget, bounds and isolation requirements pass. Record queue wait
separately from active computation. Healthy Programme C work may run
alongside independent FormalMath integration within allocated limits.
Use bounded dispatch and backpressure from measured review capacity.
This sequencing uses the existing authorized coordination mechanisms.

The current gap to 10M admitted positions is 5,081,933, approximately
40,656 proof-equivalents at the earlier 125-position sizing assumption.
Retain 25M, 50M and 100M as contingent four-day scenarios. The prior
512-core model of 107.52M over 96 hours requires 100 local candidates
per active core-hour, 70% productive duty, 25% acceptance and 125
positions per accepted equivalent. Those assumptions imply more than
1M newly admitted positions per wall-hour. Current measurements do
not establish that source feedstock and full admission pipeline can
sustain this rate. Start the 96-hour clock only after the director
confirms the campaign, source inventory and downstream allocation.

The requested allocation decision should identify compute and storage
quotas, calendar or cumulative resource budgets, ownership of the
separate Euler workspace, admission capacity and the conditions for
dispatching larger production shards. The portable worker and private
manifest safety model remain ready for the authorized cluster trial.
No Euler login, job submission, new agent, training or release has
been initiated under this recommendation.
