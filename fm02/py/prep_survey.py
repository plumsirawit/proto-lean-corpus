"""Supply-survey pilots: items + overlap from the small samples written by survey_fetch.py (aggregates only).

usage: prep_survey.py SURVEY_DIR NPILOT
Per source (lwm, stp, leanabell): parse released proofs into full Lean files (code verbatim; maxHeartbeats 0 or > 400000 capped
to 400000 as for Numina), drop sorry/admit, dedupe by whitespace-normalized code, and key each proof by the provisional
cluster (alpha-normalized statement hash). Overlap against our released supply (Workbook, Numina, Goedel-V2 SFT, Nemotron
candidate clusters) and the searched pool (unproved Workbook + Goedel-Pset). Writes SURVEY_DIR/<src>/items.jsonl (all
distinct proofs), chunks/chunk-00000.jsonl (NPILOT proofs in code-hash order) and survey_stats.json.
Flags per item: padded (a `<;>` line repeated >= 3 times), novel (cluster in neither set), in_pool, native_decide, tag."""
import sys, os, re, json, collections, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of, norm_statement, digitmask, h
D, NP = sys.argv[1], int(sys.argv[2])
R = os.environ['R']; W = R + '/work'
ws = lambda s: re.sub(r'\s+', ' ', s or '').strip()
HB = re.compile(r'set_option\s+maxHeartbeats\s+(\d+)')
cap = lambda c: HB.sub(lambda m: 'set_option maxHeartbeats ' + ('400000' if int(m.group(1)) == 0 or int(m.group(1)) > 400000 else m.group(1)), c)
HDR = 'import Mathlib\nimport Aesop\nset_option maxHeartbeats 400000\nopen BigOperators Real Nat Topology Rat\n\n'
NAME = re.compile(r'(?m)^\s*(?:theorem|lemma)\s+(\S+)')

def keys(paths):
    S = set()
    for p in paths:
        for l in open(p):
            i = l.find('"norm_statement_sha256": "')
            if i >= 0: S.add(l[i + 26:i + 90])
    return S
REL = keys([f'{W}/wb/items.jsonl', f'{W}/numina/items.jsonl', f'{W}/goedel-v2/items.jsonl', f'{W}/nemotron/items.jsonl'])
POOL = keys([f'{W}/search/pool.jsonl'])
meta = json.load(open(f'{D}/fetch_meta.json'))

def rows(name):
    for l in open(f'{D}/{name}.sample.jsonl'):
        r = json.loads(l)
        if name == 'leanabell':
            p = r['prompt']; i = p.find('```lean4\n')
            if i < 0: yield None, r, 'no_block'; continue
            out = re.sub(r'`{3}\s*$', '', (r.get('output') or '').rstrip())
            yield p[i + 9:] + out, r, None
        elif name == 'stp':
            p = r['prompt']; i = p.find('```lean4\n')
            if i < 0: yield None, r, 'no_block'; continue
            yield p[i + 9:] + r['target'], r, ('mathlib_tag' if 'mathlib' in (r.get('tag') or '').lower() else None)
        else:
            if not r.get('valid'): yield None, r, 'not_valid'; continue
            c = r.get('lean_code') or ''
            yield (c if re.search(r'(?m)^\s*import\s', c) else HDR + c), r, None

res = {}
for name in ('lwm', 'stp', 'leanabell'):
    C = collections.Counter(); seen = set(); items = []; clusters = set()
    od = f'{D}/{name}'; os.makedirs(f'{od}/chunks', exist_ok=True)
    for code, r, skip in rows(name):
        C['rows'] += 1
        if name == 'lwm':
            C['target_kind_' + str(r.get('target_kind'))] += 1; C['proof_repair_' + str(r.get('proof_repair'))] += 1; C['data_source_' + str(r.get('data_source'))] += 1
        if name == 'stp': C['tag_' + str(r.get('tag'))] += 1
        if skip: C['skip_' + skip] += 1; continue
        if re.search(r'\bsorry\b|\badmit\b', code): C['skip_sorry'] += 1; continue
        code = cap(code)
        m = NAME.search(code)
        st = statement_of(code, m.group(1)) if m else None
        if not st: C['skip_no_statement'] += 1; continue
        k = h(ws(code))
        if k in seen: C['dup_code'] += 1; continue
        seen.add(k)
        ns = norm_statement(st); key = h(ns); clusters.add(key)
        pad = any(v >= 3 for v in collections.Counter(l.strip() for l in code.split('\n') if l.strip().startswith('<;>')).values())
        it = dict(id=f'survey-{name}:{len(items)}', source=f'survey-{name}', source_revision=f"hf:{meta[name]['repo']}@{meta[name]['revision']}",
                  source_licence=meta[name]['licence'], theorem=m.group(1), code=code, parent_id='stmt:' + key[:16],
                  family_id='dm:' + h(digitmask(ns))[:16], family_method='digitmask_normalized_statement', norm_statement_sha256=key,
                  statement_match=True, subject=str(r.get('tag') or r.get('data_source') or ''), padded=pad, novel=key not in REL and key not in POOL,
                  in_pool=key in POOL, in_released=key in REL, native_decide='native_decide' in code, _k=k)
        items.append(it)
    C['distinct_proofs'] = len(items); C['distinct_clusters'] = len(clusters)
    C['clusters_in_released'] = len(clusters & REL); C['clusters_in_pool'] = len(clusters & POOL)
    C['clusters_novel'] = len(clusters - REL - POOL)
    for f in ('padded', 'native_decide', 'novel', 'in_pool', 'in_released'):
        C['proofs_' + f] = sum(it[f] for it in items)
    with open(f'{od}/items.jsonl', 'w') as fo:
        for it in items: fo.write(json.dumps({k: v for k, v in it.items() if k != '_k'}, ensure_ascii=False) + '\n')
    pil = sorted(items, key=lambda it: it['_k'])[:NP]
    with open(f'{od}/chunks/chunk-00000.jsonl', 'w') as fo:
        for it in pil: fo.write(json.dumps({k: v for k, v in it.items() if k != '_k'}, ensure_ascii=False) + '\n')
    open(f'{od}/chunks/N', 'w').write('1\n')
    C['pilot'] = len(pil); res[name] = dict(C); print(name, json.dumps(C), flush=True)
res['released_clusters'] = len(REL); res['pool_clusters'] = len(POOL)
json.dump(res, open(f'{D}/survey_stats.json', 'w'), indent=1)
