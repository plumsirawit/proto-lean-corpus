set -euo pipefail
P=$R/work/${V3DIR:-rescue-v3}; test ! -e $P/r0; mkdir -p $P
$PY $F/py/pilot_v3.py full $P $F/data/renames_v3_verified.json
bash $F/jobs/split_by_2000.sh $P/r0/items.jsonl $P/r0/chunks
