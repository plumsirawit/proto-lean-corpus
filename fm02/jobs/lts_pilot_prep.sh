# Left-To-Solve bounded pilot: select direct proofs, build replay items, split into 8 chunks of ~250
set -euo pipefail
O=$R/work/lts-pilot; test ! -e $O/items.jsonl
$PY $F/py/lts_pilot.py prep $R/src/left-to-solve $R/src/left-to-solve-problems $O ${1:-2000}
$PY $F/py/split_items.py $O/items.jsonl $O/chunks 8; echo 8 > $O/chunks/N
