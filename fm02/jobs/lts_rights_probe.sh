#!/bin/bash
# v0.7: schema/metadata probe of the archived Left-To-Solve sources (extract to $TMPDIR from the custody archive)
set -euo pipefail
T=$TMPDIR/lts; mkdir -p $T
zstd -dc -T4 $R/fm02-custody-20270101.tar.zst | tar -C $T -xf - --wildcards 'src/left-to-solve*' 'work/lts-full/receipt_private.jsonl' 'work/lts-full/prep.json'
ls -la $T/src/* | head -20
$PY - $T <<'PY'
import sys, pyarrow.parquet as pq, glob, json
T = sys.argv[1]
f = sorted(glob.glob(T + '/src/left-to-solve/data/train-*.parquet'))[0]
s = pq.read_schema(f); print(s)
t = pq.read_table(f).slice(0, 2).to_pylist()
for r in t:
    print({k: (str(v)[:120]) for k, v in r.items() if k != 'proof'})
P = pq.read_table(T + '/src/left-to-solve-problems/data/open-problems.parquet')
print(P.schema.names)
print(open(T + '/src/left-to-solve-legal/SOURCE').read()[:500]); print(open(T + '/src/left-to-solve-legal/NOTICE').read()[:1500])
print(json.load(open(T + '/work/lts-full/prep.json')))
print(open(T + '/work/lts-full/receipt_private.jsonl').readline()[:600])
PY
