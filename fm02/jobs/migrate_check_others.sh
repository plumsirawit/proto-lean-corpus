set -euo pipefail
W=$R/work
FM02_UNMIGRATED_TRACE=$W/wb/trace-v11 $PY $F/py/migrate_check.py $W/migrate-check-wb $W/wb/items.jsonl $F/data/renames_verified.json $W/wb/parents.jsonl $W/wb/items_m2.jsonl $W/wb/trace-m2
FM02_UNMIGRATED_TRACE=$W/numina/trace-v11 $PY $F/py/migrate_check.py $W/migrate-check-numina $W/numina-cap/items.jsonl $F/data/renames_verified.json $W/numina/parents.jsonl $W/numina/items_m1.jsonl $W/numina/trace-m1
