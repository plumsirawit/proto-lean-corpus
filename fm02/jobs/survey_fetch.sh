set -euo pipefail
module load eth_proxy
$R/venv-gen/bin/python -I $F/py/survey_fetch.py $R/src/survey 25000
for f in $R/src/survey/*.sample.jsonl; do echo "== $f"; head -c 3000 $f | cut -c1-3000; echo; done
