"""Inventory-bound sidecar for migrated proofs: per proof, the digest of its own ORIGINAL named statement and of its migrated
named statement, same convention as migrate_check.py's migrated_statement_sha256: sha256(UTF-8 of the whitespace-collapsed
`theorem NAME ... ` text up to the depth-0 `:=`, comments stripped; normalize.statement_of). Same proof_id inventory as
migrated_lineage_private.jsonl (join on proof_id); row order is items_m1_b1 then items_m1_b2, NOT the receipt order.

usage: original_statement_sidecar.py OUT.jsonl ITEMS.jsonl MIGRATED_ITEMS[:...]"""
import sys, os, re, json, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of
OUT, ITEMS, MIG = sys.argv[1:4]
ws = lambda s: re.sub(r'\s+', ' ', s or '').strip()
H = lambda s: hashlib.sha256(ws(s).encode()).hexdigest()
order, mig = [], {}
for p in MIG.split(':'):
    for l in open(p):
        r = json.loads(l); o = r['id'].split('~')[0]; order.append(o); mig[o] = r
orig = {}
for l in open(ITEMS):
    i = l.find('"id": "'); oid = l[i + 7:l.find('"', i + 7)]
    if oid in mig:
        it = json.loads(l); orig[oid] = statement_of(it['code'], it['theorem']) or ''
n = 0
with open(OUT, 'w') as fo:
    for o in order:
        m = mig[o]; s1 = statement_of(m['code'], m['theorem']) or ''
        fo.write(json.dumps(dict(proof_id=m['id'], original_id=o, original_statement_sha256=H(orig[o]),
                                 migrated_statement_sha256=H(s1), statement_changed=ws(orig[o]) != ws(s1),
                                 migrated_code_sha256=hashlib.sha256(m['code'].encode()).hexdigest())) + '\n'); n += 1
print('rows', n, 'missing_original', len(mig) - len(orig))
