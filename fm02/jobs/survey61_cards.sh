set -euo pipefail
module load eth_proxy 2>/dev/null || true
export HF_HOME=$R/hf-home
$PY $F/py/survey_cards.py $R/work/survey61/cards.json
