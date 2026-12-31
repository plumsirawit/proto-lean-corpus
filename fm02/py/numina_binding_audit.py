"""Per-proof Numina parent-binding audit (private outputs, scratch only). Inventory = the verified (ok) proof ids in the
delivered package's proofs.parquet; cross-checked against the ok set of the trace dirs used by parent_binding_check.py.
Classifies each verified proof's own statement vs its bound parent's statement (exact / textual / substantive) and marks
mismatches explained by the mechanical migration (migrate_check lineage: statement_changed and statement_equivalent).

usage: numina_binding_audit.py OUT_DIR PKG_DIR ITEMS[:...] PARENTS.jsonl TRACE_DIRS[:...] LINEAGE.jsonl
writes OUT_DIR/{candidate_inventory_private.txt, unexplained_mismatch_private.jsonl, migrated_mismatch_private.txt, summary.json}"""
import sys, os, re, json, glob, collections, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyarrow.parquet as pq
from normalize import statement_of, norm_statement, h
OUT, PKG, ITEMS, PAR, TDS, LIN = sys.argv[1:7]
os.makedirs(OUT, exist_ok=True)
ws = lambda s: re.sub(r'\s+', ' ', s or '').strip()
T = pq.read_table(PKG + '/proofs.parquet', columns=['id', 'ok'])
inv = sorted(i for i, o in zip(T.column('id').to_pylist(), T.column('ok').to_pylist()) if o)
tr = set()
for d in TDS.split(':'):
    for f in glob.glob(d + '/items-*.jsonl'):
        for l in open(f):
            r = json.loads(l)
            if r.get('ok'): tr.add(r['id'])
L = {}
for l in open(LIN):
    r = json.loads(l); L[r['proof_id']] = r
P = {}
for l in open(PAR):
    p = json.loads(l); P[p['parent_id']] = (p.get('statement'), p.get('norm_sha256'))
S = set(inv); C = collections.Counter(); un = []; mig = []; seen = set(); per_parent = collections.defaultdict(set)
for path in ITEMS.split(':'):
    for l in open(path):
        i = l.find('"id": "'); pid = l[i + 7:l.find('"', i + 7)]
        if pid not in S: continue
        it = json.loads(l); seen.add(pid); st = statement_of(it['code'], it['theorem']) or ''
        ps, pn = P.get(it['parent_id'], (None, None)); own = h(norm_statement(st)); per_parent[it['parent_id']].add(own)
        kind = 'exact' if ws(ps) == ws(st) else ('textual' if own == pn else 'substantive'); C[kind] += 1
        if kind == 'exact': continue
        lr = L.get(pid)
        if lr and lr.get('statement_changed') and lr.get('statement_equivalent'): C['mismatch_explained_by_migration'] += 1; mig.append(pid)
        else:
            C['mismatch_unexplained'] += 1
            un.append(dict(proof_id=pid, migrated='~' in pid, parent_id=it['parent_id'], kind=kind, own_norm_sha256=own, parent_norm_sha256=pn,
                           own_statement_sha256=hashlib.sha256(ws(st).encode()).hexdigest()))
C['inventory_verified'] = len(inv); C['inventory_equals_trace_ok'] = S == tr; C['inventory_items_found'] = len(seen)
C['parents_with_several_normalized_statements'] = sum(len(v) > 1 for v in per_parent.values())
C['unexplained_parents'] = len({u['parent_id'] for u in un})
C['package_manifest_sha256'] = hashlib.sha256(open(PKG + '/manifest.json', 'rb').read()).hexdigest()
C['package_SHA256SUMS_sha256'] = hashlib.sha256(open(PKG + '/SHA256SUMS', 'rb').read()).hexdigest()
open(OUT + '/candidate_inventory_private.txt', 'w').write('\n'.join(inv) + '\n')
open(OUT + '/migrated_mismatch_private.txt', 'w').write('\n'.join(sorted(mig)) + '\n')
with open(OUT + '/unexplained_mismatch_private.jsonl', 'w') as f:
    for u in sorted(un, key=lambda u: u['proof_id']): f.write(json.dumps(u) + '\n')
json.dump(dict(C), open(OUT + '/summary.json', 'w'), indent=1); print(json.dumps(C, indent=1))
