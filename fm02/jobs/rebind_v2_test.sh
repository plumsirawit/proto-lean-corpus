set -euo pipefail
G=$R/work/goedel-v2; T=$R/work/rebind-test; rm -rf $T; mkdir -p $T/a $T/b
$PY $F/py/rebind_parents.py $G/items.jsonl $G/parents_stmt.jsonl $G/parents_stmt_stats.json
for x in items-0.jsonl rows-0.parquet sources-0.parquet decls-0.parquet stats-0.json; do ln -s $G/trace-v3/$x $T/a/$x; ln -s $G/trace-v3-m1-b2/$x $T/b/$x; done
FM02_REBIND_STMT=1 FM02_EXTRA_FILES=$R/work/migrate-check-v2/migrated_lineage_private.jsonl=migration_receipt.jsonl \
  $PY $F/py/package.py test-v2-rebind $T/pkg $G/parents_stmt.jsonl - $T/a $T/b > $T/pkg.log
$PY $F/py/check_statements.py $T/pkg
$PY - $T/pkg <<'PY'
import sys, collections, pyarrow.parquet as pq, pyarrow.compute as pc, glob
d = sys.argv[1]
t = pq.read_table(glob.glob(d + '/rows-*.parquet')[0], columns=['proof_id', 'parent_id', 'wb_name', 'statement_match', 'problem_cluster_id', 'norm_statement_sha256'])
print('rows', t.num_rows, 'statement_match_true', pc.sum(t.column('statement_match')).as_py(), 'wb_name_set', t.num_rows - t.column('wb_name').null_count)
ok = sum(1 for p, c in zip(t.column('parent_id').to_pylist(), t.column('problem_cluster_id').to_pylist()) if p[5:] == c[3:])
print('parent_matches_cluster', ok, 'of', t.num_rows)
D = pq.read_table(d + '/decls.parquet', columns=['parent_id']); print('decl parents stmt:', sum(p.startswith('stmt:') for p in D.column('parent_id').to_pylist()), 'of', D.num_rows)
S = pq.read_table(d + '/statements.parquet'); used = set(t.column('parent_id').to_pylist()); print('statements', S.num_rows, 'used parents', len(used), 'covered', len(used & set(S.column('parent_id').to_pylist())))
PY
ls $T/pkg; cat $G/parents_stmt_stats.json
