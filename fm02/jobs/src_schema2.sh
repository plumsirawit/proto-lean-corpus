#!/bin/bash
# aggregate schema + licence/source counts of v0.6.1 packages (PKGS env, space-separated). Aggregates only.
set -euo pipefail
module load eth_proxy
D=gdrive:proto-lean-corpus/formalmath-02/handoff; P=$TMPDIR/pk
for p in $PKGS; do mkdir -p $P/$p; rclone copy $D/$p/ $P/$p/ --include sources.parquet --include decls.parquet --include statements.parquet --include LICENSE* --include NOTICE; done
ls $P/*
$PY -c "
import pyarrow.parquet as pq, collections, glob
ids = {}
for f in sorted(glob.glob('$P/*/sources.parquet')):
    s = pq.read_schema(f); print('==', f.split('/')[-2], pq.ParquetFile(f).metadata.num_rows, s.names)
    cols = [c for c in s.names if 'lic' in c.lower() or c in ('source', 'source_revision', 'migrated')]
    t = pq.read_table(f, columns=cols + ['proof_id'])
    for c in cols:
        print('  ', c, collections.Counter(t.column(c).to_pylist()).most_common(8))
    x = t.column('proof_id').to_pylist(); ids[f.split('/')[-2]] = set(x)
    print('   ids unique', len(set(x)) == len(x), 'prefix', collections.Counter(i.split(':')[0] for i in x).most_common(4))
    c = pq.read_table(f, columns=['code']).column(0).to_pylist(); print('   native_decide', sum('native_decide' in y for y in c))
for f in sorted(glob.glob('$P/*/decls.parquet')) + sorted(glob.glob('$P/*/statements.parquet')):
    print('==', f.split('/')[-2], f.split('/')[-1], pq.ParquetFile(f).metadata.num_rows, pq.read_schema(f).names)
for f in sorted(glob.glob('$P/*/decls.parquet')):
    t = pq.read_table(f, columns=['parent_id']); print('  parent prefix', f.split('/')[-2], collections.Counter((p or 'None').split(':')[0] for p in t.column(0).to_pylist()).most_common(4))
for f in sorted(glob.glob('$P/*/statements.parquet')):
    if 'wb_names' in pq.read_schema(f).names:
        t = pq.read_table(f, columns=['wb_names']); print('  wb_names nonempty', f.split('/')[-2], sum(bool(v) for v in t.column(0).to_pylist()), t.num_rows)
k = sorted(ids)
for i in range(len(k)):
    for j in range(i + 1, len(k)):
        print('overlap', k[i], k[j], len(ids[k[i]] & ids[k[j]]))
"
