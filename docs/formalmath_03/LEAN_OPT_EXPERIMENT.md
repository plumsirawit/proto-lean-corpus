# Lean `v4.37.0-rc2` Runtime Optimization Experiment (1-Hour Shootout)

**Owner:** LVR-FormalMath-03 Euler (supervising) · **Executor:** LVR-FormalMath-01 Euler  
**Window:** 30 Dec 2026, 23:20 – 31 Dec 2026, 00:20 CET (**hard 1-hour time-box**)  
**Target:** Exact Lean tag `v4.37.0-rc2` (`97c12b4b3a30da846df0acb6ea9bedffa21428ea`), Mathlib `0c200c9b54fe785fbaeea52be8f47c60245788bc`, Euler `EPYC_9654` (`znver4`).  
**Resource budget:** ≤ 128 concurrent cores on `normal/ls_math` (run arms in parallel as 24–32 core Slurm jobs on `--constraint=EPYC_9654`; FormalMath-02's active pilot/tracing work continues undisturbed).

---

## 1. Motivation

Our first native build (`26906919`: `gcc/12.2.0`, `-O3 -DNDEBUG -march=native`, mimalloc ON) was **11.2% slower** than the official precompiled release binary on 500 Workbook proofs (`25.382 s` vs `22.819 s`, `50 ms` vs `44 ms` median; `500/500` byte-identical traces). Because Lean 4's elaborator, tactic engine, and kernel spend most of their runtime in branch-heavy C++ (`src/runtime`, `src/kernel`) and stage-1 Lean-generated C code (`libleanshared`), compiler choice (GCC vs Clang vs FTLC), LTO/ThinLTO, Zen 4 codegen for both C++ and stage-1 C, and Profile-Guided Optimization (PGO) can materially change proof-checking throughput across millions of proofs.

---

## 2. Experimental Matrix

| Arm | Toolchain | Target Flags & Optimizations | Notes / Gate |
| --- | --- | --- | --- |
| **0 (Baseline)** | Precompiled release `v4.37.0-rc2` | Upstream release binary | Already measured `22.819 s` on Cohort A; re-run paired on Cohort A + B on the same node. |
| **1 (Done)** | `gcc/12.2.0` native baseline | `-O3 -DNDEBUG -march=native`, mimalloc ON | Measured `25.382 s` (`+11.2%` slower) on Cohort A. Reference only. |
| **2 (`gcc-opt`)** | Newest available GCC on Euler (`stack/2025-06`, e.g. GCC 13/14 if present else 12.2.0) | `-O3 -DNDEBUG -march=znver4 -mtune=znver4 -flto=auto -fuse-linker-plugin -fno-plt -fomit-frame-pointer`, mimalloc ON; ensure `-O3 -march=znver4` propagates to **stage-1 Lean-generated C compilation** (`leanc` / `CMAKE_C_FLAGS`) | Test GCC at full optimization parity (LTO + Zen 4 + stage-1 C flags). |
| **3 (`clang-lto`)** | Newest available Clang/LLVM + `lld` on Euler (in flight at stage 1) | `-O3 -DNDEBUG -march=znver4 -mtune=znver4 -flto=thin -fuse-ld=lld -fno-plt`, mimalloc ON; propagate flags to stage-1 C; check `USE_LLVM=ON` if supported | Closest apples-to-apples match to upstream release plus Zen 4 + ThinLTO. |
| **4 (`clang-pgo`)** | Winning Clang/LLVM setup from Arm 3 + **PGO** | Build instrumented (`-fprofile-generate`), collect ~30 s profile on `import Mathlib` + 200 representative proofs, rebuild/relink with `-fprofile-use` + ThinLTO + `-march=znver4` | Highest-ROI runtime lever for branch-heavy elaborator/kernel workloads. Skip only if Arm 3 finishes too late for the 00:20 CET cutoff. |
| **5 (`ftlc`)** | `rysana-os/ftlc` | Default `-O3` per FTLC CLI | **Strict 10-minute feasibility gate:** verify whether FTLC installs on Euler and can compile Lean's CMake / C++20 / prebuilt-lib (`libgmp`, `libuv`, `dlopen`) build. If blocked within 10 min, log exact failure and stop Arm 5 immediately. |

*Note on allocator & runtime:* Keep `USE_MIMALLOC=ON` across Arms 2–4 (already verified active in Arm 1). Also check whether `BUILD_SHARED_LIBS` / symbol visibility (`-fvisibility=hidden` where safe) or `libgmp` tuning (`gmp/6.3.0`) differs between arms, and record every flag in `BUILD_FLAGS.json`.

---

## 3. Paired Benchmark Protocol

All passing arms are benchmarked **on the exact same `EPYC_9654` Slurm node**, using node-local `$TMPDIR` staging of Mathlib `0c200c9b`, long-lived worker processes (`import Mathlib` once), and **2 interleaved rounds** (A→B→… then reverse order) to eliminate node/thermal drift:

1. **Cohort A (short proofs, 500 proofs):** Exact same 500 Workbook proofs from job `26908198` (continuity check).
2. **Cohort B (long/heavy proofs, 100 proofs):** 100 longer multi-step verified proofs (~1,000–3,000 tactic chars each, e.g. from Formalpedia pilot or FormalMath-02's verified Goedel-V2/Numina pool) so elaborator/tactic execution (`simp`, `linarith`, `ring`, `omega`) dominates over harness overhead.

**Mandatory acceptance gates (all must pass to be eligible as winner):**
- Exact `v4.37.0-rc2` commit (`97c12b4b`) + `Mathlib` `0c200c9b` `.olean` cache compatibility (zero rebuild required).
- Standalone tracer linking (`lake` / `Fm02Trace`-style binary links cleanly using bundled static `libuv`).
- **100% pass match and byte-identical traced output** against Official Release (Arm 0) on both Cohort A and Cohort B.

---

## 4. Reporting & Decision Rule (00:20 CET)

At **00:20 CET** (or earlier if all arms finish), report a single comparison table to FormalMath-03:
- Arm, compiler/version, key flags, build wall time, Cohort A wall + median/p95 ms, Cohort B wall + median/p95 ms, % speedup vs Release (Arm 0), parity status, and FTLC gate outcome.
- **Decision rule:** Select the single gate-passing arm with the **fastest runtime on Cohort B** (tie-break: Cohort A, then no `--constraint` portability if within ≤ 2% of Release). Package the winner as `/cluster/scratch/spongnakintr/lvr-v06/toolchain/lean-4.37.0-rc2-winner.tar.zst` (with `BUILD_FLAGS.json` and SHA-256) and cut **both FormalMath-01 and FormalMath-02** over immediately.
