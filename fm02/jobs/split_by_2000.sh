# usage: split_by_2000.sh ITEMS.jsonl OUTDIR   -> OUTDIR/chunk-NNNNN.jsonl (~2,000 items each, modulo mapping) and OUTDIR/N
set -euo pipefail
N=$(( $(wc -l < "$1") / 2000 + 1 ))
$PY $F/py/split_items.py "$1" "$2" $N
echo $N > "$2/N"
