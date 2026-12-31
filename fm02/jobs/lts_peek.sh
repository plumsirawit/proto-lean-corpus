set -euo pipefail
$PY - $R/src/left-to-solve $R/src/left-to-solve-problems <<'PY'
import sys, glob, collections, pyarrow.parquet as pq
S, PD = sys.argv[1:3]
P = {r['id']: r for r in pq.read_table(PD + '/data/open-problems.parquet', columns=['id', 'lean_module', 'lean_file', 'formalized_here', 'lean_statement_file', 'proof_outcome']).to_pylist()}
mods = collections.Counter(); shown = collections.Counter()
for f in sorted(glob.glob(S + '/data/train-*.parquet')):
    for r in pq.read_table(f, columns=['id', 'kind', 'is_reduction_step', 'problem_id', 'problem_source', 'proof', 'lean_declaration']).to_pylist():
        if r['kind'] != 'proof' or r['is_reduction_step']: continue
        p = P.get(r['problem_id']) or {}
        mods[(str(p.get('lean_module'))[:22], bool(p.get('formalized_here')))] += 1
        key = 'fh' if p.get('formalized_here') else 'fc'
        if shown[key] < 1 and len(r['proof']) < 2500:
            shown[key] += 1
            print('=====', key, r['id'], r['problem_source'], p.get('lean_module'), p.get('lean_file'), p.get('proof_outcome'))
            print(r['proof'][:1500]); print('--- statement file:'); print((p.get('lean_statement_file') or '')[:1200])
print(mods.most_common(15))
PY
