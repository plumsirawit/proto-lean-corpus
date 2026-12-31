set -euo pipefail
O=$R/work/lts-pilot; test ! -e $O/r1/items.jsonl
$PY $F/py/lts_pilot.py retry $O
$PY $F/py/split_items.py $O/r1/items.jsonl $O/r1/chunks 4; echo 4 > $O/r1/chunks/N
