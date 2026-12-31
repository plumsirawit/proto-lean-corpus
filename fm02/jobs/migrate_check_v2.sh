set -euo pipefail
G=$R/work/goedel-v2
FM02_UNMIGRATED_TRACE=$G/trace-v3 $PY $F/py/migrate_check.py $R/work/migrate-check-v2 $G/items.jsonl $F/data/renames_verified.json $G/parents.jsonl \
  $G/items_m1_b1.jsonl:$G/items_m1_b2.jsonl $G/trace-v3-m1-b1:$G/trace-v3-m1-b2
