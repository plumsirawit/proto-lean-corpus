#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-dlstp
#SBATCH -n 1
#SBATCH --cpus-per-task=2
#SBATCH --mem-per-cpu=2G
#SBATCH --time=01:00:00
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
# v0.6.1 Priority 2 (Apex approved, Plum approved v0.6.1 scope, relayed by Cobra 31 Dec): kfdong/STP_Lean, all 7 train shards.
set -euo pipefail
module load eth_proxy
R=/cluster/scratch/spongnakintr/lvr-formalmath-02
dl() { local D=$1 B=$2; shift 2; mkdir -p $D/data; for f in "$@"; do [ -s $D/$f ] || curl -sSfL --retry 5 -o $D/$f $B/$f; done; }
B=https://huggingface.co/datasets/kfdong/STP_Lean/resolve/30a52fa0b690a272c76ac42765345e64321d48d0
dl $R/src/stp-lean $B README.md $(for i in $(seq 0 6); do printf 'data/train-%05d-of-00007.parquet ' $i; done)
du -sh $R/src/stp-lean; ls $R/src/stp-lean/data | wc -l
(cd $R/src/stp-lean && sha256sum README.md data/*.parquet > SHA256SUMS && cat SHA256SUMS)
