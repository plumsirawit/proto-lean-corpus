# usage: ARGS=K   builds r$K items from r$(K-1) and splits them into chunks
set -euo pipefail
P=$R/work/${V3DIR:-pilot-v3}
$PY $F/py/pilot_v3.py round $P $1
bash $F/jobs/split_by_2000.sh $P/r$1/items.jsonl $P/r$1/chunks
