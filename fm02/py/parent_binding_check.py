"""Parent-binding check for a prepared source (aggregates only): does each verified proof's own statement match the statement
stored for its bound parent? Mismatches are split into textual (same alpha-normalized statement hash, so the same problem
up to binder names and whitespace) and substantive (different normalized statement under the same parent_id, e.g. several
Lean Workbook name variants bound to one 'wb:<name>' parent, which keeps the first statement seen).

usage: parent_binding_check.py OUT.json ITEMS[:...] PARENTS.jsonl TRACE_DIRS[:...]"""
import sys, os, re, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of, norm_statement, h
OUT, ITEMS, PAR, TDS = sys.argv[1:5]
ws = lambda s: re.sub(r'\s+', ' ', s or '').strip()
ok = set()
for d in TDS.split(':'):
    for f in glob.glob(d + '/items-*.jsonl'):
        for l in open(f):
            r = json.loads(l)
            if r.get('ok'): ok.add(r['id'])
P = {}
for l in open(PAR):
    p = json.loads(l); P[p['parent_id']] = (p.get('statement'), p.get('norm_sha256'))
C = collections.Counter(); per_parent = collections.defaultdict(set)
for path in ITEMS.split(':'):
    for l in open(path):
        i = l.find('"id": "'); pid = l[i + 7:l.find('"', i + 7)]
        if pid not in ok: continue
        it = json.loads(l); st = statement_of(it['code'], it['theorem']) or ''
        ps, pn = P.get(it['parent_id'], (None, None)); kind = it['parent_id'].split(':')[0]
        own = h(norm_statement(st)); per_parent[it['parent_id']].add(own)
        C['verified'] += 1; C['verified_' + kind] += 1
        if ws(ps) == ws(st): C['match_exact'] += 1; C['match_exact_' + kind] += 1
        elif own == pn: C['mismatch_textual'] += 1; C['mismatch_textual_' + kind] += 1
        else: C['mismatch_substantive'] += 1; C['mismatch_substantive_' + kind] += 1
C['parents_used'] = len(per_parent)
C['parents_with_several_normalized_statements'] = sum(len(v) > 1 for v in per_parent.values())
C['distinct_normalized_statements'] = len(set().union(*per_parent.values())) if per_parent else 0
json.dump(dict(C), open(OUT, 'w'), indent=1); print(json.dumps(C, indent=1))
