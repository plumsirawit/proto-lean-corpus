#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-reatom
#SBATCH -n 1
#SBATCH --cpus-per-task=2
#SBATCH --mem-per-cpu=8G
#SBATCH --time=02:00:00
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
# usage: sbatch --export=ALL,ITEMS=...,NT=...,RAW=...,OUT=...,MAP=...[,TASKS="0 1 2"] reatomize.sbatch
set -euo pipefail
R=/cluster/scratch/spongnakintr/lvr-formalmath-02
REV=$(git -C ~/lvr-formalmath-02 rev-parse --short HEAD); git -C ~/lvr-formalmath-02 diff --quiet HEAD -- fm02 || REV=$REV-dirty
export FM02_ATOM_REV=$REV
$R/venv/bin/python -I ~/lvr-formalmath-02/fm02/py/reatomize.py $ITEMS $NT $RAW $OUT $MAP ${TASKS:-}
