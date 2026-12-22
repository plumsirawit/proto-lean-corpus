# E-Opt · preliminary revised acquisition capacity

22 December 2026. Updated from the [measured historical stages](BASELINE.md),
[H3 held-out validation](PREFIX_RESULTS.md) and [exact-cache census](SOURCE_CACHE.md).
The supplier side measured 8,105 projected structural candidates across three
source cohorts with 74.81 observed producer CPU core-hours. The pooled
108.34 candidate types per observed core-hour is a source-mix estimate
(range 50.2–155.1). Counts are source-local; further cross-source duplicate
or hold losses are downstream. The denominator excludes some earlier setup,
failed stages without receipts, and all consumer stages.

### Why measured replay gains do not yet establish a production gain

The historical pipeline spent 187,676 CPU seconds (69.7%) on proof replay and
38,212 seconds (14.2%) on projection/environment work, out of approximately
269,316 observed seconds. Existing production already employed original
batch replay. H3 demonstrates its substantial benefit for geometry and
InfoGeometry but has no validated extra speedup over that existing route.
The exact replay cache census found zero redundant source-local replay
members among 13,378 disjoint attempts. Even complete elimination of all
projection/environment costs would give only 1.17x on the historical CPU
denominator. Halving both replay and projection/environment costs would
give about 1.72x. Neither is a measured production outcome.

A 3–10x end-to-end improvement requires complementary gains in source mix,
fewer unsuitable attempts, environment reconstruction, stage wait and
independent admission throughput. Fivefold greater final eligible admission
per candidate would give fivefold more positions at unchanged cost, but
there are no newly admitted positions on the measured E-Opt waves. The
previous 9.72% positive screening selection and high hold rate are not
final acceptance or a measured false-positive rate. The custodian owns
unchanged exclusion policy and separate evidence re-examination.

## Conditional scenarios for new dense BPE positions

Use pooled local output 108.34 per observed producer core-hour, illustrative
70% allocation duty, and the previous working average of 125 new dense BPE
positions per ultimately admitted proof-equivalent. Assume 5%, 10% or 25%
final admission independently of the E-Opt optimization, and sufficient
feedstock, storage, consumer throughput and rights review. These are
sensitivities, not measured or guaranteed admission. There is no validated
rate at any Euler allocation.

| Allocated cores | Local candidates / hour | Local candidates / 96 h | New positions / 6 h at 10% | New positions / day at 10% | New positions / 96 h at 5% / 10% / 25% |
|---:|---:|---:|---:|---:|---:|
| 32 | 2,427 | 232,977 | 0.182M | 0.728M | 1.46M / 2.91M / 7.28M |
| 128 | 9,707 | 931,907 | 0.728M | 2.91M | 5.82M / 11.65M / 29.12M |
| 512 | 38,829 | 3,727,628 | 2.91M | 11.65M | 23.30M / 46.60M / 116.49M |
| 1,216 | 92,220 | 8,853,117 | 6.92M | 27.67M | 55.33M / 110.66M / 276.66M |

At 10% admission the scenario yields about 1,354 new positions per observed
producer CPU hour, or 948 per allocated producer core-hour. This excludes the
consumer CPU denominator and unpriced upstream stages. At 5% or 25% final
admission, the corresponding allocation rates are 474 or 2,370.

| Goal (additional admitted positions) | Allocated producer core-hours at 5% | At 10% | At 25% | Wall hours at 512 cores and 10% | At 1,216 cores and 10% |
|---|---:|---:|---:|---:|---:|
| 10M | 21,097 | 10,549 | 4,219 | 20.6 | 8.7 |
| 100M | 210,974 | 105,487 | 42,195 | 206.0 | 86.7 |
| 1B | 2,109,738 | 1,054,869 | 421,948 | 2,060.3 | 867.5 |

The current admitted starting inventory is 3,965,111 positions. A cumulative
10M milestone therefore needs 6,034,889 additional positions; other rows above
describe new supply. For 1B new positions at a 10% final rate and 125 positions
per accepted record, roughly 80M distinct local proof-equivalent offers are
required. Current independently recovered eligible feedstock is nowhere near
established at that scale. Large raw corpora and source file records cannot
be substituted for those offers.

Consumer capacity is a separate bound. The prior optimistic Zahedi work estimate
of four dedicated consumer core equivalents per 100k BPE/hour implies
approximately 20 at 512 cores and 47 at 1,216 cores in the 10% scenario.
At 25% the requirements are about 49 and 116. Actual independent screening,
rights verification and packed admission rates remain unmeasured on the
shared E-Opt cohort. The prior 307k/hour peak packed burst would cap the
512- or 1,216-core scenarios if it were the sustained consumer capacity.
Take the minimum of the measured supplier, consumer, rights-review and
transport rates. No additional capacity is authorized by this model.

## Architecture and storage

Use the existing [Euler deployment readiness plan](../EULER_READINESS.md)
with source- and environment-pinned immutable caches, local stage-in, single
Lean threads and independent Slurm array elements. Start with 32 cores, then
128 after resource utilization and consumer capacity are measured. A
1216-core scenario is 38 independent 32-core elements, or a heterogeneous
mix selected by actual module complexity. At the illustrative 4 GiB/slot
RAM allowance these shapes need 128 GiB, 512 GiB, 2 TiB and 4.75 TiB across
nodes respectively; large-prefix tails need their own bounded memory class.
Retain separate build, parser, replay and projection receipts. Launch
successor projection and compact delivery as soon as immutable prerequisites
exist, with resumable queues and failure guards. Never share writable compiler
directories. The previous near-hour wait after environment readiness was
measured elapsed time with no useful computation; bounded automated
dependency dispatch is a direct target.

The four InfoGeometry expansion offers transported about 5.59 KB per
projected candidate, plus a 24.24 MB shared environment manifest for four
scopes. At the hypothetical 96-hour candidate volumes, that particular
projection encoding would require approximately 1.3, 5.2, 20.8 and 49.5 GB
of cumulative offers respectively (excluding grants, repeated transfer,
other sidecars and environments). At the prior 10–100 KB per checked record
retention assumption the equivalent raw local receipt/intermediate evidence
is 2.3–23, 9.3–93, 37–373 and 89–885 GB. Environment storage of 20–100 GB
per distinct simultaneously staged build remains a planning allowance and
must be measured per source. Avoid copying all environments per job or
staging bulk through small shared exchange areas. Check actual shared quota,
inode limits and node-local storage before distribution.

The overall E-Opt objective remains admitted unique positions per total
producer and consumer core-hour and wall-hour. These provisional envelopes
do not credit any gain to a pending experiment or authorize Euler jobs.

### 22:35 UTC owner-policy update

The custodian independently added 6,867 screened types, producing
7,916/10,789 positive selections under the ordinary-library-reuse amendment,
and selected 4,826/5,077 new InfoGeometry types. The 11,693 additional
positive types remain pending proof, role, rights and final packed
admission. This increases the immediate independently screened work
queue and shifts emphasis to completing existing verification and
metadata handoffs. The conditional final acceptance rates in the
capacity table remain scenarios until the consumer provides actual
admission counts and complete costs. Do not recalibrate thresholds,
source selection or experiments using these screening outcomes.
