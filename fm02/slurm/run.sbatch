#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-run
#SBATCH -n 1
#SBATCH --cpus-per-task=2
#SBATCH --mem-per-cpu=8G
#SBATCH --time=01:00:00
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
# usage: sbatch [-J name] --export=ALL,SCRIPT=path[,ARGS="..."] run.sbatch   (runs a committed bash script)
set -euo pipefail
export R=/cluster/scratch/spongnakintr/lvr-formalmath-02 PY="/cluster/scratch/spongnakintr/lvr-formalmath-02/venv/bin/python -I" F=$HOME/lvr-formalmath-02/fm02
bash $SCRIPT ${ARGS:-}
