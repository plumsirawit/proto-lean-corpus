"""v0.6.1 Priority 2 lane (Apex approved; Plum-approved quality-first scope, relayed by Cobra 31 Dec):
(a) kfdong/STP_Lean@30a52fa0 and (b) recovery of STP_Lean_0320@8759699c proofs on released-supply clusters that have NO verified
proof in v0.6 (the 87,244 clusters of the 18:55 survey).

usage: prep_stp2.py OUTDIR
Same row rules as the Round-2 STP lane (prep_lanes.py stp): tags 'statement'/'conjecture' only (mathlib-tagged and unknown tags
dropped), code = prompt Lean block + target verbatim, sorry/admit dropped, maxHeartbeats 0 or > 400000 capped to 400000,
statement fidelity (theorem statement equals the prompt's), dedupe by whitespace-normalized code (also against both earlier
STP lane item sets). Cluster rules: drop every cluster with a verified proof in v0.6 (FM02 delivered packages' statements,
1,542,483 clusters); (a) also drops clusters of the released supply that do have a verified proof (same set); (b) keeps only
0320 proofs whose cluster is in the released supply's prepared items but has no verified proof. At most the 2 shortest proofs
per cluster across (a) and (b) together. Licence MIT; statement-tag rows also carry the Lean Workbook Apache-2.0 notice.
Writes OUTDIR/items.jsonl, parents.jsonl, prep_stats.json."""
import sys, os, re, json, glob, collections, signal, time
class _TO(Exception): pass
def _alarm(*a): raise _TO()
signal.signal(signal.SIGALRM, _alarm)
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of, norm_statement, digitmask, h
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); R = os.environ['R']; W = R + '/work'
ws = lambda s: re.sub(r'\s+', ' ', s or '').strip()
HB = re.compile(r'set_option\s+maxHeartbeats\s+(\d+)')
cap = lambda c: HB.sub(lambda m: 'set_option maxHeartbeats ' + ('400000' if int(m.group(1)) == 0 or int(m.group(1)) > 400000 else m.group(1)), c)
NAME = re.compile(r'(?m)^\s*(?:theorem|lemma)\s+(\S+)')
SRC = {'stp_lean': ('kfdong/STP_Lean', '30a52fa0b690a272c76ac42765345e64321d48d0', R + '/src/stp-lean'),
       'stp_0320': ('kfdong/STP_Lean_0320', '8759699c72a373a49497cde1341a4a94c3845b2f', R + '/src/stp-0320')}
VC = set()
for p in glob.glob(R + '/handoff/fm02-*/statements.parquet'):
    if 'goedel-v2-v1' in p: continue
    VC.update(x for x in pq.read_table(p, columns=['norm_sha256']).column('norm_sha256').to_pylist() if x)
def keys(paths):
    S = set()
    for p in paths:
        for l in open(p):
            i = l.find('"norm_statement_sha256": "')
            if i >= 0: S.add(l[i + 26:i + 90])
    return S
REL = keys([f'{W}/wb/items.jsonl', f'{W}/numina/items.jsonl', f'{W}/goedel-v2/items.jsonl', f'{W}/nemotron/items.jsonl'])
RECOVER = REL - VC
POOL = keys([f'{W}/search/pool.jsonl'])
seen = set()
for p in [f'{W}/lanes/stp/items.jsonl', f'{W}/lanes/lwm/items.jsonl']:
    for l in open(p): seen.add(h(ws(json.loads(l)['code'])))
def vac(st):
    f = []; body = re.sub(r'^\s*(?:theorem|lemma)\s+\S+', '', st); d, last = 0, -1
    for i, c in enumerate(body):
        if c in '([{⟨⦃': d += 1
        elif c in ')]}⟩⦄': d -= 1
        elif c == ':' and d == 0 and not body.startswith(':=', i): last = i
    if last >= 0 and ws(body[last + 1:]) == 'True': f.append('concl_true')
    if re.search(r'\(\s*[^():]+:\s*False\s*\)', body): f.append('hyp_false')
    if re.search(r'\([^()]*:[^()]*:=\s*by\b', body): f.append('binder_default_by')
    return f
C = collections.Counter(); best = collections.defaultdict(list); parents = {}
for lane, (repo, rev, d) in SRC.items():
    for f in sorted(glob.glob(d + '/data/train-*.parquet')):
        for b in pq.ParquetFile(f).iter_batches(batch_size=20000, columns=['prompt', 'target', 'iteration', 'tag']):
            print(lane, os.path.basename(f), C[lane + "_rows"], "rows", int(time.time()), flush=True)
            for r in b.to_pylist():
                C[lane + '_rows'] += 1
                p = r['prompt'] or ''; i = p.find('```lean4\n'); tag = (r.get('tag') or '').lower()
                if 'mathlib' in tag: C[lane + '_skip_mathlib_tag'] += 1; continue
                if 'statement' not in tag and 'conjecture' not in tag: C[lane + '_skip_unknown_tag'] += 1; continue
                if i < 0: C[lane + '_skip_no_block'] += 1; continue
                code = p[i + 9:] + (r['target'] or '')
                if re.search(r'\bsorry\b|\badmit\b', code): C[lane + '_skip_sorry'] += 1; continue
                code = cap(code); m = NAME.search(code); ref = NAME.search(p[i + 9:])
                st = statement_of(code, m.group(1)) if m else None; rs = statement_of(p[i + 9:], ref.group(1)) if ref else None
                if not st or not rs: C[lane + '_skip_no_statement'] += 1; continue
                if ws(st) != ws(rs): C[lane + '_skip_statement_fidelity'] += 1; continue
                k = h(ws(code))
                if k in seen: C[lane + '_dup_code'] += 1; continue
                seen.add(k)
                # norm_statement can backtrack catastrophically on rare statements (the 31 Dec run hung for > 3 h on one):
                # 5 s guard; such a row has no establishable cluster identity and is dropped (counted)
                signal.alarm(5)
                try:
                    ns = norm_statement(st)
                except _TO:
                    C[lane + '_skip_norm_timeout'] += 1; continue
                finally:
                    signal.alarm(0)
                key = h(ns)
                if key in VC: C[lane + '_skip_cluster_verified_in_v06'] += 1; continue
                if lane == 'stp_0320' and key not in RECOVER: C[lane + '_skip_not_recovery_cluster'] += 1; continue
                if lane == 'stp_lean' and key in REL: C[lane + '_on_released_unverified_cluster'] += 1
                B = best[key]; B.append((len(code), k, code, m.group(1), lane, dict(iteration=r.get('iteration'), tag=r.get('tag'))))
                if len(B) > 2:      # keep only the 2 shortest per cluster in memory (same result as sort-then-cut)
                    B.sort(key=lambda x: x[:2]); B.pop(); C['dropped_over_2'] += 1
                if key not in parents:
                    parents[key] = dict(parent_id='stmt:' + key[:16], theorem=m.group(1), statement=st, norm=ns, norm_sha256=key,
                                        family_id='dm:' + h(digitmask(ns))[:16], vacuity_flags=vac(st), in_pool=key in POOL, lineage='statement')
n = 0
with open(f'{OUT}/items.jsonl', 'w') as fo:
    for key, L in best.items():
        L.sort(); P = parents[key]; C['dropped_over_2'] += max(0, len(L) - 2)
        for j, (_, _, code, name, lane, meta) in enumerate(L[:2]):
            repo, rev, _ = SRC[lane]
            lic = 'MIT' + ('; statement Apache-2.0 (Lean Workbook)' if 'statement' in (meta['tag'] or '') else '')
            fo.write(json.dumps(dict(id=f'stp2:{n}', source=lane.replace('_', '-') + '-lane', source_revision=f'hf:{repo}@{rev}', source_licence=lic,
                                     theorem=name, code=code, parent_id=P['parent_id'], family_id=P['family_id'], family_method='digitmask_normalized_statement',
                                     norm_statement_sha256=key, statement_match=True, subject=str(meta.get('tag')), selection_rank=j,
                                     vacuity_flags=P['vacuity_flags'], placeholder_def=bool(P['vacuity_flags']), n_local_defs=0, in_pool=P['in_pool'],
                                     recovery=lane == 'stp_0320', **meta), ensure_ascii=False, default=str) + '\n')
            n += 1; C['items_' + lane] += 1
with open(f'{OUT}/parents.jsonl', 'w') as f:
    for P in parents.values(): f.write(json.dumps(P, ensure_ascii=False) + '\n')
C['items'] = n; C['clusters'] = len(parents); C['clusters_in_pool'] = sum(P['in_pool'] for P in parents.values())
C['clusters_recovery'] = sum(1 for k in parents if k in RECOVER); C['recovery_target_clusters'] = len(RECOVER)
C['clusters_vacuity_flagged'] = sum(bool(P['vacuity_flags']) for P in parents.values()); C['v06_clusters'] = len(VC)
json.dump(dict(C), open(f'{OUT}/prep_stats.json', 'w'), indent=1); print(json.dumps(C, indent=1))
