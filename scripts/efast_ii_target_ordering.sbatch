#!/bin/bash
#SBATCH --job-name=eopt-target-ordering
#SBATCH --partition=normal.4h
#SBATCH --cpus-per-task=2
#SBATCH --mem-per-cpu=2048M
#SBATCH --time=10:00
#SBATCH --output=.work/eopt-target-ordering-%j.log
# Submit with --chdir="$EOPT_ROOT" and an explicit public-environment export list.
set -euo pipefail
: "${EOPT_ROOT:?}" "${EOPT_TARGET_ROOT:?}" "${EOPT_REVISION:?}"
: "${EOPT_SUBMITTED_UTC:?}" "${EOPT_TARGET_PREPARE_RECEIPT:?}"
: "${EOPT_TARGET_REPLAY_RECEIPT:?}" "${SLURM_JOB_ID:?}"
REPO="$EOPT_ROOT"
[[ "$PWD" == "$REPO" ]]
export EOPT_RECEIPT="$REPO/.work/eopt-target-ordering-${SLURM_JOB_ID}.json"
export EOPT_ALLOCATION_START_UTC="$(date -u +%Y-%m-%dT%H:%M:%S.%NZ)"
export PYTHONDONTWRITEBYTECODE=1
[[ "$(git -C "$REPO" branch --show-current)" == lvr-formalmath-euler-opt ]]
[[ "$(git -C "$REPO" rev-parse HEAD)" == "$EOPT_REVISION" ]]
[[ -z "$(git -C "$REPO" status --porcelain)" ]]
(( SLURM_CPUS_PER_TASK == 2 ))
[[ -z "${SLURM_GPUS:-}${SLURM_JOB_GPUS:-}" ]]
(( $(date -u +%s) < $(date -u -d '2026-12-26 00:35:11 UTC' +%s) ))
python3 -B "$REPO/scripts/efast_ii_target_ordering.py"
