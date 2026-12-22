# E-Opt H2 · coherent immutable environment verification

22 December 2026, development experiment. Four simultaneous role workers
frequently share a fully built native environment, yet each hashes the same
library files before and after its work. Existing candidate, source rights
and independent consumer verification remain required. Measure whether a
coordinator can verify the complete byte inventory once before and once
after a coherent group of read-only checks, publish only after final
integrity validation, and avoid identical file traversal and cache
contention. Only the trusted coordinator's disjoint task set can share
this verification. No cross-service cache hit inferred from timestamps,
no change in isolated Lean, no new dependency rights or admission.

## Paired development measurement

Same immutable InfoGeometry expanded environment (117,224 library entries)
and exact compiler/build/library pins. Four logical workers each rehash the
entire library before and after in parallel versus a shared whole-inventory
check before and after. Two alternating rounds; each check rehashes all
regular non-symlink members and matches the full pinned inventory.
The filesystem is shared and the initial cache state was unmeasured.

| Arm | R0 wall s | R1 wall s | R0 CPU s | R1 CPU s |
|---|---:|---:|---:|---:|
| Four per-worker pre/post checks | 334.28 | 326.44 | 594.19 | 578.62 |
| Shared pre/post checks | 52.22 | 52.36 | 52.22 | 52.36 |
| Stage ratio | 6.40x | 6.23x | 11.38x | 11.05x |

All checks reproduced the same exact inventory. The concurrent redundant
hash workload has substantial additional cost on this host. Whole service
1,277.68 CPU seconds (1,278 charged), 765.58 wall seconds and 385 MB peak
memory; physical I/O metrics unavailable. Zero GPU. Frozen plan
`44ab630426c434c5141096b73a01360e8421162c067ec0bd2ad50356ae1851a7`,
completed receipt
`953e70a4ca4560876ac84a77717b7c887f4f844f0eea318d149691c11811f3e4`.
This measures exact environment verification alone. No production or
end-to-end speedup follows on its own.

## Independent validation preregistration

Use the already reviewed, different DifferentialGeometry additional native
environment (180,557 library entries). Freeze four independent source
modules across four prefix-length strata with three source-bound claims
per module. Each arm performs the same original and fresh-name isolated
Lean proof checks. The baseline does full inventory pre/post per module
worker. The coordinated arm performs the same full inventory pre/post
around the entire set of four parallel module workers. Require every
verified inventory to equal the exact committed file map and compare
each paired Lean receipt's source, output, compiled owner, axioms, type
and proof references. Record all unresolved and failed checks and preserve
inputs, timing and private receipts. Use two alternating rounds. The
first H3 and shared consumer validation cohorts remain independent of
this experiment's operation; do not consult consumer selections.

The [inventory helper](../../../src/lean_corpus/track_e/environment_reuse.py)
retains exact file coverage and content rehash. The worker owns its
read-only environment for the complete group and its Lean invocations
mount those dependencies read-only. Final integrity failure holds the
entire affected group. No output is admitted or transferred from this
study. Bound validation to four CPU cores, 32 GB and at most 45 minutes,
zero GPU, and retain all reservations, STOP conditions and failures.

## Independent Lean validation result · 22 December 23:35 UTC

The separate exact DifferentialGeometry environment contained 180,557
library files. Four module strata and twelve fixed claims each ran
original and fresh-name isolated replay. All 24 proof checks per round
had identical substantive receipt fields across the two arms. All twelve
claims remained independently paired and stable in both arms in each
round, with no unresolved checks or disagreements. The exact full
environment inventory matched before and after every required group.

| Arm | R0 wall s | R1 wall s | R0 CPU s | R1 CPU s |
|---|---:|---:|---:|---:|
| Four independent pre/post inventories plus Lean replay | 461.24 | 482.18 | 915.49 | 949.13 |
| One coherent pre/post inventory plus the identical Lean replay | 151.53 | 152.09 | 238.02 | 238.28 |
| Paired stage ratio | 3.04x | 3.17x | 3.85x | 3.98x |

Full validation service 2,341.80 CPU seconds (2,342 charged), 1,247.93
wall seconds, 7.01 GB peak memory, zero GPU. Frozen validation plan
`2f1987685a839c4100a96b6093d6d3bcd3549a375da21c372354cd9a9a283019`,
completed receipt
`f9dc60a9901e50d21cc876ca920492a06a9c272dbbc989cc74d5271dc8331be8`.
Results reproducible across both source environments and, for the validation
scope, actual independently isolated Lean work. This supports the coherent
shared-verification optimization for source-pinned read-only worker groups.
A new production service must keep exact pre/post hashes and stage outputs
until successful final integrity validation. The improvement is measured
for the tested replay-plus-environment stage; full acquisition, screening,
role rights and packed admission remain separate.
