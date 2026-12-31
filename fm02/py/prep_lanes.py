"""Approved permissive lanes (Apex Round-2 review, relayed by Cobra 31 Dec): STP_Lean_0320 and filtered lean-world-model-sft.

usage: prep_lanes.py stp|lwm SRC_DIR OUTDIR
stp: tags 'statement'/'conjecture' only (mathlib-tagged rows excluded: leakage); code = prompt Lean block + target, verbatim.
     Licence MIT; statement-tag rows (Lean Workbook statements) also carry the Apache-2.0 notice. iteration and tag kept.
lwm: train split only; data_source Goedel-Pset-v1 (MIT) or formalmathatepfl/solved_problems_finetuning_iter1; valid=true,
     proof_repair=false, standalone lean_code. APRIL, other/unknown, Goedel SFT v2 and Numina rows are excluded.
     Exact statement fidelity: the theorem's statement in lean_code must equal (whitespace-normalized) the one in source_question.
Both: maxHeartbeats 0 or > 400000 capped to 400000; sorry/admit dropped; native_decide left to the driver prefilter;
dedupe by whitespace-normalized code; proofs whose provisional cluster is in our released supply (Workbook, Numina, Goedel-V2
SFT, Nemotron) are dropped; lwm also drops clusters already in stp's items (written first). At most the 2 shortest proofs per
cluster are kept. Text-level vacuity flags per item (vacuity_flags): concl_true (conclusion is literally True),
hyp_false (a hypothesis of type False), binder_default_by (a binder default `:= by`, the malformed-statement pattern).
Writes OUTDIR/items.jsonl, parents.jsonl, prep_stats.json."""
import sys, os, re, json, glob, collections
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of, norm_statement, digitmask, h
LANE, SRC, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
W = os.environ['R'] + '/work'
ws = lambda s: re.sub(r'\s+', ' ', s or '').strip()
HB = re.compile(r'set_option\s+maxHeartbeats\s+(\d+)')
cap = lambda c: HB.sub(lambda m: 'set_option maxHeartbeats ' + ('400000' if int(m.group(1)) == 0 or int(m.group(1)) > 400000 else m.group(1)), c)
NAME = re.compile(r'(?m)^\s*(?:theorem|lemma)\s+(\S+)')
BLOCK = re.compile(r'```lean4?\s*\n(.*?)```', re.S)
STP = ('kfdong/STP_Lean_0320', '8759699c72a373a49497cde1341a4a94c3845b2f')
LWM = ('EPFL-LARA/lean-world-model-sft', '33d697554323d408a59eeb98010105bb69064022')
LWM_OK = {'Goedel-LM/Goedel-Pset-v1': 'MIT (Goedel-Pset-v1)', 'formalmathatepfl/solved_problems_finetuning_iter1': 'Apache-2.0 (EPFL solved set)'}

def keys(paths):
    S = set()
    for p in paths:
        if not os.path.exists(p): continue
        for l in open(p):
            i = l.find('"norm_statement_sha256": "')
            if i >= 0: S.add(l[i + 26:i + 90])
    return S
REL = keys([f'{W}/wb/items.jsonl', f'{W}/numina/items.jsonl', f'{W}/goedel-v2/items.jsonl', f'{W}/nemotron/items.jsonl'])
PEND = keys([f'{W}/lanes/stp/items.jsonl']) if LANE == 'lwm' else set()
POOL = keys([f'{W}/search/pool.jsonl'])

def vac(st):
    f = []
    body = re.sub(r'^\s*(?:theorem|lemma)\s+\S+', '', st)
    d, last = 0, -1
    for i, c in enumerate(body):
        if c in '([{⟨⦃': d += 1
        elif c in ')]}⟩⦄': d -= 1
        elif c == ':' and d == 0 and not body.startswith(':=', i): last = i
    if last >= 0 and ws(body[last + 1:]) == 'True': f.append('concl_true')
    if re.search(r'\(\s*[^():]+:\s*False\s*\)', body): f.append('hyp_false')
    if re.search(r'\([^()]*:[^()]*:=\s*by\b', body): f.append('binder_default_by')
    return f

def rows():
    if LANE == 'stp':
        for f in sorted(glob.glob(f'{SRC}/data/train-*.parquet')):
            for b in pq.ParquetFile(f).iter_batches(batch_size=20000, columns=['prompt', 'target', 'iteration', 'tag']):
                for r in b.to_pylist():
                    p = r['prompt']; i = p.find('```lean4\n')
                    tag = (r.get('tag') or '').lower()
                    if 'mathlib' in tag: yield None, None, r, 'mathlib_tag'; continue
                    if 'statement' not in tag and 'conjecture' not in tag: yield None, None, r, 'unknown_tag'; continue
                    if i < 0: yield None, None, r, 'no_block'; continue
                    code = p[i + 9:] + r['target']; m = NAME.search(p[i + 9:])
                    yield code, (statement_of(p[i + 9:], m.group(1)) if m else None), r, None
    else:
        cols = ['uuid', 'data_source', 'source_question', 'valid', 'target_kind', 'proof_repair', 'lean_code']
        for f in sorted(glob.glob(f'{SRC}/data/train-*.parquet')):
            for b in pq.ParquetFile(f).iter_batches(batch_size=20000, columns=cols):
                for r in b.to_pylist():
                    if r['data_source'] not in LWM_OK: yield None, None, r, 'source_excluded'; continue
                    if not r.get('valid'): yield None, None, r, 'not_valid'; continue
                    if r.get('proof_repair'): yield None, None, r, 'proof_repair'; continue
                    c = r.get('lean_code') or ''
                    if not re.search(r'(?m)^\s*import\s', c): yield None, None, r, 'not_standalone'; continue
                    q = BLOCK.findall(r.get('source_question') or ''); m = NAME.search(c)
                    ref = statement_of(q[0], m.group(1)) if q and m else None
                    yield c, ref, r, (None if ref else 'no_reference_statement')

C = collections.Counter(); seen = set(); best = collections.defaultdict(list); parents = {}
for code, ref, r, skip in rows():
    C['rows'] += 1
    if LANE == 'lwm': C['src_' + str(r.get('data_source'))] += 1
    if skip: C['skip_' + skip] += 1; continue
    if re.search(r'\bsorry\b|\badmit\b', code): C['skip_sorry'] += 1; continue
    code = cap(code); m = NAME.search(code)
    st = statement_of(code, m.group(1)) if m else None
    if not st or not ref: C['skip_no_statement'] += 1; continue
    if ws(st) != ws(ref): C['skip_statement_fidelity'] += 1; continue
    k = h(ws(code))
    if k in seen: C['dup_code'] += 1; continue
    seen.add(k)
    ns = norm_statement(st); key = h(ns)
    if key in REL: C['skip_cluster_in_released'] += 1; continue
    if key in PEND: C['skip_cluster_in_stp'] += 1; continue
    meta = dict(iteration=r.get('iteration'), tag=r.get('tag')) if LANE == 'stp' else dict(upstream_uuid=r.get('uuid'), data_source=r.get('data_source'), target_kind=r.get('target_kind'))
    best[key].append((len(code), k, code, m.group(1), meta))
    if key not in parents:
        parents[key] = dict(parent_id='stmt:' + key[:16], theorem=m.group(1), statement=st, norm=ns, norm_sha256=key,
                            family_id='dm:' + h(digitmask(ns))[:16], vacuity_flags=vac(st), in_pool=key in POOL)
n = 0
with open(f'{OUT}/items.jsonl', 'w') as fo:
    for key, L in best.items():
        L.sort(); P = parents[key]
        C['dropped_over_2'] += max(0, len(L) - 2)
        for j, (_, _, code, name, meta) in enumerate(L[:2]):
            if LANE == 'stp':
                rev, lic = f'hf:{STP[0]}@{STP[1]}', 'MIT' + ('; statement Apache-2.0 (Lean Workbook)' if 'statement' in (meta['tag'] or '') else '')
            else:
                rev, lic = f'hf:{LWM[0]}@{LWM[1]}', 'Apache-2.0 (dataset); statement ' + LWM_OK[meta['data_source']]
            fo.write(json.dumps(dict(id=f'{LANE}:{n}', source=f'{LANE}-lane', source_revision=rev, source_licence=lic, theorem=name, code=code,
                                     parent_id=P['parent_id'], family_id=P['family_id'], family_method='digitmask_normalized_statement',
                                     norm_statement_sha256=key, statement_match=True, subject=str(meta.get('tag') or meta.get('data_source')),
                                     selection_rank=j, vacuity_flags=P['vacuity_flags'], placeholder_def=bool(P['vacuity_flags']), n_local_defs=0,
                                     in_pool=P['in_pool'], **meta), ensure_ascii=False, default=str) + '\n')
            n += 1
            for f in P['vacuity_flags']: C['items_vac_' + f] += 1
with open(f'{OUT}/parents.jsonl', 'w') as f:
    for P in parents.values(): f.write(json.dumps(P, ensure_ascii=False) + '\n')
C['items'] = n; C['clusters'] = len(parents); C['clusters_in_pool'] = sum(P['in_pool'] for P in parents.values())
C['clusters_vacuity_flagged'] = sum(bool(P['vacuity_flags']) for P in parents.values())
json.dump(dict(C), open(f'{OUT}/prep_stats.json', 'w'), indent=1); print(json.dumps(C, indent=1))
