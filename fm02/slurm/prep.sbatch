#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-prep
#SBATCH -n 1
#SBATCH --cpus-per-task=2
#SBATCH --mem-per-cpu=8G
#SBATCH --time=01:00:00
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
set -euo pipefail
module load eth_proxy
R=/cluster/scratch/spongnakintr/lvr-formalmath-02
V=$R/venv
if [ ! -x $V/bin/python ]; then
  uv venv -q -p 3.11 $V
  VIRTUAL_ENV=$V uv pip install -q pyarrow==20.0.0 zstandard numpy
fi
$V/bin/python -c 'import pyarrow; print(pyarrow.__version__)'
mkdir -p $R/work/wb $R/work/numina $R/work/screen
${PREP_CMD:-$V/bin/python -I ~/lvr-formalmath-02/fm02/py/prep_workbook.py $R/src $R/work/wb}
wc -l $R/work/*/*.jsonl
