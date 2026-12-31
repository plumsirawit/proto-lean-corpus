set -euo pipefail
G=$R/work/goedel-v2; O=$R/work/migrate-check-v2; P=$R/handoff/fm02-goedel-v2-v2
test ! -e $P
# pinned receipts (verify against sealed RECEIPT_SHA256SUMS before packaging)
(cd $O && grep -E ' (migrated_lineage_private|migrated_code_sha256_private|migrated_statements_private)\.jsonl$' RECEIPT_SHA256SUMS | sha256sum -c -)
FM02_REBIND_STMT=1 FM02_EXTRA_FILES=$O/migrated_lineage_private.jsonl=migration_receipt.jsonl:$O/migrated_code_sha256_private.jsonl=migrated_code_sha256.jsonl:$O/migrated_statements_private.jsonl=migrated_statements.jsonl:$G/parents_stmt_stats.json=parent_lineage_stats.json \
  $PY $F/py/package.py fm02-goedel-v2-v2 $P $G/parents_stmt.jsonl - $G/trace-v3 $G/trace-v3-m1-b1 $G/trace-v3-m1-b2 > $R/work/pkg-goedel-v2-v2.log
$PY $F/py/check_statements.py $P
$PY - $P <<'PY'
import sys, glob, pyarrow.parquet as pq, pyarrow.compute as pc
d = sys.argv[1]; n = sm = wb = ok = 0; used = set()
for f in sorted(glob.glob(d + '/rows-*.parquet')):
    t = pq.read_table(f, columns=['parent_id', 'wb_name', 'statement_match', 'problem_cluster_id'])
    n += t.num_rows; sm += pc.sum(t.column('statement_match')).as_py(); wb += t.num_rows - t.column('wb_name').null_count
    P = t.column('parent_id').to_pylist(); used |= set(P)
    ok += sum(p[5:] == c[3:] for p, c in zip(P, t.column('problem_cluster_id').to_pylist()))
print('rows', n, 'statement_match_true', sm, 'wb_name_set', wb, 'parent_matches_cluster', ok)
pr = pq.read_table(d + '/proofs.parquet'); print('proofs', pr.num_rows)
D = pq.read_table(d + '/decls.parquet', columns=['parent_id']); print('decl parents stmt:', sum(p.startswith('stmt:') for p in D.column('parent_id').to_pylist()), 'of', D.num_rows)
S = set(pq.read_table(d + '/statements.parquet', columns=['parent_id']).column('parent_id').to_pylist()); print('used parents', len(used), 'covered', len(used & S))
PY
cd $P && sha256sum -c SHA256SUMS --quiet && echo SHA256SUMS_OK && sha256sum manifest.json SHA256SUMS
