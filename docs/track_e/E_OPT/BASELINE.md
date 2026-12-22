# E-Opt baseline — historical measured producer stages

22 December 2026 · all CPU charges below are cgroup service CPU seconds from completed existing producer processes. Stage wall intervals run from first start to last finish (include concurrent workers and waits). Reused pre-existing source/environment setup not priced unless explicitly listed. Missing startup, prior preparation, failed jobs without recorded CPU, review, transfer, waiting and consumer stages prevent treating these as complete end-to-end admission rates. No protected contents or per-item screening feedback entered this baseline.

| Cohort | Stage | CPU s | First start UTC | Final completion UTC | Wall span s |
|---|---|---:|---|---|---:|
| Differential additional | Source native build | 5,387.2 | 15:06:39 | 15:22:42 | 963.4 |
| Differential additional | Parser + selection | 8,656.7 | 15:06:39 | 15:32:30 | 1,551.8 |
| Differential additional | Proof replay | 39,319.4 | 15:37:58 | 16:08:38 | 1,840.4 |
| Differential additional | Projection + environment | 10,380.0 | 15:39:04 | 16:42:39 | 3,814.9 |
| Differential additional | Positive paired grants (including initial failure) | 4,694.9 | 17:07:30 | 17:28:37 | 1,266.2 |
| Class-field memory recovery | Parser (prior exact environment reused) | 6,040.6 | 15:09:10 | 15:25:57 | 1,007.2 |
| Class-field memory recovery | Proof replay | 69,128.3 | 15:37:58 | 17:08:25 | 5,426.8 |
| Class-field memory recovery | Projection + environment | 5,338.6 | 15:39:04 | 17:19:04 | 5,999.1 |
| Class-field memory recovery | Positive paired grants | 2,504.7 | 18:06:48 | 18:15:55 | 546.2 |
| InfoGeometry expansion | Source acquisition and official dependency preparation | 394.5 | 15:40:25 | 16:43:44 | 3,799.3 |
| InfoGeometry expansion | Prior exact native context and environment | 4,450.8 | 16:16:51 | 16:48:19 | 1,888.5 |
| InfoGeometry expansion | Expansion build, parser (including failure), plan | 11,177.0 | 16:45:46 | 17:12:56 | 1,629.7 |
| InfoGeometry expansion | Eight proof replay lanes | 79,228.2 | 17:21:33 | 19:16:20 | 6,887.5 |
| InfoGeometry expansion | Four projection lanes | 22,493.1 | 17:22:55 | 19:41:33 | 8,319.0 |
| InfoGeometry expansion | Environment audit/packing incl failed attempt | 128.9 | 19:14:51 | 19:42:20 | 1,649.1 |

| Cohort | Producer CPU core-hours observed | Exact proof proposals | Locally projected distinct types | Consumer preliminary positive | Final incremental admitted positions at last checkpoint |
|---|---:|---:|---:|---:|---:|
| Differential additional | 19.01 | 2,640 | 1,870 | 106 | 0 |
| Class-field memory recovery | 23.06 | 2,162 | 1,158 | 108 | 0 |
| InfoGeometry expansion | 32.74 | 5,705 | 5,077 | pending | 0 |

The local throughput is respectively 98.4, 50.2, and 155.1 projected distinct types per observed producer CPU hour. These are incomplete denominators and candidate counts. The larger InfoGeometry number includes all eight expanded replay lanes plus shared compiler and library preparation and the earlier pilot costs, excluding unrelated prior definition work. All three counts yield zero newly admitted positions at the consumer’s current snapshot. This remains a measured backlog, not an estimate of final yield.

## Untouched common validation offer

Zahedi and Ribeiro pinned `e-screen-infogeometryexpansion0-20261222-01` before the consumer examined its screening outcomes. Exact private validation commitment `725f32e5fb9a059ffe0a1c3c45a008a235835836f94edf7b0276c775b1c381f6`. The direct projection service CPU was 5729.4 s, started 17:22:55, finished 19:41:28 UTC (wall span 8313.3 s including parent receipt wait). Shared eight-lane replay CPU was 79,228.2 s and the corresponding four-role projection CPUs were 22,493.1 s. The candidate cohort has 1,270 distinct structural keys, 6,991,855 transport bytes; exact environment shared across four scopes totals 24,243,168 transport bytes and 117,224 native library records. The four projection outputs were sealed around 19:40–19:41 UTC, the shared environment 19:42:20 UTC, and verified private transfer around 20:39 UTC. The roughly 57-minute queue delay after shared environment readiness is an observed operational gap, not compute. Time to final consumer admission/pack remains pending.

The shared source/environment costs stay attached to the entire four-cohort transaction. Any per-cohort proportional allocation is an explicit scenario and cannot be counted twice. Source/role notices, native dependencies, exact compiler and proof patterns remain independently checked. The validation cohort is excluded from producer experiment tuning.

## Consumer baseline and bottlenecks

The [independent E-Opt consumer report](https://github.com/plumsirawit/learned-variable-recurrence/blob/50b639a/reports/track_d2/e_opt/REPORT.md) records 10,789 offers, 1,049 positive selections, 9,738 unresolved holds and two overlap exclusions. 667 of the first 728 positives survived paired replay and compiled identity checks, 213 later selections passed two-role preflight. No additional final admissions. The 90.26% hold rate is a major throughput constraint before terminal verification, but unlabeled holds do not establish false positives or recoverability. The [H9 audit](H9.md) is controlled independently at fixed thresholds. Producer supplies entire-cohort source evidence independently of outcomes.

Historical producer bottlenecks include heavy original/fresh replay, projection with repeated source elaboration, rehashing large exact environments and time waiting for the next stage. Cold original module elaboration and source-prefix length vary widely. Consumer measurements show native build and independent replay dominate, with much smaller metadata and pack costs. The downstream 1.80 s append versus 19.54 s full build is a paired microbenchmark and cannot be equated to a 10.9× end-to-end improvement. Shrinking the number of held unresolved source families and reducing repetitive source-local verification without changing the admission policy are the central study questions.

The actual baseline has zero incrementally admitted positions for these exact waves. A producer throughput gain cannot be credited as an end-to-end speedup until the same untouched validation cohort has a verified positive packed delta, complete producer and consumer CPU costs, and full elapsed delivery-to-admission time.
