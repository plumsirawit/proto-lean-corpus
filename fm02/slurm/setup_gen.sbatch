#!/bin/bash
#SBATCH -A ls_math
#SBATCH -J fm02-setupgen
#SBATCH -n 1
#SBATCH --cpus-per-task=4
#SBATCH --mem-per-cpu=4G
#SBATCH --time=01:00:00
#SBATCH -o /cluster/scratch/spongnakintr/lvr-formalmath-02/logs/%x-%j.out
# Separate venv for the searched-proof pilot (vLLM) and the pinned prover weights. No compute beyond install/download.
set -euo pipefail
module load eth_proxy
R=/cluster/scratch/spongnakintr/lvr-formalmath-02
export UV_CACHE_DIR=$R/uv-cache HF_HOME=$R/hf-home
cd $HOME
[ -x $R/venv-gen/bin/python ] || uv venv --no-config --python 3.12 $R/venv-gen
uv pip install --no-config --python $R/venv-gen/bin/python vllm huggingface_hub 2>&1 | tail -5
$R/venv-gen/bin/python -c "import vllm, torch; print('vllm', vllm.__version__, 'torch', torch.__version__)"
$R/venv-gen/bin/python - <<'PY'
from huggingface_hub import snapshot_download
p = snapshot_download('Goedel-LM/Goedel-Prover-V2-8B', revision='dfd02e6271a58375dfbf3ece0175277cf6b6a89a', local_dir='/cluster/scratch/spongnakintr/lvr-formalmath-02/models/Goedel-Prover-V2-8B')
print('model at', p)
PY
ls -la $R/models/Goedel-Prover-V2-8B
