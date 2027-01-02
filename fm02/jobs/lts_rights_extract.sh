#!/bin/bash
# v0.7: rights-first inputs for the held Left-To-Solve FC-target proofs (and the kept set, for calibration).
# Private per-proof output stays on $SCRATCH (work/lts-rights/); only aggregates go to git.
set -euo pipefail
T=$TMPDIR/lts; mkdir -p $T; O=$R/work/lts-rights; mkdir -p $O
zstd -dc -T4 $R/fm02-custody-20270101.tar.zst | tar -C $T -xf - --wildcards 'src/left-to-solve/*' 'src/left-to-solve-problems/*' 'work/lts-full/receipt_private.jsonl'
$PY - $T $O <<'PY'
import sys, re, glob, json, collections, pyarrow.parquet as pq
T, O = sys.argv[1], sys.argv[2]
P = {r['id']: r for r in pq.read_table(T + '/src/left-to-solve-problems/data/open-problems.parquet').to_pylist()}
kept = {json.loads(l)['proof_id'][4:] for l in open(T + '/work/lts-full/receipt_private.jsonl') if json.loads(l).get('status') == 'kept'}
HDR = re.compile(r'SPDX-License-Identifier:\s*Apache-2\.0|Licensed under the Apache License|Apache License,? Version 2\.0|License:\s*Apache[- ]2\.0', re.I)
C = collections.Counter(); out = open(O + '/proofs.tsv', 'w')
for f in sorted(glob.glob(T + '/src/left-to-solve/data/train-*.parquet')):
    for r in pq.read_table(f, columns=['id', 'kind', 'is_reduction_step', 'problem_id', 'proof', 'pull_request', 'checked_against']).to_pylist():
        if r['kind'] != 'proof' or r['is_reduction_step']:
            continue
        p = P.get(r['problem_id'])
        if p is None or p.get('proof_outcome') not in ('known', 'open', 'warmup') or p.get('statement_review') == 'misstated':
            continue
        fc = not (p.get('formalized_here') and p.get('lean_statement_file'))
        grp = 'fc_target' if fc else ('kept' if r['id'] in kept else 'other_keepable')
        hdr = bool(HDR.search((r['proof'] or '')[:3000]))
        nd = 'native_decide' in (r['proof'] or '')
        C[(grp, 'hdr' if hdr else '-', 'nd' if nd else '-')] += 1
        out.write(f"{r['id']}\t{grp}\t{r['pull_request']}\t{int(hdr)}\t{int(nd)}\t{r.get('checked_against') or ''}\n")
out.close()
print(sorted(C.items()))
PY
cut -f2 $O/proofs.tsv | sort | uniq -c
