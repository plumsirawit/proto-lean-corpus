"""Nemotron-Math-Proofs-v1 (nvidia, @3b328da0; dataset CC-BY-SA-4.0, per-row `license` field kept).
Streams data/lean.jsonl. For each row with a proof: the final lean4 block of the last assistant message. Kept if it has
no sorry/admit, restates the theorem statement (whitespace-normalized) and keeps every prompt definition verbatim.
At most 2 proofs per statement (uuid), preferring those without native_decide, then shorter. maxHeartbeats capped.
Flags for the vacuity screen: n_local_defs, placeholder_def (a prompt def whose body is `True`/`False`).
usage: prep_nemotron.py LEAN_JSONL OUTDIR"""
import sys, os, json, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of, norm_statement, digitmask, h

REV = 'hf:nvidia/Nemotron-Math-Proofs-v1@3b328da00f8d4884d350fb13ef55750426e990d1'
BLOCK = re.compile(r'```lean4?\s*\n(.*?)```', re.S)
HB = re.compile(r'set_option\s+maxHeartbeats\s+(\d+)')
DEF = re.compile(r'(?ms)^(?:noncomputable\s+)?(?:def|abbrev|structure|inductive|class|instance)\b.*?(?=^\S|\Z)')
ws = lambda s: re.sub(r'\s+', ' ', s or '').strip()


def cap(code):
    return HB.sub(lambda m: 'set_option maxHeartbeats 400000' if int(m.group(1)) in (0,) or int(m.group(1)) > 400000 else m.group(0), code)


inp, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
C = collections.Counter(); cands = collections.defaultdict(list); parents = {}
for line in open(inp, encoding='utf-8'):
    C['rows'] += 1
    try:
        r = json.loads(line)
    except ValueError:
        C['bad_json'] += 1; continue
    C['lic_' + str(r.get('license'))] += 1
    fs = r.get('formal_statement') or ''
    m = re.search(r'(?m)^\s*(?:theorem|lemma)\s+(\S+)', fs)
    if not m:
        C['no_theorem'] += 1; continue
    name = m.group(1); uid = r['uuid']
    if uid not in parents:
        ps = statement_of(fs, name) or ''
        ns = norm_statement(ps)
        hdr = r.get('lean_header') or ''
        defs = [ws(d) for d in DEF.findall(fs.split(m.group(0).strip())[0])] if m.group(0).strip() in fs else []
        placeholder = any(re.search(r':=\s*(True|False)\s*$', d) for d in defs)
        parents[uid] = dict(parent_id='nem:' + uid, theorem=name, statement=ps, norm=ns, norm_sha256=h(ns),
                            family_id='dm:' + h(digitmask(ns))[:16], source=r.get('source'), licence=r.get('license'),
                            n_local_defs=len(defs), placeholder_def=placeholder, _defs=defs, _hdr=hdr)
    msgs = r.get('messages') or []
    asst = [x.get('content') or '' for x in msgs if x.get('role') == 'assistant']
    if not asst:
        C['no_proof'] += 1; continue
    ab = BLOCK.findall(asst[-1])
    if not ab:
        C['no_block'] += 1; continue
    proof = ab[-1]
    if re.search(r'\bsorry\b|\badmit\b', proof):
        C['skip_sorry'] += 1; continue
    P = parents[uid]
    qs = statement_of(proof, name)
    if qs is None or ws(qs) != ws(P['statement']):
        C['skip_statement_mismatch'] += 1; continue
    wp = ws(proof)
    if not all(d in wp for d in P['_defs']):
        C['skip_def_changed'] += 1; continue
    code = proof if re.search(r'(?m)^\s*import\s', proof) else P['_hdr'] + '\n' + proof
    cands[uid].append(cap(code))
    C['proof_candidates'] += 1
n = 0
with open(f'{OUT}/items.jsonl', 'w') as fo:
    for uid, L in cands.items():
        P = parents[uid]; seen = set(); keep = []
        for code in sorted(L, key=lambda c: ('native_decide' in c, len(c))):
            k = ws(code)
            if k in seen:
                C['dup_code'] += 1; continue
            seen.add(k); keep.append(code)
        C['dropped_over_2'] += max(0, len(keep) - 2)
        for j, code in enumerate(keep[:2]):
            fo.write(json.dumps(dict(id=f'nemotron:{n}', source='nemotron-math-proofs-v1', source_revision=REV,
                                     source_licence=P['licence'] or 'CC-BY-SA-4.0', theorem=P['theorem'], code=code,
                                     parent_id=P['parent_id'], family_id=P['family_id'], family_method='digitmask_normalized_statement',
                                     norm_statement_sha256=P['norm_sha256'], statement_match=True, subject=P['source'],
                                     selection_rank=j, placeholder_def=P['placeholder_def'], n_local_defs=P['n_local_defs']),
                                ensure_ascii=False) + '\n')
            n += 1
C['items'] = n; C['parents_with_proof'] = len(cands); C['parents'] = len(parents)
with open(f'{OUT}/parents.jsonl', 'w') as f:
    for P in parents.values():
        if P['parent_id'][4:] in cands or True:
            f.write(json.dumps({k: v for k, v in P.items() if not k.startswith('_')}, ensure_ascii=False) + '\n')
C['placeholder_parents'] = sum(P['placeholder_def'] for P in parents.values())
C['parents_with_local_defs'] = sum(P['n_local_defs'] > 0 for P in parents.values())
print(json.dumps(C, indent=1))
