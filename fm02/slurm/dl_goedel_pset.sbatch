#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-dlpset
#SBATCH -n 1
#SBATCH --cpus-per-task=2
#SBATCH --mem-per-cpu=2G
#SBATCH --time=01:00:00
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
set -euo pipefail
module load eth_proxy
D=/cluster/scratch/spongnakintr/lvr-formalmath-02/src/goedel-pset-v1; mkdir -p $D
B=https://huggingface.co/datasets/Goedel-LM/Goedel-Pset-v1/resolve/79fc4fbe87b4c694a941bc63ad92dc38d39d41db
for f in LICENSE README.md data/train-0000{0,1,2,3}-of-00004.parquet; do curl -sSL --retry 5 -o $D/$(basename $f) $B/$f; done
ls -la $D
