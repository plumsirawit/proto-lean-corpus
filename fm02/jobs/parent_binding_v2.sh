set -euo pipefail
G=$R/work/goedel-v2; O=$R/work/migrate-check-v2
$PY $F/py/parent_binding_check.py $O/parent_binding_v2.json $G/items.jsonl:$G/items_m1_b1.jsonl:$G/items_m1_b2.jsonl $G/parents.jsonl \
  $G/trace-v3:$G/trace-v3-m1-b1:$G/trace-v3-m1-b2
cd $O && sha256sum migrated_lineage_private.jsonl migrated_code_sha256_private.jsonl summary.json parent_binding_v2.json > RECEIPT_SHA256SUMS && cat RECEIPT_SHA256SUMS
