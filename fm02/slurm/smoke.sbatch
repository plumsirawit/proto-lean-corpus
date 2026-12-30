#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-smoke
#SBATCH -n 1
#SBATCH --cpus-per-task=8
#SBATCH --mem-per-cpu=6G
#SBATCH --time=02:00:00
#SBATCH --tmp=20G
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
set -euo pipefail
R=/cluster/scratch/spongnakintr/lvr-formalmath-02
export PATH=$R/toolchain/lean-4.37.0-rc2/bin:$PATH
T=$R/ws/tracer
mkdir -p $T && cp ~/lvr-formalmath-02/fm02/tracer/{lakefile.toml,lean-toolchain,Fm02Trace.lean} $T/
cd $T && lake build 2>&1 | tail -30
export FM02_TRACER=$T/.lake/build/bin/fm02trace FM02_MATHLIB=$R/ws/mathlib FM02_LAKE=$(which lake)
export FM02_TRACER_REV=$(cd ~/lvr-formalmath-02 && git rev-parse --short HEAD)-$(sha256sum $T/Fm02Trace.lean | cut -c1-12)
N=${N:-200}
mkdir -p $R/work/smoke && rm -rf $R/work/smoke/out && head -n $N $R/work/wb/items.jsonl > $R/work/smoke/items.jsonl
/usr/bin/time -v $R/venv/bin/python -I ~/lvr-formalmath-02/fm02/py/trace_chunk.py $R/work/smoke/items.jsonl 0 1 ${W:-4} $R/work/smoke/out 2>&1 | egrep -v '^\s+(Average|Socket|Signals|Swaps|File system|Page size|Voluntary|Involuntary|Exit|Percent|Minor|Major|Command)'
# a Mathlib file in file mode, for kind/goal comparison with v0.5
cd $R/ws/mathlib && /usr/bin/time -v lake env $FM02_TRACER file Mathlib/Logic/Basic.lean $R/work/smoke/mathlib_logic_basic.json 2>&1 | egrep 'Elapsed|Maximum resident'
