set -euo pipefail
O=$R/work/lanes/stp2; test ! -e $O/items.jsonl
$PY $F/py/prep_stp2.py $O
bash $F/jobs/split_by_2000.sh $O/items.jsonl $O/chunks
