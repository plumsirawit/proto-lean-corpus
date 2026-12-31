set -euo pipefail
G=$R/work/goedel-v2; O=$R/work/migrate-check-v2
$PY $F/py/original_statement_text.py $O/original_statements_text_private.jsonl $G/items.jsonl $G/items_m1_b1.jsonl:$G/items_m1_b2.jsonl
# crosscheck: original_statement_text_xcheck.sh (no jq on compute nodes)
cd $O && sha256sum original_statements_text_private.jsonl | tee -a RECEIPT_SHA256SUMS
