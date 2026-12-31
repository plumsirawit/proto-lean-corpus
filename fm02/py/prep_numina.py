"""Source 3: NuminaMath-LEAN (Apache-2.0), project-numina/NuminaMath-LEAN @ 51fa67f1.
Items: human `formal_ground_truth` with ground_truth_type == 'complete', and released Kimina `formal_proof`
(non-empty). Both are re-verified on 4.37; nothing is written by us. Parent = problem uuid."""
import sys, os, json, re, collections
import pyarrow.parquet as pq

HB = re.compile(r'set_option\s+maxHeartbeats\s+(\d+)')


def cap(code):
    n = [0]
    def f(m):
        v = int(m.group(1))
        if v == 0 or v > 400000:
            n[0] += 1; return 'set_option maxHeartbeats 400000'
        return m.group(0)
    return HB.sub(f, code), n[0] > 0
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of, norm_statement, digitmask, h

S, OUT = sys.argv[1], sys.argv[2]
REV = 'hf:project-numina/NuminaMath-LEAN@51fa67f1f647ae1ecd81eef9f19306aa8a7b3a94'
T = pq.read_table(f'{S}/numina-lean/train.parquet').to_pylist()
C = collections.Counter(); items = []; parents = {}; seen = set()
for r in T:
    C['problems'] += 1
    fs = r.get('formal_statement') or ''
    m = re.search(r'(?m)^\s*(?:theorem|lemma)\s+(\S+)', fs)
    name = m.group(1) if m else None
    cands = []
    if r.get('ground_truth_type') == 'complete' and (r.get('formal_ground_truth') or '').strip():
        cands.append(('human', r['formal_ground_truth']))
    if (r.get('formal_proof') or '').strip():
        cands.append(('kimina', r['formal_proof']))
    C['gt_' + str(r.get('ground_truth_type'))] += 1
    if not cands:
        C['no_proof'] += 1; continue
    s = statement_of(fs, name) or ''
    ns = norm_statement(s)
    pid = 'numina:' + r['uuid']
    parents[pid] = dict(parent_id=pid, theorem=name, statement=s, norm=ns, norm_sha256=h(ns),
                        family_id='dm:' + h(digitmask(ns))[:16], problem_type=r.get('problem_type'),
                        question_type=r.get('question_type'), source=r.get('source'), exam=r.get('exam'),
                        author=r.get('author'))
    for kind, code in cands:
        key = h(re.sub(r'\s+', ' ', code))
        if key in seen:
            C['dup_code'] += 1; continue
        seen.add(key)
        if 'sorry' in code:
            C['has_sorry_' + kind] += 1; continue
        mm = re.findall(r'(?m)^\s*(?:theorem|lemma)\s+(\S+)', code)
        thm = name if name in mm else (mm[-1] if mm else name)
        qs = statement_of(code, name) if name in mm else None
        match = qs is not None and re.sub(r'\s+', ' ', qs).strip() == re.sub(r'\s+', ' ', s).strip()
        C[f'statement_match_{kind}_{match}'] += 1
        code, capped = cap(code); C['heartbeats_capped'] += capped
        items.append(dict(id=f'numina-{kind}:{len(items)}', source=f'numina-lean-{kind}', source_revision=REV,
                          source_licence='Apache-2.0', theorem=thm, code=code, parent_id=pid,
                          family_id=parents[pid]['family_id'], family_method='digitmask_normalized_statement',
                          norm_statement_sha256=h(ns), subject=r.get('problem_type'),
                          statement_match=match))
        C['items_' + kind] += 1
with open(f'{OUT}/items.jsonl', 'w') as f:
    for it in items: f.write(json.dumps(it, ensure_ascii=False) + '\n')
with open(f'{OUT}/parents.jsonl', 'w') as f:
    for p in parents.values(): f.write(json.dumps(p, ensure_ascii=False) + '\n')
C['parents'] = len(parents); C['families'] = len({p['family_id'] for p in parents.values()})
C.update({'subject_' + str(k): v for k, v in collections.Counter(p['problem_type'] for p in parents.values()).items()})
print(json.dumps(C, indent=1))
