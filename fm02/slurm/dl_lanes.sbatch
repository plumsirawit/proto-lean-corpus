#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-dllanes
#SBATCH -n 1
#SBATCH --cpus-per-task=2
#SBATCH --mem-per-cpu=2G
#SBATCH --time=02:00:00
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
# Approved lanes (Apex Round-2 review): STP_Lean_0320 (all 10 train shards) and lean-world-model-sft (train shards only).
set -euo pipefail
module load eth_proxy
R=/cluster/scratch/spongnakintr/lvr-formalmath-02
dl() { local D=$1 B=$2; shift 2; mkdir -p $D/data; for f in "$@"; do [ -s $D/$f ] || curl -sSfL --retry 5 -o $D/$f $B/$f; done; }
B=https://huggingface.co/datasets/kfdong/STP_Lean_0320/resolve/8759699c72a373a49497cde1341a4a94c3845b2f
dl $R/src/stp-0320 $B README.md $(for i in $(seq 0 9); do printf 'data/train-%05d-of-00010.parquet ' $i; done)
B=https://huggingface.co/datasets/EPFL-LARA/lean-world-model-sft/resolve/33d697554323d408a59eeb98010105bb69064022
dl $R/src/lwm-sft $B README.md $(for i in $(seq 0 106); do printf 'data/train-%05d-of-00107.parquet ' $i; done)
du -sh $R/src/stp-0320 $R/src/lwm-sft; ls $R/src/stp-0320/data | wc -l; ls $R/src/lwm-sft/data | wc -l
