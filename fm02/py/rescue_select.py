"""Mechanical rescue v3: final selection and lineage receipt (Cobra v0.6.1 priority 1 rules).

usage: rescue_select.py RUN_DIR KMAX RENAMES.json HANDOFF_DIR
Verified winner per proof = the first round r0..rKMAX in which it replays. Rules, in order:
  fidelity: a rescued proof whose statement text changed must equal transform(own original statement) (renames / binder rule)
            and gain no vacuity flag; otherwise dropped (none expected; the pilot had 0 violations);
  exact duplicate code: dropped if its sha256 equals a proof already delivered in any FM02 handoff package or an earlier kept
            rescued proof;
  cap: at most 2 NEW rescued proofs per problem_cluster_id ('pc:' + norm_statement_sha256[:16] of the proof's own original
       statement) across Goedel-V2 and Nemotron P2 together, shortest code first (ties by id); existing v0.6 proofs are not counted.
Writes RUN_DIR/final/keep_<licence>.jsonl ({"id","source_licence"}, for package.py FM02_LICENCE_ITEMS),
RUN_DIR/final/migration_receipt_private.jsonl (one line per kept proof: original id, original/base/final code sha256, rule
trail, original and final statement text + sha256, statement_changed, round) and RUN_DIR/final/select_stats.json.
"""
import sys, os, re, json, glob, hashlib, collections
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of
from pilot_v3 import transform, vac, trace

RUN, KMAX, RENP, HO = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
REN = json.load(open(RENP)); os.makedirs(RUN + '/final', exist_ok=False)
ws = lambda s: re.sub(r'\s+', ' ', s or '').strip()
sha = lambda s: hashlib.sha256(s.encode()).hexdigest()
C = collections.Counter()

S = {}
for l in open(RUN + '/sample.jsonl'):
    s = json.loads(l); S[s['id']] = s
ok, code, meta = {}, {}, {}
for k in range(KMAX + 1):
    T = trace([f'{RUN}/r{k}/trace'])
    for l in open(f'{RUN}/r{k}/items.jsonl'):
        it = json.loads(l)
        if k == 0:
            meta[it['id']] = dict(source=it['source'], source_licence=it['source_licence'], norm=it.get('norm_statement_sha256') or '',
                                  base_sha=None, note0=it['migration_note'])
        r = T.get(it['id'])
        if r and r.get('ok') and it['id'] not in ok:
            ok[it['id']] = k; code[it['id']] = it['code']; meta[it['id']]['note'] = it['migration_note']
    del T
C['selected'] = len(meta); C['verified'] = len(ok)
for k in range(KMAX + 1):
    C[f'verified_r{k}'] = sum(v == k for v in ok.values())

delivered = set()
for p in glob.glob(HO + '/fm02-*/sources.parquet'):
    delivered.update(pq.read_table(p, columns=['sha256']).column('sha256').to_pylist())
C['delivered_code_sha256'] = len(delivered)

cand = collections.defaultdict(list)
fid = {}
for pid in ok:
    s = S[pid]; st = statement_of(code[pid], s['theorem']) or ''
    changed = ws(st) != ws(s['orig_statement'])
    if changed and ws(transform(s['orig_statement'], REN)[0]) != ws(st):
        C['drop_statement_not_self_equivalent'] += 1; continue
    if set(vac(st)) - set(vac(s['orig_statement'])):
        C['drop_vacuity_regression'] += 1; continue
    fid[pid] = (st, changed)
    cand[meta[pid]['norm']].append(pid)
C['clusters_with_verified_rescue'] = len(cand)
keep, seen = [], set()
for c, L in cand.items():
    n = 0
    for pid in sorted(L, key=lambda p: (len(code[p]), p)):
        h = hashlib.sha256(code[pid].encode()).hexdigest()
        if h in delivered or h in seen:
            C['drop_exact_duplicate_code_' + ('delivered' if h in delivered else 'rescue')] += 1; continue
        if n >= 2:
            C['drop_cluster_cap'] += 1; continue
        seen.add(h); keep.append((pid, h)); n += 1
C['kept'] = len(keep)
by_lic = collections.defaultdict(list)
with open(RUN + '/final/migration_receipt_private.jsonl', 'w') as fr:
    for pid, h in sorted(keep):
        m = meta[pid]; s = S[pid]; st, changed = fid[pid]; by_lic[m['source_licence']].append(pid)
        C[f"kept_{s['src']}"] += 1; C[f"kept_{s['src']}_r{ok[pid]}"] += 1; C[f"kept_{s['src']}_statement_changed"] += changed
        note = m['note']; orig_sha = note.split('orig_sha256=')[1].split(';')[0] if 'orig_sha256=' in note else None
        fr.write(json.dumps(dict(proof_id=pid, original_id=pid.split('~')[0], source=m['source'], source_licence=m['source_licence'],
                                 round=ok[pid], rule_trail=note, original_code_sha256=orig_sha, v2_migrated_base=s.get('v2_migrated'),
                                 final_code_sha256=h, theorem=s['theorem'], original_statement=s['orig_statement'],
                                 original_statement_sha256=sha(s['orig_statement']), final_statement=st, final_statement_sha256=sha(st),
                                 statement_changed=changed, problem_cluster_id='pc:' + m['norm'][:16]), ensure_ascii=False) + '\n')
for lic, L in by_lic.items():
    with open(f"{RUN}/final/keep_{lic}.jsonl", 'w') as f:
        for pid in L:
            f.write(json.dumps({'id': pid, 'source_licence': lic}) + '\n')
    C['kept_licence_' + lic] = len(L)
# per-licence receipt (shipped inside that licence's package; the combined receipt stays private on scratch)
fo = {lic: open(f"{RUN}/final/migration_receipt_{lic}.jsonl", 'w') for lic in by_lic}
for l in open(RUN + '/final/migration_receipt_private.jsonl'):
    fo[json.loads(l)['source_licence']].write(l)
for f in fo.values():
    f.close()
json.dump(dict(C), open(RUN + '/final/select_stats.json', 'w'), indent=1)
print(json.dumps(dict(C), indent=1))
