"""Deterministic-migration equivalence check for mechanically repaired proofs (for FormalMath-01 lineage review).

usage: migrate_check.py OUT_DIR ITEMS.jsonl RENAMES.json PARENTS.jsonl MIGRATED_ITEMS[:...] TRACE_DIRS[:...]
The transform is exactly fm02/py/repair.py: (a) big-operator binder notation `([∑∏])\\s+([^,∈\\n]*?)\\s+in\\s+` -> `\\1 \\2 ∈ `
(Mathlib's `∑ x ∈ s` notation), then (b) whole-identifier renames from the verified rename table. Both apply to the whole file,
statement header included. For every migrated item: re-apply the transform to the original code and require byte equality with
the migrated code (reproducible); compare the main theorem's statement before/after (statement_changed, and which rules hit it);
require transform(parent statement) == migrated statement up to whitespace (statement_equivalent), and
transform(own original statement) == migrated statement (self_equivalent); flag parent_statement_equals_original.
FM02_UNMIGRATED_TRACE=<dir> also counts parent-binding agreement for un-migrated verified proofs (aggregates). Writes OUT_DIR/summary.json
(aggregates) and OUT_DIR/migrated_lineage_private.jsonl (per proof id; stays on scratch / Drive, never in git)."""
import sys, os, re, json, glob, hashlib, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of
OUT, ITEMS, RENF, PAR, MIG, TDS = sys.argv[1:7]; os.makedirs(OUT, exist_ok=True)
REN = json.load(open(RENF)); RSHA = hashlib.sha256(open(RENF, 'rb').read()).hexdigest()[:12]
ID = r"[A-Za-z_\u0370-\u03ff\u2080-\u209c][A-Za-z0-9_'!?.\u0370-\u03ff\u2080-\u209c]*"
BIG = re.compile(r'([∑∏])\s+([^,∈\n]*?)\s+in\s+')
ws = lambda s: re.sub(r'\s+', ' ', s or '').strip()
def migrate(code):
    rules = []
    new = BIG.sub(lambda m: f'{m.group(1)} {m.group(2)} ∈ ', code)
    if new != code: rules.append('bigop_in_to_mem'); code = new
    used = set()
    def sub(m):
        t = m.group(0)
        if t in REN: used.add(t); return REN[t]
        return t
    new = re.sub(ID, sub, code)
    if new != code: rules += [f'rename:{k}->{REN[k]}' for k in sorted(used)]; code = new
    return code, rules
mig = {}
for p in MIG.split(':'):
    for l in open(p):
        r = json.loads(l); mig[r['id'].split('~')[0]] = r
ok = {}
for d in TDS.split(':'):
    for f in glob.glob(d + '/items-*.jsonl'):
        for l in open(f):
            r = json.loads(l); ok[r['id']] = bool(r.get('ok'))
pst = {}
for l in open(PAR):
    p = json.loads(l); pst[p['parent_id']] = p.get('statement')
C = collections.Counter(); C['renames_sha12'] = RSHA
fo = open(f'{OUT}/migrated_lineage_private.jsonl', 'w')
for l in open(ITEMS):
    i = l.find('"id": "'); oid = l[i + 7:l.find('"', i + 7)]
    if oid not in mig: continue
    it = json.loads(l); m = mig[oid]; name = it['theorem']
    code2, rules = migrate(it['code'])
    reproducible = code2 == m['code'] and hashlib.sha256(it['code'].encode()).hexdigest() in (m.get('migration_note') or '')
    s0, s1 = statement_of(it['code'], name) or '', statement_of(m['code'], name) or ''
    changed = ws(s0) != ws(s1)
    st_rules = [r for r in migrate(s0)[1]]
    equiv = ws(migrate(pst.get(it['parent_id']) or s0)[0]) == ws(s1)
    self_equiv = ws(migrate(s0)[0]) == ws(s1)
    par_eq = ws(pst.get(it['parent_id']) or '') == ws(s0)
    v = ok.get(m['id'])
    C['migrated'] += 1; C['reproducible'] += reproducible; C['statement_changed'] += changed; C['statement_equivalent'] += equiv
    C['parent_statement_equals_original'] += par_eq; C['self_equivalent'] += self_equiv
    if v:
        C['verified'] += 1; C['verified_statement_changed'] += changed; C['verified_statement_equivalent'] += equiv
        C['verified_reproducible'] += reproducible; C['verified_self_equivalent'] += self_equiv; C['verified_parent_statement_equals_original'] += par_eq
        for r in st_rules: C['verified_statement_rule_' + r.split(':')[0]] += 1
    fo.write(json.dumps(dict(proof_id=m['id'], original_id=oid, parent_id=it['parent_id'], verified=v, reproducible=reproducible,
                             statement_changed=changed, statement_rules=st_rules, statement_equivalent=equiv, self_equivalent=self_equiv,
                             parent_statement_equals_original=par_eq, migrated_code_sha256=hashlib.sha256(m['code'].encode()).hexdigest(),
                             migrated_statement_sha256=hashlib.sha256(ws(s1).encode()).hexdigest()), ensure_ascii=False) + '\n')
C['missing_original'] = len(mig) - C['migrated']
# un-migrated verified proofs of the same package: does the bound parent's statement equal the proof's own statement?
U = os.environ.get('FM02_UNMIGRATED_TRACE')
if U:
    okU = set()
    for f in glob.glob(U + '/items-*.jsonl'):
        for l in open(f):
            r = json.loads(l)
            if r.get('ok'): okU.add(r['id'])
    for l in open(ITEMS):
        i = l.find('"id": "'); oid = l[i + 7:l.find('"', i + 7)]
        if oid not in okU: continue
        it = json.loads(l); s0 = statement_of(it['code'], it['theorem']) or ''
        C['unmigrated_verified'] += 1
        C['unmigrated_verified_parent_statement_equals_own'] += ws(pst.get(it['parent_id']) or '') == ws(s0)
        C['unmigrated_verified_parent_wb_named'] += it['parent_id'].startswith('wb:')
json.dump(dict(C), open(f'{OUT}/summary.json', 'w'), indent=1); print(json.dumps(C, indent=1))
