"""Statement-lineage parents for a prepared source (fix for same-name `wb:<name>` collisions in Goedel-V2 SFT prep).

usage: rebind_parents.py ITEMS.jsonl OUT_PARENTS.jsonl OUT_STATS.json
One parent per original alpha-normalized statement: parent_id = 'stmt:' + first 16 hex of the item's norm_statement_sha256
(the hash of the proof's own original statement; migrated items inherit it from their original). statement = the first
proof's own statement text (all members share the normalized statement); wb_names = the Lean Workbook-style theorem names
seen under it (formerly the 'wb:<name>' parent ids). Checks: recomputed hash == item hash; no 16-hex prefix collisions."""
import sys, os, re, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of, norm_statement, digitmask, h
ITEMS, OUT, ST = sys.argv[1:4]
P = {}; C = collections.Counter(); wbn = collections.defaultdict(set)
for l in open(ITEMS):
    it = json.loads(l); key = it['norm_statement_sha256']; C['items'] += 1
    if it.get('parent_id', '').startswith('wb:'): wbn[key].add(it['parent_id'][3:])
    if key in P: continue
    st = statement_of(it['code'], it['theorem']) or ''; ns = norm_statement(st)
    C['hash_recomputed_equal'] += h(ns) == key
    P[key] = dict(parent_id='stmt:' + key[:16], theorem=it['theorem'], statement=st, norm=ns, norm_sha256=key,
                  family_id='dm:' + h(digitmask(ns))[:16], lineage='statement')
pref = collections.Counter(k[:16] for k in P)
C['parents'] = len(P); C['prefix_collisions'] = sum(v > 1 for v in pref.values())
C['parents_with_wb_names'] = sum(1 for k in P if wbn.get(k))
with open(OUT, 'w') as f:
    for k, p in P.items():
        p['wb_names'] = sorted(wbn.get(k, ())); f.write(json.dumps(p, ensure_ascii=False) + '\n')
json.dump(dict(C), open(ST, 'w'), indent=1); print(json.dumps(C, indent=1))
