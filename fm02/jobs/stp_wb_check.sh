#!/bin/bash
set -euo pipefail
module load eth_proxy
P=$TMPDIR/pk; mkdir -p $P; rclone copy gdrive:proto-lean-corpus/formalmath-02/handoff/fm02-stp-v2/ $P/ --include statements.parquet --include decls.parquet --include manifest.json --include stats.json --include stp2_prep_stats.json
$PY -c "
import pyarrow.parquet as pq, collections, json
s = pq.read_table('$P/statements.parquet', columns=['parent_id','wb_names']).to_pylist()
print('statements', len(s), 'wb_names types', collections.Counter(type(r['wb_names']).__name__ for r in s))
print('non-empty wb_names', sum(bool(r['wb_names']) for r in s), 'examples', [r['wb_names'] for r in s if r['wb_names']][:3])
d = pq.read_table('$P/decls.parquet', columns=['proof_id','parent_id','is_main']).to_pylist()
ps = {r['parent_id'] for r in s}; print('decl parents found in statements', sum(r['parent_id'] in ps for r in d if r['is_main']), 'of main decls', sum(r['is_main'] for r in d))
m = json.load(open('$P/manifest.json')); print({k: v for k, v in m.items() if 'lic' in k.lower() or 'wb' in k.lower() or 'notice' in k.lower()})
"
grep -i -m5 "workbook\|wb_\|licen" $P/stats.json $P/stp2_prep_stats.json | cut -c1-300
