#!/bin/bash
# decl_kind histogram over a trace dir (aggregate only)
set -euo pipefail
$PY -c "
import sys, json, glob, collections; sys.path.insert(0, '$F/py'); from v07_pilot import read_jsonl_zst
K = collections.Counter()
for p in sorted(glob.glob('$1/raw-*.jsonl.zst')):
    for l in read_jsonl_zst(p):
        try: r = json.loads(l)
        except ValueError: continue
        for c in r.get('cmds') or []:
            if c and c.get('decl_name'): K[(r['id'].split(':')[0].split('-')[0], c.get('decl_kind'), bool(c.get('val_span')))] += 1
for k, v in K.most_common(): print(v, k)
"
