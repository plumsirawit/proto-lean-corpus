#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-gen
#SBATCH -n 1
#SBATCH --cpus-per-task=8
#SBATCH --mem-per-cpu=8G
#SBATCH --time=02:30:00
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
# usage: sbatch --gpus=<type>:<n> --export=ALL,GPU=<label>,NS=..,K=..,TP=<n> gen_pilot.sbatch
set -euo pipefail
R=/cluster/scratch/spongnakintr/lvr-formalmath-02
export HF_HOME=$R/hf-home HF_HUB_OFFLINE=1 VLLM_NO_USAGE_STATS=1 DO_NOT_TRACK=1 FM02_GPU=$GPU
[ -n "${ATTN:-}" ] && export VLLM_ATTENTION_BACKEND=$ATTN
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
O=$R/work/search/gen-$GPU; mkdir -p $O
$R/venv-gen/bin/python -I ~/lvr-formalmath-02/fm02/py/gen_pilot.py $R/models/Goedel-Prover-V2-8B dfd02e6271a58375dfbf3ece0175277cf6b6a89a \
  $R/work/search/pilot.jsonl $NS $K $O/items.jsonl $O/gen_stats.json ${TP:-1}
