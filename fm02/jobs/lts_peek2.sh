set -euo pipefail
$PY - $R/src/left-to-solve-problems <<'PY'
import sys, re, collections, pyarrow.parquet as pq
T = pq.read_table(sys.argv[1] + '/data/open-problems.parquet', columns=['id', 'formalized_here', 'lean_statement_file', 'lean_declaration']).to_pylist()
C = collections.Counter(); shown = 0
for r in T:
    s = r['lean_statement_file'] or ''
    if not r['formalized_here'] or not s: continue
    C['files'] += 1; C['has_sorry'] += bool(re.search(r'\bsorry\b', s)); C['imports_only_mathlib'] += set(re.findall(r'(?m)^import\s+(\S+)', s)) <= {'Mathlib'}
    C['main_theorem'] += bool(re.search(r'(?m)^\s*theorem\s+main\b', s)); C['main_def'] += bool(re.search(r'(?m)^\s*(?:noncomputable\s+)?(?:def|abbrev)\s+main\b', s))
    C['answer_macro'] += 'answer(' in s
    if shown < 2: shown += 1; print('=====', r['id'], r['lean_declaration']); print('\n'.join(s.split('\n')[-25:]))
print(dict(C))
PY
