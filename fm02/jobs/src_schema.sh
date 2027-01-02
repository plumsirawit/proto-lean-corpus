#!/bin/bash
# aggregate schema + licence counts of v0.6.1 sources.parquet (Nemotron cc-by, STP v2)
set -euo pipefail
module load eth_proxy
D=gdrive:proto-lean-corpus/formalmath-02/handoff; P=$TMPDIR/pk
for p in fm02-nemotron-cc-by-v1 fm02-nemotron-cc-by-rescue-v3 fm02-stp-v2; do mkdir -p $P/$p; rclone copy $D/$p/ $P/$p/ --include sources.parquet --include decls.parquet --include statements.parquet; done
$PY -c "
import pyarrow.parquet as pq, collections, glob
for f in sorted(glob.glob('$P/*/sources.parquet')):
    t = pq.read_table(f); print('==', f.split('/')[-2], t.num_rows, t.column_names)
    for c in t.column_names:
        if 'lic' in c.lower() or c in ('source',):
            print('  ', c, collections.Counter(t.column(c).to_pylist()).most_common(6))
    ids = t.column('proof_id').to_pylist(); print('   ids unique', len(set(ids)) == len(ids), 'example', ids[0])
    print('   native_decide', sum('native_decide' in x for x in t.column('code').to_pylist()))
for f in sorted(glob.glob('$P/*/decls.parquet')) + sorted(glob.glob('$P/*/statements.parquet')):
    print('==', f.split('/')[-2], f.split('/')[-1], pq.read_schema(f).names)
a = set(pq.read_table('$P/fm02-nemotron-cc-by-v1/sources.parquet', columns=['proof_id']).column(0).to_pylist())
b = set(pq.read_table('$P/fm02-nemotron-cc-by-rescue-v3/sources.parquet', columns=['proof_id']).column(0).to_pylist())
print('nemotron v1', len(a), 'rescue', len(b), 'overlap', len(a & b), 'union', len(a | b))
"
