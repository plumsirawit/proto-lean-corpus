set -euo pipefail
G=$R/work/goedel-v2; O=$R/work/migrate-check-v2
$PY $F/py/original_statement_text.py $O/original_statements_text_private.jsonl $G/items.jsonl $G/items_m1_b1.jsonl:$G/items_m1_b2.jsonl
# cross-check: same proof_id order and identical original_statement_sha256 as the sealed digest sidecar
paste -d'\t' <(jq -r '[.proof_id,.original_statement_sha256]|@tsv' $O/original_statements_text_private.jsonl) \
             <(jq -r '[.proof_id,.original_statement_sha256]|@tsv' $O/migrated_statements_private.jsonl) | awk -F'\t' '{n++; if($1!=$3||$2!=$4)b++} END{print "crosscheck rows",n,"mismatch",b+0}'
cd $O && sha256sum original_statements_text_private.jsonl | tee -a RECEIPT_SHA256SUMS
