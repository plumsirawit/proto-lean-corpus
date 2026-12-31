"""Private scratch sidecar (stays on scratch, not packaged): per migrated proof, its own ORIGINAL named-statement text, so the
mechanical rewrite can be reapplied to each proof's own header (a statement-lineage parent may keep an alpha-equivalent
representative with different theorem/binder spelling). Same inventory as migrated_lineage_private.jsonl (join on proof_id;
row order differs) and same inventory and row order as
migrated_statements_private.jsonl (b1 then b2).
Fields: proof_id, original_id, parent_id ('stmt:'+norm_statement_sha256[:16] of the original item, as rebind_parents.py),
original_statement (normalize.statement_of text: up to depth-0 `:=`, comments stripped, NOT whitespace-collapsed),
original_statement_sha256 = sha256(UTF-8 of whitespace-collapsed original_statement) (same convention as the sealed sidecar).

usage: original_statement_text.py OUT.jsonl ITEMS.jsonl MIGRATED_ITEMS[:...]"""
import sys, os, re, json, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of
OUT, ITEMS, MIG = sys.argv[1:4]
ws = lambda s: re.sub(r'\s+', ' ', s or '').strip()
H = lambda s: hashlib.sha256(ws(s).encode()).hexdigest()
order = []
for p in MIG.split(':'):
    for l in open(p):
        r = json.loads(l); order.append((r['id'], r['id'].split('~')[0]))
want = {o for _, o in order}; orig = {}
for l in open(ITEMS):
    i = l.find('"id": "'); oid = l[i + 7:l.find('"', i + 7)]
    if oid in want:
        it = json.loads(l); orig[oid] = (statement_of(it['code'], it['theorem']) or '', it['norm_statement_sha256'])
n = 0
with open(OUT, 'w') as fo:
    for pid, o in order:
        s, k = orig[o]
        fo.write(json.dumps(dict(proof_id=pid, original_id=o, parent_id='stmt:' + k[:16], original_statement=s,
                                 original_statement_sha256=H(s)), ensure_ascii=False) + '\n'); n += 1
print('rows', n, 'missing_original', len(want) - len(orig))
