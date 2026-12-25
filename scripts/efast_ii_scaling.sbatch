#!/bin/bash
#SBATCH --job-name=eopt-scaling
#SBATCH --partition=normal.4h
#SBATCH --cpus-per-task=9
#SBATCH --mem-per-cpu=2048M
#SBATCH --time=45:00
#SBATCH --output=/tmp/eopt-scaling-%j.log

set -euo pipefail
: "${EOPT_ROOT:?set EOPT_ROOT to the dedicated public clone}"
: "${EOPT_REVISION:?set EOPT_REVISION to the pinned commit}"
: "${EOPT_WORKERS:?set total Lean worker slots to 8, 16 or 32}"
: "${EOPT_SCHEDULE:?set continuous or batch}"
: "${EOPT_TASKS:?set a balanced execution count}"
: "${EOPT_POOLS:?set 1, 2 or 4 balanced pools}"
: "${EOPT_ARM:?set a lowercase arm label}"
: "${EOPT_ROUND:?set forward or reverse}"
: "${EOPT_SUBMITTED_UTC:?set the submission Unix time}"
: "${SLURM_JOB_ID:?this wrapper must run under Slurm}"
[[ "$EOPT_WORKERS" =~ ^(8|16|32)$ ]]
[[ "$EOPT_TASKS" =~ ^[0-9]+$ ]]
[[ "$EOPT_POOLS" =~ ^(1|2|4)$ ]]
[[ "$EOPT_SCHEDULE" == continuous || "$EOPT_SCHEDULE" == batch ]]
[[ "$EOPT_ROUND" == forward || "$EOPT_ROUND" == reverse ]]
[[ "$EOPT_ARM" =~ ^[a-z0-9-]+$ ]]
[[ "$EOPT_SUBMITTED_UTC" =~ ^[0-9]+$ ]]
export EOPT_SUSTAINED_SECONDS="${EOPT_SUSTAINED_SECONDS:-0}"
export EOPT_STEADY_START_SECONDS="${EOPT_STEADY_START_SECONDS:-0}"
export EOPT_STEADY_WINDOW_SECONDS="${EOPT_STEADY_WINDOW_SECONDS:-0}"
[[ "$EOPT_SUSTAINED_SECONDS" =~ ^[0-9]+$ ]]
[[ "$EOPT_STEADY_START_SECONDS" =~ ^[0-9]+$ ]]
[[ "$EOPT_STEADY_WINDOW_SECONDS" =~ ^[0-9]+$ ]]
export EOPT_ALLOCATION_START_UTC=$(date -u +%s)

# No production path, queue, credential or SSH forwarding is used here.
export PATH="$HOME/.elan/bin:$PATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$EOPT_ROOT/.work"
export EOPT_RECEIPT="$EOPT_ROOT/.work/eopt-scaling-${SLURM_JOB_ID}.json"
EOPT_STAGE_RECEIPT="$EOPT_ROOT/.work/eopt-scaling-${SLURM_JOB_ID}-stage.json"
EOPT_STAGE=preflight
trap 'status=$?; trap - EXIT; if [[ ! -f "$EOPT_RECEIPT" ]]; then printf "{\"schema\":\"efast-ii-scaling-stage/v1\",\"ok\":false,\"stage\":\"%s\",\"exit_code\":%d,\"arm\":\"%s\",\"round\":\"%s\",\"proxy_only\":true}\n" "$EOPT_STAGE" "$status" "$EOPT_ARM" "$EOPT_ROUND" > "$EOPT_STAGE_RECEIPT"; fi; if (( status == 0 )) && [[ "${EOPT_JOB_LOCAL:-}" == "$EOPT_ROOT/.work/eopt-scaling-${SLURM_JOB_ID}."* ]]; then rm -rf -- "$EOPT_JOB_LOCAL"; fi; exit "$status"' EXIT

[[ "$(git -C "$EOPT_ROOT" branch --show-current)" == "lvr-formalmath-euler-opt" ]]
[[ "$(git -C "$EOPT_ROOT" rev-parse HEAD)" == "$EOPT_REVISION" ]]
[[ -z "$(git -C "$EOPT_ROOT" status --porcelain)" ]]
[[ "${SLURM_CPUS_PER_TASK:-0}" =~ ^[0-9]+$ ]]
(( SLURM_CPUS_PER_TASK == EOPT_WORKERS + 1 ))
[[ -z "${SLURM_GPUS:-}${SLURM_JOB_GPUS:-}" ]]
[[ ! -e "$EOPT_ROOT/.work/STOP" ]]

cutoff=$(date -u -d '2026-12-26 00:35:11 UTC' +%s)
now=$(date -u +%s)
(( now < cutoff ))
(( EOPT_SUBMITTED_UTC <= now ))

# Verify the actual request, including the single coordinator CPU.
EOPT_STAGE=allocation
python3 -B - "$SLURM_JOB_ID" "$((EOPT_WORKERS + 1))" <<'PY'
import re
import subprocess
import sys
raw = subprocess.check_output(["scontrol", "show", "job", "-o", sys.argv[1]], text=True)
fields = dict(token.split("=", 1) for token in raw.split() if "=" in token)
expected = int(sys.argv[2])
tres = fields.get("ReqTRES", "")
def mib(value):
    match = re.fullmatch(r"([0-9]+)([KMGT]?)", value or "")
    assert match, "invalid memory unit"
    scale = {"": 1 / 1048576, "K": 1 / 1024, "M": 1, "G": 1024, "T": 1048576}
    return int(match.group(1)) * scale[match.group(2)]
memory = re.search(r"(?:^|,)mem=([0-9]+[KMGT]?)(?:,|$)", tres)
assert re.search(r"(?:^|,)cpu=" + str(expected) + r"(?:,|$)", tres), "CPU allocation drift"
assert memory and mib(memory.group(1)) == expected * 2048, "memory allocation drift"
assert mib(fields.get("MinMemoryCPU")) * int(fields["NumCPUs"]) == expected * 2048, "per-CPU memory drift"
assert int(fields["NumCPUs"]) == expected, "coordinator CPU drift"
assert not re.search(r"gpu", tres, re.I), "unexpected GPU allocation"
PY

export EOPT_JOB_LOCAL
EOPT_JOB_LOCAL=$(mktemp -d "$EOPT_ROOT/.work/eopt-scaling-${SLURM_JOB_ID}.XXXXXX")
EOPT_STAGE=driver
python3 -B "$EOPT_ROOT/scripts/efast_ii_scaling.py"
