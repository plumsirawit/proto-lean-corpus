#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-dlnem
#SBATCH -n 1
#SBATCH --cpus-per-task=2
#SBATCH --mem-per-cpu=2G
#SBATCH --time=03:00:00
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
set -euo pipefail
module load eth_proxy
D=/cluster/scratch/spongnakintr/lvr-formalmath-02/src/nemotron
B=https://huggingface.co/datasets/nvidia/Nemotron-Math-Proofs-v1/resolve/3b328da00f8d4884d350fb13ef55750426e990d1
curl -sSL -o $D/README.md $B/README.md
time curl -sSL --retry 5 -C - -o $D/lean.jsonl $B/data/lean.jsonl
ls -la $D
