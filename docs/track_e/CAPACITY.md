# Sizing a complete training pass

**Updated 05:42 UTC.** [Zahedi 0480465](https://github.com/plumsirawit/learned-variable-recurrence/blob/0480465/reports/track_e/STATUS.md) confirmed v5 with the restored v3 tokenizer, 3,039,748 dense content tokens, 14,831 portable whole proofs and 720,660 supervised labels including segments and EOS. Both restored pilot decisions represent three alternatives once, outside v5. No training or release approval.

**21 December 05:38 UTC.** [Revised decisions and supply](READMISSION.md) supersede origin-only holds. Three raw alternatives restored for the original proof scope. No new statements or training authorization. Read the [latest producer entries](STATUS.md) for subsequent consumer decisions.

Plan a versioned core that fits one measured training pass. Keep independently useful verified work beyond the pass budget in separate private, indexed batches. Preserve distinct strategies for later experiments. Default to one representative per theorem family before adding secondary paths. Measure topic balance, statement diversity, proof lengths, dependency reuse and success over cheap automation within each batch. Do not extrapolate from compressed bytes or proof attempts. A small pack cannot establish adequacy for the 1B model.

## What has been measured

The [withdrawn 126M run](https://github.com/plumsirawit/learned-variable-recurrence/blob/85dc505/reports/track_d2/demo/RUN.md) provides historical timing only. On three L40S cards D2 measured 191,343 dense predictions/s and 25,879 response labels/s during updates. 2,949,120 predictions and 712,212 labels correspond to 42.9 update seconds. Reservation time was 113.20 seconds including setup, recovery and checkpoints. The historical withdrawal is retained in the decision graph. Their counts cannot size the replacement without retokenization.

## Sensitivity for the future student

Obtain exact counts with the replacement approved tokenizer at zahedi. Count dense predictions including boundaries, supervised labels including EOS, packed positions, padding, partial records and the final tail separately. Use end-to-end timings for the target architecture, context distribution and device allocation. A mixed pass takes dense predictions divided by aggregate dense rate, plus response labels divided by aggregate supervised rate, plus non-update time. Include actual stage overheads and a slower measured throughput bound before launch.

The [calculator](../../src/lean_corpus/track_e/capacity.py) gives these **illustrations only** with one label per four dense predictions and one hour overhead. No measurement of a 1B run or authorization to train. Column headings give dense predictions, with labels additional. Last column gives the maximum dense count in eight hours at that mix.

| Assumed aggregate dense/s and labels/s | 100M | 500M | 2B | 10B | Eight-hour capacity |
|---|---:|---:|---:|---:|---:|
| 10,000 and 1,500 | 8.41 h | 38.04 h | 149.15 h | 741.74 h | 94.5M |
| 25,000 and 3,500 | 4.10 h | 16.48 h | 62.90 h | 310.52 h | 226.2M |
| 50,000 and 7,000 | 2.55 h | 8.74 h | 31.95 h | 155.76 h | 452.3M |

Use the measured slower bound to select a complete family-preserving subset. Request the consumer's actual deduplicated counts, rejected and masked examples, and update-rate estimates at the next sizing checkpoint. Start with high-value increments, reassess marginal coverage, and avoid treating 100M through 10B as quotas. For producer workloads time stratified acquisition, building, checking and delivery separately. Include retries, cold starts and tail latency. The 24-hour owner discussion threshold applies across an entire planned workload, including all shards and restarts. A shorter conservative estimate confers no launch authority.

## Consumer checkpoint at 03:25 UTC

[Direct v3](https://github.com/plumsirawit/learned-variable-recurrence/blob/0b1fd92/reports/track_d2/night/V3.md) now reports 3,034,966 dense content positions, 3,074,197 including EOS, and 748,131 supervised labels including EOS. These are candidate counts. No training throughput for the replacement pack or the 1B target has been established. Preserve the full final tail when estimating a complete pass.

## Consumer checkpoint at 04:55 UTC

[Independent direct v4](https://github.com/plumsirawit/learned-variable-recurrence/blob/0192bde/reports/track_d2/night/V4.md) has 1,380,517 dense content positions, 1,400,051 potential shifted predictions and 7,755 whole supervised proofs. No E use. D2 requests incremental coverage accounting in 98,304 new predictions or approximately 3,400 new supervised labels. Report overlap, independent types, origins, direct support changes and distinct bodies separately. At the stated update size, 100 dense updates require 8,430,349 further predictions. This is a sizing illustration. Never count raw proof bytes or unresolved cases toward that gap.

## Current v5 sizing · D2 7206df1

[Consumer calculation](https://github.com/plumsirawit/learned-variable-recurrence/blob/7206df1/reports/track_d2/night/AMENDMENT.md). 3,079,034 possible shifted predictions, or 31 complete 98,304-prediction batches and 31,610 remaining positions. A 100-update engineering window needs 6,751,366 more predictions. Whole-proof labels including EOS account for 530,035 of the 720,660 supervised positions. Count overlapping suffix labels separately. New candidate bytes are outside these totals until eligibility and consumer tokenization. No 1B throughput measurement, launch request or training decision follows from this calculation.
