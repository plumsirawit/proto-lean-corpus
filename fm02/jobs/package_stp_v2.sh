# STP v2 lane package (v0.6.1 priority 2): STP_Lean@30a52fa0 statement/conjecture-only + STP_Lean_0320 zero-proof-cluster recovery
set -euo pipefail
O=$R/work/lanes/stp2; P=$R/handoff/fm02-stp-v2; test ! -e $P
(cd $O && sha256sum items.jsonl parents.jsonl prep_stats.json > RECEIPT_SHA256SUMS && cat RECEIPT_SHA256SUMS)
FM02_EXTRA_FILES=$O/prep_stats.json=stp2_prep_stats.json \
  $PY $F/py/package.py fm02-stp-v2 $P $O/parents.jsonl - $O/trace > $R/work/pkg-stp-v2.log
$PY $F/py/check_statements.py $P
$PY - $P <<'PY'
import sys, glob, collections, pyarrow.parquet as pq
d = sys.argv[1]; per = collections.defaultdict(set); par = set(); n = 0; lic = collections.Counter(); src = collections.Counter()
for f in sorted(glob.glob(d + '/rows-*.parquet')):
    t = pq.read_table(f, columns=['proof_id', 'parent_id', 'problem_cluster_id', 'licence', 'source', 'sup_chars'])
    n += t.num_rows
    for p, a, c, l, s, x in zip(*(t.column(k).to_pylist() for k in ('proof_id', 'parent_id', 'problem_cluster_id', 'licence', 'source', 'sup_chars'))):
        per[c].add(p); par.add(a); lic[l] += x; src[s] += x
S = set(pq.read_table(d + '/statements.parquet', columns=['parent_id']).column('parent_id').to_pylist())
pr = pq.read_table(d + '/proofs.parquet', columns=['ok']).column('ok').to_pylist()
print(dict(rows=n, proofs_ok=sum(pr), attempted=len(pr), clusters=len(per), max_per_cluster=max(len(v) for v in per.values()),
           parents=len(par), parents_covered=len(par & S), sup_by_licence=dict(lic), sup_by_source=dict(src)))
PY
cd $P && sha256sum -c SHA256SUMS --quiet && echo SHA256SUMS_OK && sha256sum manifest.json SHA256SUMS
