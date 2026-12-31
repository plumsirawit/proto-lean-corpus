set -euo pipefail
module load eth_proxy 2>/dev/null || true
export PATH=$HOME/gh_2.104.0_linux_amd64/bin:$PATH HF_HOME=$R/hf-home
mkdir -p $R/work/survey61
$PY $F/py/survey_meta.py $R/work/survey61/meta.json
