set -euo pipefail
W=$R/work
$PY $F/py/unique_best.py $W/unique-best-1.json \
  workbook=$W/wb/trace-v11,$W/wb/trace-m2 \
  numina=$W/numina/trace-v11,$W/numina/trace-cap,$W/numina/trace-m1 \
  nemotron=$W/nemotron/trace-v3 \
  goedel_v2=$W/goedel-v2/trace-v3,$W/goedel-v2/trace-v3-m1-b1
