set -euo pipefail
G=$R/work/goedel-v2; O=$R/work/migrate-check-v2
$PY $F/py/original_statement_sidecar.py $O/migrated_statements_private.jsonl $G/items.jsonl $G/items_m1_b1.jsonl:$G/items_m1_b2.jsonl
cd $O && sha256sum migrated_statements_private.jsonl | tee -a RECEIPT_SHA256SUMS
