"""Mechanical 4.37 migration of released proofs that failed unchanged. No proof search, no new proof text:
only (a) whole-identifier renames from a fixed table of Mathlib renames whose targets are checked to exist in the
pinned environment, and (b) the big-operator binder notation change `∑ x in s, f` -> `∑ x ∈ s, f` (also ∏).
usage: repair.py ITEMS.jsonl TRACE_DIR OUT_ITEMS.jsonl [RENAMES.json]
Emits one migrated item per failed proof that changed, id '<orig>~<FM02_MSUFFIX, default m1>', migrated=True, migration_note.
TRACE_DIR may be a comma-separated list. FM02_EXCLUDE (comma-separated items files) skips proofs whose original id
already has a migrated item there (e.g. an earlier repair batch)."""
import sys, os, re, json, glob, hashlib, collections

ITEMS, TD, OUTP = sys.argv[1:4]
REN = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}
RENAMES_SHA = hashlib.sha256(open(sys.argv[4], 'rb').read()).hexdigest()[:12] if len(sys.argv) > 4 else 'none'
ID = r"[A-Za-z_\u0370-\u03ff\u2080-\u209c][A-Za-z0-9_'!?.\u0370-\u03ff\u2080-\u209c]*"
BIG = re.compile(r'([∑∏])\s+([^,∈\n]*?)\s+in\s+')
fails = {}
SUF = os.environ.get('FM02_MSUFFIX', 'm1')
for f in [g for d in TD.split(',') for g in glob.glob(d + '/items-*.jsonl')]:
    for l in open(f):
        r = json.loads(l)
        if not r['ok']:
            fails[r['id']] = r
EXCL = set()
for p in filter(None, os.environ.get('FM02_EXCLUDE', '').split(',')):
    for l in open(p):
        i = l.find('"id": "'); EXCL.add(l[i + 7:l.find('"', i + 7)].split('~')[0])
C = collections.Counter(); n = 0
with open(OUTP, 'w') as fo:
    for l in open(ITEMS):
        it = json.loads(l)
        if it['id'] not in fails:
            continue
        if it['id'] in EXCL:
            C['excluded_earlier_batch'] += 1; continue
        C['failed'] += 1
        code = it['code']; notes = []
        new = BIG.sub(lambda m: f'{m.group(1)} {m.group(2)} ∈ ', code)
        if new != code:
            notes.append('bigop_in_to_mem'); code = new
        used = set()
        def sub(m):
            t = m.group(0)
            if t in REN:
                used.add(t); return REN[t]
            return t
        new = re.sub(ID, sub, code)
        if new != code:
            notes += [f'rename:{k}->{REN[k]}' for k in sorted(used)]; code = new
        if not notes:
            C['unchanged_no_rule'] += 1; continue
        m = dict(it, id=it['id'] + '~' + SUF, code=code, migrated=True,
                 migration_note=';'.join(notes) + f';renames={RENAMES_SHA}' + ';orig_sha256=' + hashlib.sha256(it['code'].encode()).hexdigest())
        fo.write(json.dumps(m, ensure_ascii=False) + '\n'); n += 1
        for x in notes: C['rule_' + x.split(':')[0]] += 1
C['emitted'] = n
print(json.dumps(C, indent=1))
