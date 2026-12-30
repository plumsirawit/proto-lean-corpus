"""Contamination screen of candidate parents against miniF2F Valid/Test and PutnamBench.

usage: screen.py PANELS_DIR PARENTS.jsonl OUT_DIR
Methods (a parent is removed if any fires; counts reported per panel and method, aggregates only):
  exact      normalized statement equal (alpha-renamed binders, whitespace, theorem name stripped)
  template   digit-masked normalized statement equal
  minhash    char-5-gram MinHash Jaccard estimate >= 0.8 (LSH 32x4 candidate generation, then full estimate)
The dev panel (710 Mathlib keys) is in Science/FormalMath custody and is screened by FormalMath.
Writes OUT_DIR/screen_private.jsonl (parent_id -> hits; stays on scratch) and OUT_DIR/screen.json (aggregates).
"""
import sys, os, json, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of, norm_statement, digitmask, h, minhash, jaccard_est

PD, PAR, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
panel = []
for split in ('Valid', 'Test'):
    for f in sorted(glob.glob(f'{PD}/miniF2F-lean4/MiniF2F/{split}/*.lean')):
        s = statement_of(open(f).read(), os.path.basename(f)[:-5])
        if s: panel.append((f'minif2f_{split.lower()}', os.path.basename(f)[:-5], s))
for f in sorted(glob.glob(f'{PD}/PutnamBench/lean4/src/*.lean')):
    s = statement_of(open(f).read(), os.path.basename(f)[:-5])
    if s: panel.append(('putnambench', os.path.basename(f)[:-5], s))
P = []
for p, name, s in panel:
    ns = norm_statement(s)
    P.append(dict(panel=p, name=name, ex=h(ns), tm=h(digitmask(ns)), mh=minhash(ns)))
ex = collections.defaultdict(list); tm = collections.defaultdict(list); bands = collections.defaultdict(list)
for i, q in enumerate(P):
    ex[q['ex']].append(i); tm[q['tm']].append(i)
    for b in range(32):
        bands[(b, tuple(q['mh'][4*b:4*b+4]))].append(i)
C = collections.Counter(); C['panel_' + 'size'] = len(P)
for q in P: C['panel_' + q['panel']] += 1
removed = set()
with open(f'{OUT}/screen_private.jsonl', 'w') as fo:
    for line in open(PAR):
        r = json.loads(line); C['parents'] += 1
        ns = r['norm']; hits = []
        for i in ex.get(h(ns), []): hits.append(('exact', i))
        for i in tm.get(h(digitmask(ns)), []): hits.append(('template', i))
        m = minhash(ns); cand = set()
        for b in range(32):
            cand.update(bands.get((b, tuple(m[4*b:4*b+4])), []))
        for i in cand:
            j = jaccard_est(m, P[i]['mh'])
            if j >= 0.8: hits.append(('minhash', i))
        if hits:
            removed.add(r['parent_id']); C['removed'] += 1
            meths = {mm for mm, _ in hits}; pans = {P[i]['panel'] for _, i in hits}
            for mm in meths: C['removed_by_' + mm] += 1
            for pp in pans: C['removed_vs_' + pp] += 1
            fo.write(json.dumps(dict(parent_id=r['parent_id'], hits=sorted({(mm, P[i]['panel'], P[i]['name']) for mm, i in hits}))) + '\n')
json.dump(dict(C), open(f'{OUT}/screen.json', 'w'), indent=1)
print(json.dumps(dict(C), indent=1))
