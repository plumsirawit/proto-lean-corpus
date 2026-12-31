# Cross-source cluster overlap, priority nemotron > goedel_v2 > numina > workbook (verified sets are partial while bulk runs).
set -euo pipefail
W=$R/work
$PY $F/py/overlap.py $W/overlap-1.json \
  nemotron=$W/nemotron/items.jsonl@$W/nemotron/trace-v3 \
  goedel_v2=$W/goedel-v2/items.jsonl,$W/goedel-v2/items_m1_b1.jsonl@$W/goedel-v2/trace-v3,$W/goedel-v2/trace-v3-m1-b1 \
  numina=$W/numina/items.jsonl,$W/numina/items_m1.jsonl@$W/numina/trace-v11,$W/numina/trace-cap,$W/numina/trace-m1 \
  workbook=$W/wb/items.jsonl,$W/wb/items_m1.jsonl,$W/wb/items_m2.jsonl@$W/wb/trace-v11,$W/wb/trace-m1-v11,$W/wb/trace-m2
