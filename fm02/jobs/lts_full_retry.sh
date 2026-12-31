set -euo pipefail
O=$R/work/lts-full; test ! -e $O/r1/items.jsonl
LTS_RETRY_CHANGED_ONLY=1 $PY $F/py/lts_pilot.py retry $O
N=$(( $(wc -l < $O/r1/items.jsonl) / 250 + 1 ))
$PY $F/py/split_items.py $O/r1/items.jsonl $O/r1/chunks $N; echo $N > $O/r1/chunks/N
