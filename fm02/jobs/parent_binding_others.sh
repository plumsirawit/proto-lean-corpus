set -euo pipefail
W=$R/work; O=$W/migrate-check-v2
$PY $F/py/parent_binding_check.py $O/parent_binding_workbook.json $W/wb/items.jsonl:$W/wb/items_m2.jsonl $W/wb/parents.jsonl $W/wb/trace-v11:$W/wb/trace-m2
$PY $F/py/parent_binding_check.py $O/parent_binding_numina.json $W/numina-cap/items.jsonl:$W/numina/items_m1.jsonl $W/numina/parents.jsonl $W/numina/trace-v11:$W/numina/trace-cap:$W/numina/trace-m1
