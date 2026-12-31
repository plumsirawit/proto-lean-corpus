"""Left-To-Solve pilot, step 0 (aggregates + 3 structural samples to the log, scratch only): kinds, fidelity outcomes of the
targeted catalogue problems, imports, sizes, provenance fields.
usage: lts_inspect.py SRC_DIR PROBLEMS_DIR"""
import sys, re, json, glob, collections
import pyarrow.parquet as pq
S, PD = sys.argv[1:3]
P = {r['id']: r for r in pq.read_table(PD + '/data/open-problems.parquet', columns=['id', 'kind', 'status', 'proof_outcome', 'statement_review', 'source', 'lean_module', 'lean_declaration']).to_pylist()}
C = collections.Counter(); imp = collections.Counter(); samp = 0
for f in sorted(glob.glob(S + '/data/train-*.parquet')):
    for r in pq.read_table(f).to_pylist():
        k = r['kind']; step = bool(r['is_reduction_step']); C[f'kind_{k}_step{int(step)}'] += 1
        C['checked_against_' + str(r['checked_against'])[:12]] += 1
        C['has_credit_or_pr'] += bool(r['credited_handles'] or r['pull_request'])
        if k == 'proof' and not step:
            p = P.get(r['problem_id']) or {}
            C['direct_outcome_' + str(p.get('proof_outcome'))] += 1; C['direct_review_' + str(p.get('statement_review'))] += 1
            C['direct_source_' + str(r['problem_source'])] += 1; C['direct_has_decl'] += bool(r['lean_declaration'])
            C['direct_bytes'] += r['bytes'] or 0
            for m in re.findall(r'(?m)^import\s+(\S+)', r['proof'] or ''): imp[re.sub(r'\.[^.]+$', '.*', m) if m.startswith('FormalConjectures.') else m] += 1
            C['direct_type_of'] += 'type_of%' in (r['proof'] or '')
            if samp < 3 and 1500 < (r['bytes'] or 0) < 6000:
                samp += 1; print('=====', r['id'], r['file'], r['lean_declaration'], p.get('proof_outcome')); print('\n'.join((r['proof'] or '').split('\n')[:40]))
print(json.dumps(dict(sorted(C.items())), indent=1)); print(imp.most_common(25))
