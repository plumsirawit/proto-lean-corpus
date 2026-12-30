"""Assemble a FormalMath-02 candidate package from trace outputs.

usage: package.py PACKAGE_ID OUT_DIR PARENTS.jsonl SCREEN_PRIVATE.jsonl TRACE_DIR [TRACE_DIR ...]
Writes OUT_DIR/{rows-NNN.parquet, sources.parquet, decls.parquet, statements.parquet, proofs.parquet,
stats.json, manifest.json, SHA256SUMS}. SHA256SUMS covers every other file (not itself).
Screening status is 'pending' (FormalMath-01 screens); the advisory miniF2F/PutnamBench hits are a column."""
import sys, os, json, glob, hashlib, collections
import pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc

PKG, OUT, PAR, SCR, TD = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
os.makedirs(OUT, exist_ok=True)


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


parents = {json.loads(l)['parent_id']: json.loads(l) for l in open(PAR)}
adv = {}
if os.path.exists(SCR):
    for l in open(SCR):
        r = json.loads(l); adv[r['parent_id']] = sorted({m for m, _, _ in r['hits']})
items, stats_in = [], collections.Counter()
for d in TD:
    for f in glob.glob(d + '/items-*.jsonl'):
        items += [json.loads(l) for l in open(f)]
    for f in glob.glob(d + '/stats-*.json'):
        for k, v in json.load(open(f)).items():
            if isinstance(v, (int, float)):
                stats_in[k] += v
rowfiles = sorted(f for d in TD for f in glob.glob(d + '/rows-*.parquet'))
T = pa.concat_tables([pq.read_table(f) for f in rowfiles], promote_options='default')
mig = T.column('migrated').to_pylist()
po = T.column('proof_origin').to_pylist() if 'proof_origin' in T.column_names else [None] * T.num_rows
po = [p or ('migrated' if m else 'upstream') for p, m in zip(po, mig)]
if 'proof_origin' in T.column_names:
    T = T.drop(['proof_origin'])
T = T.append_column('proof_origin', pa.array(po))
# proof variant index within parent (stable by proof_id)
pids = sorted(set(T.column('proof_id').to_pylist()))
byparent = collections.defaultdict(list)
pp = dict(zip(T.column('proof_id').to_pylist(), T.column('parent_id').to_pylist()))
for p in pids:
    byparent[pp[p]].append(p)
def _pk(x):
    a, b = x.split(':', 1); n, _, m = b.partition('~')
    return (a, int(n), m)


pvi = {p: i for L in byparent.values() for i, p in enumerate(sorted(L, key=_pk))}
D = pa.concat_tables([pq.read_table(f) for d in TD for f in glob.glob(d + '/decls-*.parquet')], promote_options='default')
dk = list(zip(D.column('decl_sig_sha256').to_pylist(), D.column('decl_body_sha256').to_pylist()))
copies = collections.Counter(k for k, m in zip(dk, D.column('is_main').to_pylist()) if not m)
D = D.append_column('helper_copy_count', pa.array([0 if m else copies[k] for k, m in zip(dk, D.column('is_main').to_pylist())]))
D = D.append_column('is_duplicate_helper', pa.array([(not m) and copies[k] > 1 for k, m in zip(dk, D.column('is_main').to_pylist())]))
rk = list(zip(T.column('decl_sig_sha256').to_pylist(), T.column('decl_body_sha256').to_pylist()))
reg = T.column('region').to_pylist()
T = T.append_column('helper_copy_count', pa.array([copies[k] if r != 'solution' else 0 for k, r in zip(rk, reg)], pa.int64()))
T = T.append_column('is_duplicate_helper', pa.array([r != 'solution' and copies[k] > 1 for k, r in zip(rk, reg)]))
T = T.append_column('proof_variant_idx', pa.array([pvi[p] for p in T.column('proof_id').to_pylist()], pa.int64()))
T = T.append_column('problem_cluster_id', pa.array(['pc:' + (h or '')[:16] for h in T.column('norm_statement_sha256').to_pylist()]))
T = T.append_column('screen_status', pa.array(['pending'] * T.num_rows))
T = T.append_column('advisory_screen_hits', pa.array([adv.get(p, []) for p in T.column('parent_id').to_pylist()], pa.list_(pa.string())))
# stats per source
S = {}
src = T.column('source').to_pylist(); tac = T.column('tactic').to_pylist(); gb = T.column('goals_before').to_pylist()
p1 = T.column('pilot1_keep').to_pylist(); v11 = T.column('atom_v11').to_pylist(); par = T.column('parent_id').to_pylist()
for s in sorted(set(src)):
    S[s] = collections.Counter(); S[s]['_uniq'] = set(); S[s]['_par'] = set(); S[s]['_proofs'] = set()
for i in range(T.num_rows):
    s = S[src[i]]; g = '\n'.join(gb[i]); t = tac[i]
    s['rows'] += 1; s['supervised_chars'] += len(t) + 1; s['total_chars'] += len(g) + len(t)
    s['_par'].add(par[i])
    key = hashlib.sha256(json.dumps([gb[i], t], ensure_ascii=False, separators=(',', ':')).encode()).digest()[:12]
    if key not in s['_uniq']:
        s['_uniq'].add(key); s['unique_rows'] += 1; s['unique_supervised_chars'] += len(t) + 1
        s['unique_total_chars'] += len(g) + len(t)
    if p1[i]:
        s['rows_pilot1'] += 1; s['supervised_chars_pilot1'] += len(t) + 1
    if p1[i] and v11[i]:
        s['rows_pilot1_v11'] += 1
    if v11[i]:
        s['rows_v11'] += 1; s['supervised_chars_v11'] += len(t) + 1
    for L in (1200, 2400, 4096):
        if len(g) > L: s[f'state_gt{L}'] += 1
    if adv.get(par[i]): s['rows_with_advisory_hit'] += 1
stats = {}
for k, s in S.items():
    s['distinct_statements'] = len(s.pop('_par')); s.pop('_uniq'); s.pop('_proofs')
    stats[k] = dict(s)
it_by_src = collections.defaultdict(collections.Counter)
for it in items:
    s = it['id'].split(':')[0]
    it_by_src[s]['attempted'] += 1; it_by_src[s]['verified' if it['ok'] else 'failed'] += 1
    if '~m' in it['id']: it_by_src[s]['migrated_verified' if it['ok'] else 'migrated_failed'] += 1
stats = dict(per_source_rows=stats, per_source_proofs={k: dict(v) for k, v in it_by_src.items()},
             trace_counters=dict(stats_in), advisory_parents_hit=sum(1 for p in adv), rows=T.num_rows)
# write payloads
n = 0; step = 500000
for a in range(0, T.num_rows, step):
    pq.write_table(T.slice(a, step), f'{OUT}/rows-{n:03d}.parquet', compression='zstd'); n += 1
pq.write_table(D, f'{OUT}/decls.parquet', compression='zstd')
SR = pa.concat_tables([pq.read_table(f) for d in TD for f in glob.glob(d + '/sources-*.parquet')], promote_options='default')
pq.write_table(SR, f'{OUT}/sources.parquet', compression='zstd')
used = set(par)
st = [dict(parent_id=p['parent_id'], theorem=p.get('theorem'), statement=p.get('statement'), norm_sha256=p.get('norm_sha256'),
           problem_cluster_id='pc:' + (p.get('norm_sha256') or '')[:16], family_id=p.get('family_id'),
           subject=p.get('problem_type') or (','.join(p.get('tags') or []) or None), advisory_screen_hits=adv.get(p['parent_id'], []))
      for p in parents.values() if p['parent_id'] in used]
pq.write_table(pa.Table.from_pylist(st), f'{OUT}/statements.parquet', compression='zstd')
pq.write_table(pa.Table.from_pylist([dict(id=i['id'], ok=i['ok'], ms=i.get('ms'), n_errors=i.get('n_errors'),
                                          exception=i.get('exception'), first_error=(i.get('errors') or [''])[0] if i.get('errors') else None,
                                          bad_axioms=i.get('bad_axioms') or [], atom_rows=i.get('atom_rows', 0)) for i in items]),
             f'{OUT}/proofs.parquet', compression='zstd')
json.dump(stats, open(f'{OUT}/stats.json', 'w'), indent=1)
srcs = sorted(set(zip(T.column('source').to_pylist(), T.column('source_revision').to_pylist(), T.column('source_licence').to_pylist())))
man = dict(package_id=PKG, producer='LVR-FormalMath-02 Euler', branch='lvr-formalmath-02',
           tracer_rev=sorted(set(T.column('tracer_rev').to_pylist())), toolchain='leanprover/lean4:v4.37.0-rc2',
           mathlib='0c200c9b54fe785fbaeea52be8f47c60245788bc', lake_manifest_sha256_expected='1248d33d3a6dcea8891d2144373c3b22d608df2f414a1efac9eb9050a8aa5b65',
           sources=[dict(source=a, revision=b, licence=c) for a, b, c in srcs],
           atom_rule='Pilot 1 lp_views.py@6b92524b; pilot1_keep marks the exact reference subset (192-char rule as flag); atom_v11 flag per FormalMath c8cb7c6 reading',
           span_dedup='first original occurrence per (start_byte, end_byte) within a proof file', region='solution = main theorem decl; pre-solution = other decls (elaborated decl name)',
           pp_options={'pp.unicode.fun': True}, verification='no errors, all new decls axioms within {propext, Classical.choice, Quot.sound}, statement identical to source statement up to whitespace',
           screen_status='pending (FormalMath-01); advisory miniF2F-lean4@5746b7d6 + PutnamBench@d409f06a hits in advisory_screen_hits',
           row_schema=[f.name + ':' + str(f.type) for f in T.schema], stats=stats)
json.dump(man, open(f'{OUT}/manifest.json', 'w'), indent=1)
with open(f'{OUT}/SHA256SUMS', 'w') as f:
    for p in sorted(os.listdir(OUT)):
        if p != 'SHA256SUMS':
            f.write(f'{sha_file(os.path.join(OUT, p))}  {p}\n')
print(json.dumps(stats, indent=1)[:6000])
print('manifest.json', sha_file(f'{OUT}/manifest.json'), 'SHA256SUMS', sha_file(f'{OUT}/SHA256SUMS'))
