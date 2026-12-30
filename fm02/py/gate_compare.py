"""Tracer gate: compare FormalMath-02 tracer (file mode) with the instrumented REPL (FormalMath prepare_repl.py,
profile 1, repl@7cd717a5) on the same files. Compares original-syntax TacticInfo nodes as multisets of
(start, end, kind, text, goals). usage: gate_compare.py DIR  (DIR/*.lean, *.repl.json, *.mine.json)"""
import sys, os, json, glob, collections
sys.path.insert(0, sys.argv[2])
import prepare_repl
D = sys.argv[1]; C = collections.Counter()
for f in sorted(glob.glob(D + '/*.lean')):
    b = f[:-5]
    try:
        rep = json.loads(open(b + '.repl.json').read()); mine = json.loads(open(b + '.mine.json').read())
    except Exception:
        C['files_missing_output'] += 1; continue
    C['files'] += 1
    if mine.get('n_errors') or any(m.get('severity') == 'error' for m in rep.get('messages', [])):
        C['files_with_errors'] += 1; continue
    src = open(f, 'rb').read()
    R = collections.Counter(); M = collections.Counter()
    for i, g, a, s, e, orig, kind, *rest in prepare_repl.rows(src, rep):
        if orig and a is not None and g is not None:
            R[(s['line'], s['column'], e['line'], e['column'], kind, a, tuple(g))] += 1
    for st in mine['steps']:
        if st['original']:
            M[(st['start']['line'], st['start']['column'], st['end']['line'], st['end']['column'], st['kind'], st['text'],
               tuple(st['goals_before']))] += 1
    C['repl_nodes'] += sum(R.values()); C['mine_nodes'] += sum(M.values())
    C['matched'] += sum((R & M).values())
    Rk = collections.Counter(); Mk = collections.Counter()
    for k, v in R.items(): Rk[k[:6]] += v
    for k, v in M.items(): Mk[k[:6]] += v
    C['matched_ignoring_goals'] += sum((Rk & Mk).values())
    C['files_identical'] += (R == M)
print(json.dumps(dict(C), indent=1))
