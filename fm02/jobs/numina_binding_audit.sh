set -euo pipefail
W=$R/work; O=$W/numina-binding-audit; test ! -e $O
$PY $F/py/numina_binding_audit.py $O $R/handoff/fm02-numina-v1 $W/numina-cap/items.jsonl:$W/numina/items_m1.jsonl $W/numina/parents.jsonl \
  $W/numina/trace-v11:$W/numina/trace-cap:$W/numina/trace-m1 $W/migrate-check-numina/migrated_lineage_private.jsonl
cat $O/unexplained_mismatch_private.jsonl
cd $O && sha256sum candidate_inventory_private.txt unexplained_mismatch_private.jsonl migrated_mismatch_private.txt summary.json > SHA256SUMS && cat SHA256SUMS && sha256sum SHA256SUMS
