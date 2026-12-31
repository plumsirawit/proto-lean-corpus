set -euo pipefail
$PY - $R/src/left-to-solve $R/src/left-to-solve-problems $R/work/lts-pilot <<'PY'
import sys, glob, json, collections, statistics, pyarrow.parquet as pq
S, PD, O = sys.argv[1:4]
P = {r['id']: r for r in pq.read_table(PD + '/data/open-problems.parquet', columns=['id', 'proof_outcome', 'statement_review', 'formalized_here', 'lean_statement_file']).to_pylist()}
per = collections.Counter()
for f in sorted(glob.glob(S + '/data/train-*.parquet')):
    for r in pq.read_table(f, columns=['kind', 'is_reduction_step', 'problem_id']).to_pylist():
        p = P.get(r['problem_id'])
        if r['kind'] == 'proof' and not r['is_reduction_step'] and p and p['proof_outcome'] in ('known', 'open', 'warmup') and p['statement_review'] != 'misstated' and p['formalized_here'] and p['lean_statement_file']:
            per[r['problem_id']] += 1
print('pool proofs', sum(per.values()), 'problems', len(per), 'capped<=2', sum(min(2, v) for v in per.values()), 'dist', collections.Counter(min(v, 6) for v in per.values()))
items = {json.loads(l)['id']: json.loads(l) for l in open(O + '/items.jsonl')}
sup = collections.Counter(); rd = {}
for d in ('trace', 'r1/trace'):
    for f in glob.glob(f'{O}/{d}/rows-*.parquet'):
        for x in pq.read_table(f, columns=['proof_id', 'tactic', 'start_line']).to_pylist():
            if x['start_line'] > items[x['proof_id']]['prelude_lines']: sup[(d, x['proof_id'])] += len(x['tactic']) + 1
for d in ('trace', 'r1/trace'):
    v = sorted(s for (dd, i), s in sup.items() if dd == d)
    print(d, 'proofs', len(v), 'median', statistics.median(v), 'p90', v[int(.9 * len(v))], 'max', v[-1], 'sum', sum(v))
PY
