# usage: repair_split.sh ITEMS.jsonl TRACE_DIRS(comma) OUT_ITEMS.jsonl CHUNK_DIR   (FM02_MSUFFIX selects the id suffix)
set -euo pipefail
$PY $F/py/repair.py "$1" "$2" "$3" $F/data/renames_verified.json
bash $F/jobs/split_by_2000.sh "$3" "$4"
