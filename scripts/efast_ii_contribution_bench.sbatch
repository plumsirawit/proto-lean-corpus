#!/bin/bash
#SBATCH --job-name=eopt-contribution-bench
#SBATCH --partition=normal.4h
#SBATCH --cpus-per-task=2
#SBATCH --mem-per-cpu=2048M
#SBATCH --time=10:00
#SBATCH --output=/tmp/eopt-contribution-bench-%j.log

set -euo pipefail
: "${EOPT_ROOT:?set EOPT_ROOT to the dedicated public clone}"
: "${EOPT_REVISION:?set EOPT_REVISION to the pinned commit}"
: "${EOPT_SUBMITTED_UTC:?set the submission Unix time}"
: "${SLURM_JOB_ID:?this wrapper must run under Slurm}"
[[ "$EOPT_SUBMITTED_UTC" =~ ^[0-9]+$ ]]
export EOPT_BENCH_ROUNDS="${EOPT_BENCH_ROUNDS:-32}"
export EOPT_BENCH_ROOTS="${EOPT_BENCH_ROOTS:-16}"
export EOPT_BENCH_DEPTH="${EOPT_BENCH_DEPTH:-48}"
[[ "$EOPT_BENCH_ROUNDS" =~ ^[0-9]+$ ]]
[[ "$EOPT_BENCH_ROOTS" =~ ^[0-9]+$ ]]
[[ "$EOPT_BENCH_DEPTH" =~ ^[0-9]+$ ]]
export EOPT_ALLOCATION_START_UTC=$(date -u +%s)

# No production path, queue, credential or SSH forwarding is used here.
export PATH="$HOME/.elan/bin:$PATH"
export PYTHONPATH="$EOPT_ROOT/src${PYTHONPATH:+:$PYTHONPATH}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$EOPT_ROOT/.work"
export EOPT_RECEIPT="$EOPT_ROOT/.work/eopt-contribution-bench-${SLURM_JOB_ID}.json"
EOPT_STAGE_RECEIPT="$EOPT_ROOT/.work/eopt-contribution-bench-${SLURM_JOB_ID}-stage.json"
EOPT_STAGE=preflight
trap 'status=$?; trap - EXIT; if [[ ! -f "$EOPT_RECEIPT" ]]; then printf "{\"schema\":\"efast-ii-contribution-bench-stage/v1\",\"ok\":false,\"stage\":\"%s\",\"exit_code\":%d,\"proxy_only\":true}\n" "$EOPT_STAGE" "$status" > "$EOPT_STAGE_RECEIPT"; fi; exit "$status"' EXIT

[[ "$(git -C "$EOPT_ROOT" branch --show-current)" == "lvr-formalmath-euler-opt" ]]
[[ "$(git -C "$EOPT_ROOT" rev-parse HEAD)" == "$EOPT_REVISION" ]]
[[ -z "$(git -C "$EOPT_ROOT" status --porcelain)" ]]
[[ "${SLURM_CPUS_PER_TASK:-0}" =~ ^[0-9]+$ ]]
(( SLURM_CPUS_PER_TASK == 2 ))
[[ -z "${SLURM_GPUS:-}${SLURM_JOB_GPUS:-}" ]]
[[ ! -e "$EOPT_ROOT/.work/STOP" ]]

cutoff=$(date -u -d '2026-12-26 00:35:11 UTC' +%s)
now=$(date -u +%s)
(( now < cutoff ))
(( EOPT_SUBMITTED_UTC <= now ))

EOPT_STAGE=allocation
python3 -B - "$SLURM_JOB_ID" <<'PY'
import re
import subprocess
import sys
raw = subprocess.check_output(["scontrol", "show", "job", "-o", sys.argv[1]], text=True)
fields = dict(token.split("=", 1) for token in raw.split() if "=" in token)
tres = fields.get("ReqTRES", "")
def mib(value):
    match = re.fullmatch(r"([0-9]+)([KMGT]?)", value or "")
    assert match, "invalid memory unit"
    scale = {"": 1 / 1048576, "K": 1 / 1024, "M": 1, "G": 1024, "T": 1048576}
    return int(match.group(1)) * scale[match.group(2)]
memory = re.search(r"(?:^|,)mem=([0-9]+[KMGT]?)(?:,|$)", tres)
assert re.search(r"(?:^|,)cpu=2(?:,|$)", tres), "CPU allocation drift"
assert memory and mib(memory.group(1)) == 4096, "memory allocation drift"
assert mib(fields.get("MinMemoryCPU")) * int(fields["NumCPUs"]) == 4096, "per-CPU memory drift"
assert int(fields["NumCPUs"]) == 2, "coordinator CPU drift"
assert not re.search(r"gpu", tres, re.I), "unexpected GPU allocation"
PY

EOPT_STAGE=benchmark
python3 -B "$EOPT_ROOT/scripts/efast_ii_contribution_bench.py"
