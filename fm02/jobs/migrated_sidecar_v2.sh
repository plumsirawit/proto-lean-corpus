set -euo pipefail
G=$R/work/goedel-v2; O=$R/work/migrate-check-v2
$PY $F/py/migrated_sidecar.py $O/migrated_code_sha256_private.jsonl $G/items_m1_b1.jsonl:$G/items_m1_b2.jsonl
