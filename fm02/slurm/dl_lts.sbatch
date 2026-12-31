#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-dllts
#SBATCH -n 1
#SBATCH --cpus-per-task=2
#SBATCH --mem-per-cpu=2G
#SBATCH --time=01:00:00
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
# v0.6.1 Priority 3 bounded pilot (Apex conditional, relayed by Cobra 31 Dec): Left-To-Solve/lean-proofs @29d577d1 and its
# catalogue Left-To-Solve/open-problems @6a910b84 (metadata: target declarations and statement-fidelity outcomes only).
set -euo pipefail
module load eth_proxy
R=/cluster/scratch/spongnakintr/lvr-formalmath-02
dl() { local D=$1 B=$2; shift 2; mkdir -p $D/data; for f in "$@"; do [ -s $D/$f ] || curl -sSfL --retry 5 -o $D/$f $B/$f; done; }
dl $R/src/left-to-solve https://huggingface.co/datasets/Left-To-Solve/lean-proofs/resolve/29d577d1caea1b89d68a0695a9e2d15c6a28fc6c \
  README.md $(for i in $(seq 0 34); do printf "data/train-%05d.parquet " $i; done)
dl $R/src/left-to-solve-problems https://huggingface.co/datasets/Left-To-Solve/open-problems/resolve/6a910b8454eea6d437f493e00e257c187a700517 \
  README.md data/open-problems.parquet
for d in left-to-solve left-to-solve-problems; do (cd $R/src/$d && rm -f SHA256SUMS && sha256sum README.md data/*.parquet > SHA256SUMS && cat SHA256SUMS); done
