# usage: ARGS="<package_id> <licence> <parents.jsonl> <rebind 0|1>"  (one package per licence; receipts pinned first)
set -euo pipefail
PKG=$1; LIC=$2; PAR=$3; RB=$4
P=$R/work/${V3DIR:-rescue-v3}; FD=$P/final; O=$R/handoff/$PKG; test ! -e $O
(cd $FD && grep -E " (keep|migration_receipt)_${LIC}\.jsonl$" RECEIPT_SHA256SUMS | sha256sum -c -)
FM02_REBIND_STMT=$RB FM02_LICENCE=$LIC FM02_LICENCE_ITEMS=$FD/keep_${LIC}.jsonl \
FM02_EXTRA_FILES=$FD/migration_receipt_${LIC}.jsonl=migration_receipt.jsonl:$FD/select_stats.json=rescue_select_stats.json \
  $PY $F/py/package.py $PKG $O $PAR - $P/r0/trace $P/r1/trace $P/r2/trace > $R/work/pkg-$PKG.log
$PY $F/py/check_statements.py $O
$PY - $O $FD/keep_${LIC}.jsonl <<'PY'
import sys, glob, json, collections, pyarrow.parquet as pq
d = sys.argv[1]; keep = {json.loads(l)['id'] for l in open(sys.argv[2])}
pr = pq.read_table(d + '/proofs.parquet').to_pylist(); okp = {p['id'] for p in pr if p['ok']}
n = 0; per = collections.defaultdict(set); par = set(); pids = set()
for f in sorted(glob.glob(d + '/rows-*.parquet')):
    t = pq.read_table(f, columns=['proof_id', 'parent_id', 'problem_cluster_id'])
    n += t.num_rows
    for p, a, c in zip(*(t.column(x).to_pylist() for x in ('proof_id', 'parent_id', 'problem_cluster_id'))):
        per[c].add(p); par.add(a); pids.add(p)
S = set(pq.read_table(d + '/statements.parquet', columns=['parent_id']).column('parent_id').to_pylist())
print(dict(rows=n, proofs_ok=len(okp), keep=len(keep), ok_not_in_keep=len(okp - keep), proofs_with_rows=len(pids),
           max_new_per_cluster=max(len(v) for v in per.values()), clusters=len(per), parents_covered=len(par & S), parents=len(par)))
PY
cd $O && sha256sum -c SHA256SUMS --quiet && echo SHA256SUMS_OK && sha256sum manifest.json SHA256SUMS
