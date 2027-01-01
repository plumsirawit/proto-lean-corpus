# Left-To-Solve package (Cobra GO; Apex sealing conditions): sealed trace dir -> fm02-left-to-solve-v1
set -euo pipefail
O=$R/work/lts-full; L=$R/src/left-to-solve-legal; P=$R/handoff/fm02-left-to-solve-v1; test ! -e $P
(cd $L && sha256sum -c SHA256SUMS)
(cd $O && sha256sum receipt_private.jsonl parents.jsonl seal.json > RECEIPT_SHA256SUMS && cat RECEIPT_SHA256SUMS)
FM02_REBIND_STMT=0 FM02_EXTRA_FILES=$O/receipt_private.jsonl=lts_receipt.jsonl:$O/seal.json=lts_seal.json:$L/LICENSE=LICENSE:$L/NOTICE=NOTICE:$L/SOURCE=LICENSE_SOURCE.txt \
  $PY $F/py/package.py fm02-left-to-solve-v1 $P $O/parents.jsonl - $O/sealed > $R/work/pkg-left-to-solve-v1.log
$PY $F/py/check_statements.py $P
$PY - $P <<'PY'
import sys, glob, json, collections, pyarrow.parquet as pq, pyarrow.compute as pc
d = sys.argv[1]; per = collections.defaultdict(set); par = set(); n = 0; reg = collections.Counter(); snap = collections.Counter()
for f in sorted(glob.glob(d + '/rows-*.parquet')):
    t = pq.read_table(f, columns=['proof_id', 'parent_id', 'problem_cluster_id', 'region', 'sup_chars'])
    n += t.num_rows
    for p, a, c, r, s in zip(*(t.column(x).to_pylist() for x in ('proof_id', 'parent_id', 'problem_cluster_id', 'region', 'sup_chars'))):
        per[c].add(p); par.add(a); reg[r] += s
S = set(pq.read_table(d + '/statements.parquet', columns=['parent_id']).column('parent_id').to_pylist())
pr = pq.read_table(d + '/proofs.parquet', columns=['id', 'ok']).to_pylist()
for l in open(d + '/lts_receipt.jsonl'):
    r = json.loads(l)
    if r['status'] == 'kept': snap[r['provenance']['snapshot_commit']] += 1
print(dict(rows=n, proofs_ok=sum(p['ok'] for p in pr), proofs_failed=sum(not p['ok'] for p in pr), proofs_with_rows=len(set().union(*per.values())),
           clusters=len(per), max_per_cluster=max(len(v) for v in per.values()), parents=len(par), parents_covered=len(par & S),
           sup_by_region=dict(reg), kept_snapshot_commits=dict(snap)))
PY
cd $P && sha256sum -c SHA256SUMS --quiet && echo SHA256SUMS_OK && sha256sum manifest.json SHA256SUMS
