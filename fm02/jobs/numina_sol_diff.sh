set -euo pipefail
mkdir -p $R/work/numina-sol
$PY $F/py/numina_sol_diff.py $R/src/numina-lean-sol $R/work/numina-sol/diff.json
