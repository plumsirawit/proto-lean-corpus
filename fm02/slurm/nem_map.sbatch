#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-nemmap
#SBATCH -n 1
#SBATCH --cpus-per-task=1
#SBATCH --mem-per-cpu=6G
#SBATCH --time=01:30:00
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%A_%a.out
# usage: sbatch --array=0-(NT-1)%K --export=ALL,NT=NT nem_map.sbatch
set -euo pipefail
R=/cluster/scratch/spongnakintr/lvr-formalmath-02
$R/venv/bin/python -I ~/lvr-formalmath-02/fm02/py/prep_nemotron.py map $R/src/nemotron/lean.jsonl $R/work/nemotron $SLURM_ARRAY_TASK_ID $NT
