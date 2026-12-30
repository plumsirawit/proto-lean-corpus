#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-dl
#SBATCH -n 1
#SBATCH --cpus-per-task=2
#SBATCH --mem-per-cpu=2G
#SBATCH --time=02:00:00
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
set -euo pipefail
module load eth_proxy
D=/cluster/scratch/spongnakintr/lvr-formalmath-02/src/goedel-v2-sft
G=da71b450f771880ea314a8860532ee26bf494753
for i in $(seq -f '%05g' 0 53); do
  f=train-$i-of-00054.parquet
  [ -s $D/$f ] || curl -sSL --retry 3 -o $D/$f https://huggingface.co/datasets/Goedel-LM/SFT_dataset_v2/resolve/$G/data/$f
done
ls $D | wc -l; du -sh $D
