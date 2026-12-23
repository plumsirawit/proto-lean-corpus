# E-Opt H4 · complexity-aware independent module queue

Preregistered 22 December 2026 at 23:41 UTC. The previous production
worker groups dispatch module tasks in stable path order to independent
single-threaded Lean processes. Large prefixes and difficult elaboration
can leave long tails after many slots become idle. Test a deterministic
longest-prefix-first ordering as an inexpensive source-local complexity
proxy. Keep dynamic dispatch, identical claims, independent isolated
verification, and the same number of slots. Neither source choice nor
ordering uses any screening outcome.

Development sample: all three complete producer-side final-breadth
DifferentialGeometry source scopes, independent of downstream positive
members. Select 32 distinct source modules (eight in each quartile by
maximum eligible declaration-end byte offset), in fixed hash order
within each stratum. Recheck one exact original and fresh-name claim per
module from its maximum-end eligible source proposal. Freeze the
original source revision, candidate scope, compiler, native library
inventory, source bytes and exact row hashes before both arms.

| Arm | Scheduling |
|---|---|
| Existing FIFO | Dynamic worker pool in stable source-path order |
| Complexity-first | Same dynamic pool, descending maximum prefix bytes with stable source-path tie order |

Both arms perform one complete exact read-only environment inventory check
before and after the coherent group, using the [independently validated
H2 procedure](ENVIRONMENT_REUSE.md). All 32 original and fresh checks
must satisfy the existing per-row verification policy. Compare each original
and fresh substantive receipt across arms, record all mismatches, failures,
unresolved checks, module elapsed and start time, actual cgroup CPU and
peak memory, and replay-only and complete arm wall time. Repeat twice and
alternate arm order. No filesystem-cold claim. The private per-arm receipts
are sealed after the final successful library verification. Neither arm
grants any use or admission.

The bounded job uses eight CPU slots, a 64 GB service ceiling and at most
40 minutes, zero GPU. No other resource changes or new evaluation exposure.
The ordering implementation is
[replay_schedule.py](../../../src/lean_corpus/track_e/replay_schedule.py).
If the paired stage gain is negligible, retain existing path-order dispatch.
A meaningful reproducible improvement with unchanged proof evidence merits
a separate-source validation. Conditional source and role admission,
actual distinct dense positions, and end-to-end producer plus consumer
cost remain independently measured.

### 23 December 00:06 UTC · Failed start reconciled

The first development worker froze the sample and completed its initial
environment inventory but stopped before any Lean replay because the
private driver omitted the module qualifier on `order_modules`. Preserve
the held receipt `5f724f7daf8507533f000f49984832f9c05fdff3314371f7672a1de244a51652`.
56.46 actual CPU seconds (57 charged), 56.48 wall, 335 MB peak memory,
zero GPU, no completed arms. The corrected separately bounded worker
uses the exact same immutable sample plan
`59effbbf9e784f449c5ec22f80d8c87b07b5babd0e169f754d91dcf2a98ce826`.
Static name analysis passed. No expired workload was replayed and no
comparison semantics, policy or sample changed.

### 23 December 00:27 UTC · Corrected paired result

All 32 fixed module claims remained stable in both arms and both
rounds, with 64 substantive original/fresh receipt matches per round,
no disagreements or unresolved checks.

| Round | FIFO replay wall s | Longest-first replay wall s | FIFO full wall s | Longest-first full wall s | FIFO full CPU s | Longest-first full CPU s |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 54.74 | 54.12 | 162.06 | 161.69 | 487.79 | 486.02 |
| 1 | 54.54 | 54.14 | 161.24 | 161.00 | 485.36 | 484.48 |

Replay wall reduction 1.1%/0.7%, whole-arm wall reduction 0.23%/0.15%.
Negligible gain at measured scale; retain existing FIFO path ordering.
No new held-out run of this low-yield approach. Complete corrected
worker used 1,945.29 CPU seconds (1,946 charged), 647.63 wall seconds,
13.35 GB peak, zero GPU. Completed receipt
`efcaaf03d577e237e2f4dfeaec4eccae880203c9af2b3776fefd4f7fd64a09bb`.
The previous failed charge remains recorded separately.
