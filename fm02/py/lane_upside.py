"""v0.6.1 survey: text-only upside of the STP and LWM rows the Round-2 lanes dropped (aggregates only; no Lean run).

usage: lane_upside.py OUT.json
STP_Lean_0320 (same filters as prep_lanes.py up to the cluster rules): (a) variants beyond the 2 shortest per cluster on
non-released clusters; (b) proofs on clusters already in our released supply. LWM: proof_repair=true rows from the
rights-cleared data sources (Goedel-Pset-v1, EPFL solved set), same validity/standalone/statement-fidelity rules.
Novelty proxy: proof lines (from the theorem line on, whitespace-collapsed, comments/blank dropped) not already present in the
verified proofs of the same cluster (kept lane proofs or released supply), counted incrementally in shortest-first order.
Novel-line chars bound unique supervised chars from below (an identical tactic in a new state is still a unique row);
whole-proof chars bound them from above. Both are converted to supervised chars with the ratio measured on verified kept
lane proofs (sup chars per proof / proof-line chars per proof) and scaled by the measured lane pass rate."""
import sys, os, re, json, glob, collections
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of, norm_statement, h
OUT = sys.argv[1]; R = os.environ['R']; W = R + '/work'
ws = lambda s: re.sub(r'\s+', ' ', s or '').strip()
NAME = re.compile(r'(?m)^\s*(?:theorem|lemma)\s+(\S+)')
BLOCK = re.compile(r'```lean4?\s*\n(.*?)```', re.S)
LWM_OK = {'Goedel-LM/Goedel-Pset-v1', 'formalmathatepfl/solved_problems_finetuning_iter1'}
CMT = re.compile(r'/-.*?-/', re.S)

def lines(code):
    m = NAME.search(code)
    body = CMT.sub('', code[m.start():] if m else code)
    out = []
    for x in body.split('\n'):
        x = ws(x.split('--')[0])
        if x: out.append((hash(x), len(x)))
    return out

def ok_ids(d):
    S = set()
    for f in glob.glob(d + '/items-*.jsonl'):
        for l in open(f):
            if '"ok": true' in l[:200]:
                i = l.find('"id": "'); S.add(l[i + 7:l.find('"', i + 7)])
    return S

def keys_of(path):
    S = set()
    for l in open(path):
        i = l.find('"norm_statement_sha256": "')
        if i >= 0: S.add(l[i + 26:i + 90])
    return S

def calib(items, tdir, sup_per_proof):
    ok = ok_ids(tdir); n = c = 0
    for l in open(items):
        it = json.loads(l)
        if it['id'] in ok: n += 1; c += sum(b for _, b in lines(it['code']))
    return dict(verified=n, line_chars_per_verified=round(c / max(1, n), 1), sup_per_verified=sup_per_proof,
                sup_per_line_char=round(sup_per_proof / max(1e-9, c / max(1, n)), 4))

REL_ITEMS = [W + '/wb/items.jsonl', W + '/numina/items.jsonl', W + '/goedel-v2/items.jsonl', W + '/nemotron/items.jsonl']
REL = set()
for p in REL_ITEMS: REL |= keys_of(p)
POOL = keys_of(W + '/search/pool.jsonl')
STPK = keys_of(W + '/lanes/stp/items.jsonl'); LWMK = keys_of(W + '/lanes/lwm/items.jsonl')
out = dict(released_clusters=len(REL), pool_clusters=len(POOL))

# ---------- STP ----------
src = R + '/src/stp-0320'; byk = collections.defaultdict(list); seen = set(); C = collections.Counter()
for f in sorted(glob.glob(src + '/data/train-*.parquet')):
    for b in pq.ParquetFile(f).iter_batches(batch_size=20000, columns=['prompt', 'target', 'tag']):
        for r in b.to_pylist():
            p = r['prompt']; i = p.find('```lean4\n'); tag = (r.get('tag') or '').lower()
            if 'mathlib' in tag or ('statement' not in tag and 'conjecture' not in tag) or i < 0: continue
            code = p[i + 9:] + r['target']
            if re.search(r'\bsorry\b|\badmit\b', code): continue
            m = NAME.search(code); ref = NAME.search(p[i + 9:])
            if not m or not ref: continue
            st = statement_of(code, m.group(1)); rs = statement_of(p[i + 9:], ref.group(1))
            if not st or not rs or ws(st) != ws(rs): continue
            k = h(ws(code))
            if k in seen: continue
            seen.add(k); key = h(norm_statement(st))
            byk[key].append((len(code), lines(code)))
C['clusters'] = len(byk); C['proofs'] = sum(len(v) for v in byk.values())
# released verified lines for clusters STP shares with the released supply
need = {k for k in byk if k in REL}
relok = set()
for d in [W + '/wb/trace-v11', W + '/wb/trace-m2', W + '/numina/trace-v11', W + '/numina/trace-cap', W + '/numina/trace-m1',
          W + '/goedel-v2/trace-v3', W + '/goedel-v2/trace-v3-m1-b1', W + '/goedel-v2/trace-v3-m1-b2',
          W + '/nemotron/trace-v3', W + '/nemotron/trace-v3-m1', W + '/nemotron/trace-p2']:
    relok |= ok_ids(d)
rel_lines = collections.defaultdict(set); rel_proofs = collections.Counter()
for p in REL_ITEMS + [W + '/wb/items_m2.jsonl', W + '/numina-cap/items.jsonl', W + '/numina/items_m1.jsonl', W + '/goedel-v2/items_m1_b1.jsonl',
                      W + '/goedel-v2/items_m1_b2.jsonl', W + '/nemotron/items_m1.jsonl', W + '/nemotron/items_p2.jsonl']:
    if not os.path.exists(p): continue
    for l in open(p):
        i = l.find('"norm_statement_sha256": "'); k = l[i + 26:i + 90] if i >= 0 else None
        if k not in need: continue
        j = l.find('"id": "'); pid = l[j + 7:l.find('"', j + 7)]
        if pid not in relok: continue
        it = json.loads(l); rel_proofs[k] += 1; rel_lines[k].update(x for x, _ in lines(it['code']))
A = collections.Counter(); B = collections.Counter()
for k, L in byk.items():
    L.sort(key=lambda x: x[0])
    if k in REL:
        have = set(rel_lines.get(k, ())); B['proofs'] += len(L); B['clusters'] += 1
        B['clusters_without_verified_released_proof'] += not rel_proofs.get(k)
        B['released_verified_proofs_on_these_clusters'] += rel_proofs.get(k, 0)
        for _, ln in L:
            B['all_line_chars'] += sum(b for _, b in ln); nv = [(x, b) for x, b in ln if x not in have]
            B['novel_line_chars'] += sum(b for _, b in nv); B['proofs_with_no_novel_line'] += not nv; have.update(x for x, _ in ln)
    else:
        have = set()
        for _, ln in L[:2]: have.update(x for x, _ in ln)
        for _, ln in L[2:]:
            A['proofs'] += 1; A['all_line_chars'] += sum(b for _, b in ln); nv = [(x, b) for x, b in ln if x not in have]
            A['novel_line_chars'] += sum(b for _, b in nv); A['proofs_with_no_novel_line'] += not nv; have.update(x for x, _ in ln)
        A['clusters_with_extras'] += len(L) > 2
cal = calib(W + '/lanes/stp/items.jsonl', W + '/lanes/stp/trace', 317); pr = 354219 / 713488
for X in (A, B):
    X['est_sup_lower'] = round(X['novel_line_chars'] * cal['sup_per_line_char'] * pr)
    X['est_sup_upper'] = round(X['all_line_chars'] * cal['sup_per_line_char'] * pr)
out['stp'] = dict(prep=dict(C), extras_on_lane_clusters=dict(A), on_released_clusters=dict(B), calibration=cal, lane_pass_rate=round(pr, 4))
print('stp', json.dumps(out['stp']), flush=True)
del byk, rel_lines

# ---------- LWM proof_repair ----------
src = R + '/src/lwm-sft'; C = collections.Counter(); byk = collections.defaultdict(list); seen = set()
lane_lines = collections.defaultdict(set)
lok = ok_ids(W + '/lanes/lwm/trace')
for l in open(W + '/lanes/lwm/items.jsonl'):
    it = json.loads(l)
    if it['id'] in lok: lane_lines[it['norm_statement_sha256']].update(x for x, _ in lines(it['code']))
    seen.add(h(ws(it['code'])))
cols = ['data_source', 'source_question', 'valid', 'proof_repair', 'lean_code']
for f in sorted(glob.glob(src + '/data/train-*.parquet')):
    for b in pq.ParquetFile(f).iter_batches(batch_size=20000, columns=cols):
        for r in b.to_pylist():
            if not r.get('proof_repair'): continue
            C['rows'] += 1; ds = r['data_source']; C['src_' + str(ds)] += 1
            if ds not in LWM_OK: C['skip_source_rights'] += 1; continue
            if not r.get('valid'): C['skip_not_valid'] += 1; continue
            c = r.get('lean_code') or ''
            if not re.search(r'(?m)^\s*import\s', c): C['skip_not_standalone'] += 1; continue
            if re.search(r'\bsorry\b|\badmit\b', c): C['skip_sorry'] += 1; continue
            q = BLOCK.findall(r.get('source_question') or ''); m = NAME.search(c)
            ref = statement_of(q[0], m.group(1)) if q and m else None; st = statement_of(c, m.group(1)) if m else None
            if not ref or not st: C['skip_no_statement'] += 1; continue
            if ws(st) != ws(ref): C['skip_statement_fidelity'] += 1; continue
            k = h(ws(c))
            if k in seen: C['dup_code_incl_lane'] += 1; continue
            seen.add(k); key = h(norm_statement(st)); byk[key].append((len(c), lines(c)))
D = collections.Counter()
for k, L in byk.items():
    where = 'released' if k in REL else 'stp_lane' if k in STPK else 'lwm_lane' if k in LWMK else 'pool' if k in POOL else 'novel'
    D['clusters_' + where] += 1
    L.sort(key=lambda x: x[0]); have = set(lane_lines.get(k, ()))
    for _, ln in L:
        D['proofs_' + where] += 1; D['all_line_chars_' + where] += sum(b for _, b in ln)
        nv = [(x, b) for x, b in ln if x not in have]; D['novel_line_chars_' + where] += sum(b for _, b in nv); have.update(x for x, _ in ln)
cal = calib(W + '/lanes/lwm/items.jsonl', W + '/lanes/lwm/trace', 153); pr = 634412 / 687904
est = {}
for w in ('released', 'stp_lane', 'lwm_lane', 'pool', 'novel'):
    est[w] = dict(lower=round(D['novel_line_chars_' + w] * cal['sup_per_line_char'] * pr), upper=round(D['all_line_chars_' + w] * cal['sup_per_line_char'] * pr))
out['lwm_proof_repair'] = dict(filter=dict(C), by_cluster=dict(D), est_sup=est, calibration=cal, lane_pass_rate=round(pr, 4))
print('lwm', json.dumps(out['lwm_proof_repair']), flush=True)
json.dump(out, open(OUT, 'w'), indent=1)
