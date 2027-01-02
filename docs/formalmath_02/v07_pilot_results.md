# FormalMath-02 · v0.7 trajectory-clean pilot results (aggregates only)

Boulder, 2 January 2027 (CET). Schema v1.0 (`lvr-v07/trajectory-schema-lock-review.md`), pin Lean 4.37.0-rc2 / Mathlib `0c200c9b`.

**Scope:** 2,000 Goedel-V2 rescue-v3 proofs (seeded sample) and the 1,039 rights-eligible Left-To-Solve proofs from `screened-02`. CPU only, node-local `$TMPDIR`, at most 32 cores at once.

## Verdict: preregistered gate passed

| Criterion | Target | Result |
| --- | --- | --- |
| Unbound heads in trajectories | 0 | **0** of 23,129 heads |
| Compound actions flagged | 100% | **100%**: 18,063 compound_line/block actions; 0 unflagged |
| Cold replay, 8+ step segments (failed, timeout, unsupported and missing all count against) | ≥ 90% | **99.24%** (3,794 / 3,823) |

## Cold replay by source and length (segments)

| Source | 1–3 | 4–7 | 8+ |
| --- | ---: | ---: | ---: |
| Goedel-V2 | 31 / 32 | 134 / 134 | 1,816 / 1,824 (99.56%) |
| Left-To-Solve | 3,022 / 3,024 | 1,167 / 1,173 | 1,978 / 1,999 (98.95%) |

**All segments:** 8,148 / 8,186 passed; 33 state mismatches, 1 step failure, 4 timeouts at 300 s.

## Coverage

| Item | Count |
| --- | ---: |
| Proofs traced and verified with fm02trace-v07 | 3,039 / 3,039 |
| Declarations | 14,722, all with closure `verified` |
| Linearized declarations | 8,180 |
| Term-mode or equation declarations (no tactic trajectory) | 6,521 |
| `termination_by` / `where` declarations (excluded from v0.7.0 linearization) | 21 |
| Trajectory steps | 125,193 |
| Total `steps.parquet` rows (trajectory steps plus observations outside trajectories) | 422,870 |

**Trajectory step kinds:**

| Kind | Steps |
| --- | ---: |
| atomic | 83,289 |
| head | 23,129 |
| compound_line | 10,777 |
| compound_block | 7,286 |
| calc | 602 |
| conv | 81 |
| focus | 29 |

**Replay scripts:** 2,997 flattened scripts, one per file with a linearized declaration. 2,989 elaborated without errors.

## Bindings

| Binding | Value |
| --- | --- |
| `environment_inventory_sha256` | `3ef684b6b6c60da8ec3e82196935ecea489b5096c0ce80fd082657a1bca90cfb` (11,960 modules) |
| `replay_environment_sha256` | `0725090e3cd225aab62406ffc2495322bda44dabdd0094643a50a1458f6eeaa5` |
| `driver_name` / `driver_sha256` | `fm02trace` / `4199999cd9864e69a7bffe5e51d1a13d513d5856cb5af52961d05ac1e6ae746f` |
| `state_serializer_version` | `fm02-goals-v1`: ppGoal per goal, leading `case` tag line removed |
| `lvr_trajectory_driver_v2_input_v1` export | 8,186 segment records, private, on `$SCRATCH` |

## Pipeline fixes found during the pilot (all in `fm02/py/v07_pilot.py` and `fm02/tracer/Fm02Trace.lean`)

1. **Block regions.** A block's actions are taken from the byte region after `by` or `·`, not from a recorded `tacticSeq` node, which is sometimes absent.
2. **Steps when errors occur.** `FM02_STEPS_ALWAYS=1` records observed states even when a file has errors, so one failing declaration no longer hides the others.
3. **Per-declaration closure.** An error leaves `sorryAx` in the transitive axioms, so closure is judged per declaration.
4. **Private and namespaced declarations.** The tracer now reports `private` declarations under their user name, with a source line. Short names are resolved by name and command line range; the ambiguous case is a shared short name in different namespaces.
5. **No bare `;` steps.** Bare `;` tokens are no longer emitted as actions.
6. **Replay memory.** Replay runs in raw-only mode, with fewer workers for heavy files.

**Cost:** 70.8 core-hours, including the failed iterations.
