#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-dlnsol
#SBATCH -n 1
#SBATCH --cpus-per-task=2
#SBATCH --mem-per-cpu=2G
#SBATCH --time=00:30:00
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
# v0.6.1 conditional lane (Cobra 1 Jan): iiis-lean/NuminaMath-LEAN-Sol@d2052841 (Apache-2.0), for the formal-only UUID diff.
set -euo pipefail
module load eth_proxy
R=/cluster/scratch/spongnakintr/lvr-formalmath-02; D=$R/src/numina-lean-sol; mkdir -p $D
B=https://huggingface.co/datasets/iiis-lean/NuminaMath-LEAN-Sol/resolve/d2052841575cc33d8b20bbc48b61fc8ee6a5fc0c
for f in README.md train.jsonl; do [ -s $D/$f ] || curl -sSfL --retry 5 -o $D/$f $B/$f; done
(cd $D && sha256sum README.md train.jsonl > SHA256SUMS && cat SHA256SUMS && wc -l train.jsonl)
