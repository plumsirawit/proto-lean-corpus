# Left-To-Solve scale run (Cobra GO 31 Dec): whole pool, sealed binding at selection, 40 chunks
set -euo pipefail
O=$R/work/lts-full; test ! -e $O/items.jsonl
$PY $F/py/lts_pilot.py prep $R/src/left-to-solve $R/src/left-to-solve-problems $O 0
$PY $F/py/split_items.py $O/items.jsonl $O/chunks 40; echo 40 > $O/chunks/N
