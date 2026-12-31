#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-ren3
#SBATCH -n 1
#SBATCH --cpus-per-task=2
#SBATCH --mem-per-cpu=6G
#SBATCH --time=00:30:00
#SBATCH --tmp=30G
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
set -euo pipefail
R=/cluster/scratch/spongnakintr/lvr-formalmath-02
E=$TMPDIR/env; mkdir -p $E; (cd $E && zstd -dc $R/env-437.tar.zst | tar xf -)
export PATH=$E/toolchain/lean-4.37.0-rc2/bin:$PATH
export LEAN_PATH=$(sed "s|\([^:]*\)|$E/\1|g" $R/env-437.leanpath)
D=~/lvr-formalmath-02/fm02/data; P="$R/venv/bin/python -I $HOME/lvr-formalmath-02/fm02/py/renames_verify.py"
$P gen $D/renames_v3_candidates.json $D/renames_verified.json $TMPDIR/check.lean
lean --json $TMPDIR/check.lean > $TMPDIR/out.json 2>&1 || true
$P read $D/renames_v3_candidates.json $D/renames_verified.json $TMPDIR/check.lean $TMPDIR/out.json $D/renames_v3_verified.json $D/renames_v3_new.json
