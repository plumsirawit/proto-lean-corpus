#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-trace
#SBATCH -n 1
#SBATCH --cpus-per-task=8
#SBATCH --mem-per-cpu=5G   # v0.7 replay with FM02_STEPS_ALWAYS needs up to 12G (pass --mem-per-cpu)
#SBATCH --time=04:00:00
#SBATCH --tmp=30G
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%A_%a.out
# usage: sbatch --array=0-(N-1)%K --export=ALL,ITEMS=...,OUTDIR=...,NT=N trace.sbatch
set -euo pipefail
R=/cluster/scratch/spongnakintr/lvr-formalmath-02
E=$TMPDIR/env; mkdir -p $E
t0=$(date +%s); (cd $E && zstd -dc -T4 $R/env-437.tar.zst | tar xf -)
# tracer binary: $R/bin (ws/ archived to $R/ws.tar.zst on 1 Jan 2027, storage cleanup)
cp ${TRACER_BIN:-$R/bin/fm02trace} $E/ws/tracer/.lake/build/bin/fm02trace   # TRACER_BIN: v0.7 pilot uses fm02trace-v07
echo "stage $(( $(date +%s) - t0 )) s"
export PATH=$E/toolchain/lean-4.37.0-rc2/bin:$PATH
export FM02_LEAN_PATH=$(sed "s|\([^:]*\)|$E/\1|g" $R/env-437.leanpath)
export FM02_TRACER=$E/ws/tracer/.lake/build/bin/fm02trace FM02_MATHLIB=$TMPDIR
# lineage: the revision actually used is the checkout at job start (TRACER_REV from submit time is ignored)
REV=$(git -C ~/lvr-formalmath-02 rev-parse --short HEAD); git -C ~/lvr-formalmath-02 diff --quiet HEAD -- fm02 || REV=$REV-dirty
export FM02_TRACER_REV=$REV FM02_ATOM_REV=$REV
echo "code rev $REV (submit-time TRACER_REV=${TRACER_REV:-none})"
W=${W:-$SLURM_CPUS_PER_TASK}
/usr/bin/time -v $R/venv/bin/python -I ~/lvr-formalmath-02/fm02/py/trace_chunk.py $ITEMS ${SLURM_ARRAY_TASK_ID:-0} ${NT:-1} $W $OUTDIR 2>&1 | egrep -v '^\s+(Average|Socket|Signals|Swaps|File system|Page size|Voluntary|Involuntary|Exit|Percent|Minor|Major|Command)'
