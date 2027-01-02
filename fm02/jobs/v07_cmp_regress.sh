#!/bin/bash
# Regression test (private, $TMPDIR only): committed compare on NAME/replay-merged (single raw-0) vs working-tree sharded
# merge + grouped compare. Prints metrics diff and per-table row counts / id-set hashes. ARGS="NAME"
set -euo pipefail
NAME=$1; W=$R/work/v07/$NAME; T=$TMPDIR/rg; mkdir -p $T/old $T/new $T/merged $T/code
git -C ~/lvr-formalmath-02 show HEAD:fm02/py/v07.py > $T/code/v07.py; git -C ~/lvr-formalmath-02 show HEAD:fm02/py/v07_pilot.py > $T/code/v07_pilot.py
export FM02_TRACER_SHA256=x FM02_RUN_ID=regress FM02_TRACER_REV=x
$PY $F/py/v07_retry.py merge $W/replay $W/replay-retry $T/merged
ls $T/merged | wc -l
$PY $T/code/v07.py compare $W/lin $W/replay-merged $W/env.json $T/old > /dev/null
FM02_CMP_GROUP_BYTES=${GB:-4e7} $PY $F/py/v07.py compare $W/lin $T/merged $W/env.json $T/new > /dev/null
$PY -c "
import json, glob, hashlib, sys, pyarrow.parquet as pq
a = json.load(open('$T/old/metrics.json')); b = json.load(open('$T/new/metrics.json'))
def flat(d, p=''):
    o = {}
    for k, v in d.items():
        if isinstance(v, dict): o.update(flat(v, p + k + '.'))
        else: o[p + k] = v
    return o
fa, fb = flat(a), flat(b)
diff = {k: (fa.get(k), fb.get(k)) for k in set(fa) | set(fb) if fa.get(k) != fb.get(k)}
print('metrics diff', diff)
bad = bool(set(diff) - {'counters.compare_groups'})
for t in sorted(set(f.split('/')[-1] for f in glob.glob('$T/old/*.parquet'))):
    r = []
    for d in ('old', 'new'):
        x = pq.read_table('$T/' + d + '/' + t)
        rows = sorted(json.dumps({k: w for k, w in v.items() if k != 'adapter_sha256'}, sort_keys=True, default=str) for v in x.to_pylist())   # adapter_sha256 = sha of v07.py itself
        r.append((x.num_rows, hashlib.sha256('\\n'.join(rows).encode()).hexdigest()[:16]))
    same = r[0] == r[1]; bad |= not same
    print(t, r, 'SAME' if same else 'DIFF')
    if not same:
        xo, xn = pq.read_table('$T/old/' + t), pq.read_table('$T/new/' + t)
        key = 'trajectory_id' if 'trajectory_id' in xo.column_names else xo.column_names[0]
        do = {str(v[key]): v for v in xo.to_pylist()}; dn = {str(v[key]): v for v in xn.to_pylist()}
        print('  key sets equal', set(do) == set(dn), 'cols old-only', set(xo.column_names) - set(xn.column_names), 'new-only', set(xn.column_names) - set(xo.column_names))
        cc = {}
        for k in set(do) & set(dn):
            for c in xo.column_names:
                if c in dn[k] and do[k][c] != dn[k][c]:
                    cc.setdefault(c, []).append(k)
        for c, ks in cc.items():
            print('  col', c, 'differs in', len(ks), 'rows; e.g.', ks[0], repr(do[ks[0]][c])[:200], '->', repr(dn[ks[0]][c])[:200])
sys.exit(1 if bad else 0)
"
