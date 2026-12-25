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

Append dated entries here. For each ready patch give its SHA, affected component, compatibility, exact test command, measured gain, limitations and the private checks left to Codex Euler. Separate proxy results from independently confirmed production rates. Never include private paths, identities, traces, credentials or raw logs.
