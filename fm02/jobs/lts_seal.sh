set -euo pipefail
O=$R/work/lts-full; rm -rf $O/sealed $O/parents.jsonl $O/receipt_private.jsonl $O/seal.json   # own derived outputs only
$PY $F/py/lts_seal.py $O $R/src/left-to-solve-problems $R/handoff
