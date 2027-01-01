set -euo pipefail
P=$R/work/${V3DIR:-rescue-v3}
$PY $F/py/rescue_select.py $P 2 $F/data/renames_v3_verified.json $R/handoff
cd $P/final && sha256sum *.jsonl select_stats.json > RECEIPT_SHA256SUMS && cat RECEIPT_SHA256SUMS
