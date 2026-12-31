set -euo pipefail
W=$R/work
$PY $F/py/agg_stats.py $W/agg-1.json \
  workbook=$W/wb/trace-v11 workbook_m1=$W/wb/trace-m1-v11 workbook_m2=$W/wb/trace-m2 \
  numina=$W/numina/trace-v11 numina_cap=$W/numina/trace-cap numina_m1=$W/numina/trace-m1 \
  goedel_v2=$W/goedel-v2/trace-v3 goedel_v2_m1b1=$W/goedel-v2/trace-v3-m1-b1 \
  nemotron=$W/nemotron/trace-v3
