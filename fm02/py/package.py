"""Assemble a FormalMath-02 candidate package from trace outputs, streaming shard by shard.

usage: package.py PACKAGE_ID OUT_DIR PARENTS.jsonl SCREEN_PRIVATE.jsonl|- TRACE_DIR [TRACE_DIR ...]
Optional licence split: FM02_LICENCE=<source_licence> FM02_LICENCE_ITEMS=<prep items.jsonl:...> (colon-separated) keeps only proofs whose prep item has it.
Writes OUT_DIR/{rows-NNN.parquet, sources.parquet, decls.parquet, statements.parquet, proofs.parquet,
stats.json, manifest.json, SHA256SUMS}. SHA256SUMS covers every other file (not itself).
Screening status is 'pending' (FormalMath-01/03 screen); advisory miniF2F/PutnamBench hits are a column.
Memory: pass 1 reads only key columns; pass 2 rewrites one input shard at a time (row text never held globally)."""
import sys, os, json, glob, hashlib, collections
import numpy as np
import pyarrow as pa, pyarrow.parquet as pq

PKG, OUT, PAR, SCR, TD = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
os.makedirs(OUT, exist_ok=True)
SHARD_ROWS = 500000


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def _pk(x):
    a, b = x.split(':', 1); n, _, m = b.partition('~')
    return (a, int(n) if n.isdigit() else n, m)


adv = {}
if SCR != '-' and os.path.exists(SCR):
    for l in open(SCR):
        r = json.loads(l); adv[r['parent_id']] = sorted({m for m, _, _ in r['hits']})

# ---- items and trace counters
items_by_id, winner, stats_in = {}, {}, collections.Counter()
for di, d in enumerate(TD):                     # a later TRACE_DIR overrides an earlier one for the same proof id
    for f in glob.glob(d + '/items-*.jsonl'):
        for l in open(f):
            r = json.loads(l); items_by_id[r['id']] = r; winner[r['id']] = di
    for f in glob.glob(d + '/stats-*.json'):
        for k, v in json.load(open(f)).items():
            if isinstance(v, (int, float)):
                stats_in[k] += v
# optional licence split (e.g. nemotron_cc_by / nemotron_cc_by_sa): keep only proofs whose prep item carries this source_licence
LIC, LIC_ITEMS = os.environ.get('FM02_LICENCE'), os.environ.get('FM02_LICENCE_ITEMS', '')
n_licence_dropped = 0
if LIC:
    keep = set()
    for path in filter(None, LIC_ITEMS.replace(',', ':').split(':')):  # ':'-separated (sbatch --export splits on commas)
        for l in open(path):
            i = l.find('"source_licence": "'); j = l.find('"id": "')
            if i >= 0 and j >= 0 and l[i + 19:l.find('"', i + 19)].lower() == LIC.lower():
                keep.add(l[j + 7:l.find('"', j + 7)])
    for pid in [p for p in items_by_id if p not in keep]:
        del items_by_id[pid]; winner.pop(pid, None); n_licence_dropped += 1
items = list(items_by_id.values())
# optional statement-lineage rebind (Goedel-V2 v2): parent_id := 'stmt:' + norm_statement_sha256[:16] (the proof's own original
# statement), former 'wb:<name>' parent kept as wb_name, statement_match := true (originals: identity enforced at prep;
# migrated: deterministic transform of the original statement, see the migration receipt shipped with the package)
REBIND = os.environ.get('FM02_REBIND_STMT') == '1'
def rebind(T):
    old = T.column('parent_id').to_pylist(); nrm = T.column('norm_statement_sha256').to_pylist()
    T = T.set_column(T.column_names.index('parent_id'), 'parent_id', pa.array(['stmt:' + (k or '')[:16] for k in nrm]))
    wb = pa.array([o[3:] if o and o.startswith('wb:') else None for o in old], pa.string())
    T = T.append_column('wb_name', wb) if 'wb_name' not in T.column_names else T
    if 'statement_match' in T.column_names:
        T = T.set_column(T.column_names.index('statement_match'), 'statement_match', pa.array([True] * T.num_rows))
    return T
n_overridden = sum(1 for d in TD[:-1] for f in glob.glob(d + '/items-*.jsonl') for l in open(f)
                   if winner.get(json.loads(l)['id'], TD.index(d)) != TD.index(d)) if len(TD) > 1 else 0
rowfiles = sorted((di, f) for di, d in enumerate(TD) for f in glob.glob(d + '/rows-*.parquet'))
declfiles = sorted((di, f) for di, d in enumerate(TD) for f in glob.glob(d + '/decls-*.parquet'))
srcfiles = sorted((di, f) for di, d in enumerate(TD) for f in glob.glob(d + '/sources-*.parquet'))


def read_won(di, f, columns=None):
    """Rows of f whose proof_id is owned by trace dir di."""
    t = pq.read_table(f, columns=columns if columns is None or 'proof_id' in columns else columns + ['proof_id'])
    if len(TD) == 1 and not LIC:
        return t
    mask = pa.array([winner.get(p) == di for p in t.column('proof_id').to_pylist()])
    return t.filter(mask)


# ---- decls: helper copy counts (non-main decls with identical normalized signature and body)
D = pa.concat_tables([read_won(di, f) for di, f in declfiles], promote_options='default')
dmain = D.column('is_main').to_pylist()
dk = list(zip(D.column('decl_sig_sha256').to_pylist(), D.column('decl_body_sha256').to_pylist()))
copies = collections.Counter(k for k, m in zip(dk, dmain) if not m)
D = D.append_column('helper_copy_count', pa.array([0 if m else copies[k] for k, m in zip(dk, dmain)], pa.int64()))
D = D.append_column('is_duplicate_helper', pa.array([(not m) and copies[k] > 1 for k, m in zip(dk, dmain)]))
local_names = collections.defaultdict(set)      # proof_id -> its own non-main decl names
for p, n, m in zip(D.column('proof_id').to_pylist(), D.column('decl_name').to_pylist(), dmain):
    if not m:
        local_names[p].add(n)

# ---- pass 1: key columns only
KEYS = ['proof_id', 'parent_id', 'family_id'] + (['norm_statement_sha256'] if REBIND else [])
pp, pf = {}, {}
for di, f in rowfiles:
    t = read_won(di, f, KEYS)
    if REBIND: t = rebind(t)
    for p, a, fam in zip(*(t.column(c).to_pylist() for c in KEYS[:3])):
        pp[p] = a; pf[p] = fam
if REBIND:   # decls carry parent_id too
    D = D.set_column(D.column_names.index('parent_id'), 'parent_id', pa.array([pp.get(p, a) for p, a in zip(D.column('proof_id').to_pylist(), D.column('parent_id').to_pylist())]))
byparent = collections.defaultdict(list)
for p in pp:
    byparent[pp[p]].append(p)
pvi = {p: i for L in byparent.values() for i, p in enumerate(sorted(L, key=_pk))}
fam_size = collections.Counter(pf.values())     # verified proofs (files) per family in this package, before any cap

# ---- pass 2: stream rows
S = collections.defaultdict(collections.Counter)
ukeys = collections.defaultdict(list)            # source -> arrays of 8-byte (goals, tactic) keys
uclus = collections.defaultdict(set); upar = collections.defaultdict(set)
writer, n_out, n_in_shard, n_rows, schema = None, 0, 0, 0, None
revs = set()
RENAME = {'source_licence': 'licence'}


def open_writer():
    global writer, n_out, n_in_shard
    writer = pq.ParquetWriter(f'{OUT}/rows-{n_out:03d}.parquet', schema, compression='zstd'); n_out += 1; n_in_shard = 0


for di, f in rowfiles:
    T = read_won(di, f)
    if REBIND: T = rebind(T)
    T = T.rename_columns([RENAME.get(c, c) for c in T.column_names])
    N = T.num_rows
    pid = T.column('proof_id').to_pylist(); par = T.column('parent_id').to_pylist()
    src = T.column('source').to_pylist(); tac = T.column('tactic').to_pylist(); gb = T.column('goals_before').to_pylist()
    reg = T.column('region').to_pylist(); mig = T.column('migrated').to_pylist()
    rk = list(zip(T.column('decl_sig_sha256').to_pylist(), T.column('decl_body_sha256').to_pylist()))
    uc = T.column('used_constants').to_pylist()
    po = T.column('proof_origin').to_pylist() if 'proof_origin' in T.column_names else [None] * N
    po = [p or ('migrated' if m else 'upstream') for p, m in zip(po, mig)]
    if 'proof_origin' in T.column_names:
        T = T.drop(['proof_origin'])
    gtxt = ['\n'.join(g) for g in gb]
    sup = [len(t) + 1 for t in tac]; tot = [len(g) + len(t) for g, t in zip(gtxt, tac)]
    pcid = ['pc:' + (h or '')[:16] for h in T.column('norm_statement_sha256').to_pylist()]
    cols = dict(
        proof_origin=pa.array(po),
        helper_copy_count=pa.array([copies[k] if r != 'solution' else 0 for k, r in zip(rk, reg)], pa.int64()),
        is_duplicate_helper=pa.array([r != 'solution' and copies[k] > 1 for k, r in zip(rk, reg)]),
        uses_local_helper=pa.array([bool(local_names.get(p) and set(u or []) & local_names[p]) for p, u in zip(pid, uc)]),
        proof_variant_idx=pa.array([pvi[p] for p in pid], pa.int64()),
        problem_cluster_id=pa.array(pcid),
        original_family_size=pa.array([fam_size[pf[p]] for p in pid], pa.int64()),
        sup_chars=pa.array(sup, pa.int64()), total_chars=pa.array(tot, pa.int64()),
        screen_status=pa.array(['pending'] * N),
        advisory_screen_hits=pa.array([adv.get(p, []) for p in par], pa.list_(pa.string())))
    for k, v in cols.items():
        T = T.append_column(k, v)
    if schema is None:
        schema = T.schema
    for fld in schema:
        if fld.name not in T.column_names:
            T = T.append_column(fld.name, pa.nulls(N, fld.type))
    T = T.select(schema.names).cast(schema)
    revs.update(zip(T.column('tracer_rev').to_pylist(), T.column('atom_rev').to_pylist()) if 'atom_rev' in schema.names
                else ((r, None) for r in T.column('tracer_rev').to_pylist()))
    # stats
    p1 = T.column('pilot1_keep').to_pylist()
    for i in range(N):
        s = S[src[i]]
        s['rows'] += 1; s['supervised_chars'] += sup[i]; s['total_chars'] += tot[i]
        if p1[i]:
            s['rows_pilot1'] += 1; s['supervised_chars_pilot1'] += sup[i]
        if reg[i] == 'solution':
            s['rows_solution'] += 1
        for L in (1200, 2400, 4096):
            if len(gtxt[i]) > L:
                s[f'state_gt{L}'] += 1
        if adv.get(par[i]):
            s['rows_with_advisory_hit'] += 1
        upar[src[i]].add(par[i]); uclus[src[i]].add(pcid[i])
    keys = np.array([int.from_bytes(hashlib.blake2b(json.dumps([g, t], ensure_ascii=False, separators=(',', ':')).encode(),
                                                    digest_size=8).digest(), 'little') for g, t in zip(gb, tac)], np.uint64)
    srcarr = np.array(src)
    for s in set(src):
        m = srcarr == s
        ukeys[s].append(np.stack([keys[m], np.array(sup, np.int64)[m].astype(np.uint64), np.array(tot, np.int64)[m].astype(np.uint64)], 1))
    # write, rolling shards of ~SHARD_ROWS
    a = 0
    while a < N:
        if writer is None or n_in_shard >= SHARD_ROWS:
            if writer is not None:
                writer.close()
            open_writer()
        b = min(N, a + SHARD_ROWS - n_in_shard)
        writer.write_table(T.slice(a, b - a)); n_in_shard += b - a; a = b
    n_rows += N
    del T, gb, tac, gtxt
if writer is not None:
    writer.close()

stats_rows = {}
for s, c in S.items():
    K = np.concatenate(ukeys[s]); _, idx = np.unique(K[:, 0], return_index=True)
    c['unique_rows'] = int(len(idx)); c['unique_supervised_chars'] = int(K[idx, 1].sum()); c['unique_total_chars'] = int(K[idx, 2].sum())
    c['distinct_statements'] = len(upar[s]); c['unique_problem_clusters'] = len(uclus[s])
    stats_rows[s] = dict(c)
it_by_src = collections.defaultdict(collections.Counter)
for it in items:
    s = it['id'].split(':')[0]
    it_by_src[s]['attempted'] += 1; it_by_src[s]['verified' if it['ok'] else 'failed'] += 1
    if '~m' in it['id']:
        it_by_src[s]['migrated_verified' if it['ok'] else 'migrated_failed'] += 1
stats = dict(per_source_rows=stats_rows, per_source_proofs={k: dict(v) for k, v in it_by_src.items()},
             trace_counters=dict(stats_in), advisory_parents_hit=len(adv), rows=n_rows, overridden_proof_records=n_overridden,
             unique_problem_clusters_all=len(set().union(*uclus.values())) if uclus else 0,
             licence_filter=LIC, licence_filtered_out_proof_records=n_licence_dropped)

# ---- small tables
pq.write_table(D, f'{OUT}/decls.parquet', compression='zstd')
SR = pa.concat_tables([read_won(di, f) for di, f in srcfiles], promote_options='default')
pq.write_table(SR, f'{OUT}/sources.parquet', compression='zstd')
used = set(pp.values()); st = []
for l in open(PAR):
    p = json.loads(l)
    if p['parent_id'] in used:
        st.append(dict(parent_id=p['parent_id'], theorem=p.get('theorem'), statement=p.get('statement'),
                       norm_sha256=p.get('norm_sha256'), problem_cluster_id='pc:' + (p.get('norm_sha256') or '')[:16],
                       family_id=p.get('family_id'), subject=p.get('problem_type') or (','.join(p.get('tags') or []) or None),
                       advisory_screen_hits=adv.get(p['parent_id'], []),
                       # whole formal statement (prompt-local defs + theorem, whitespace-normalized) hash: distinguishes
                       # distinct local definitions that share a theorem statement (Nemotron); null where not computed
                       fs_sha256=p.get('fs_sha256'), n_local_defs=int(p.get('n_local_defs') or 0),
                       placeholder_def=bool(p.get('placeholder_def') or p.get('vacuity_flags')), vacuity_flags=list(p.get('vacuity_flags') or []),
                       wb_names=list(p.get('wb_names') or [])))
ST_SCHEMA = pa.schema([('parent_id', pa.string()), ('theorem', pa.string()), ('statement', pa.string()), ('norm_sha256', pa.string()),
                       ('problem_cluster_id', pa.string()), ('family_id', pa.string()), ('subject', pa.string()),
                       ('advisory_screen_hits', pa.list_(pa.string())), ('fs_sha256', pa.string()), ('n_local_defs', pa.int32()),
                       ('placeholder_def', pa.bool_()), ('vacuity_flags', pa.list_(pa.string())), ('wb_names', pa.list_(pa.string()))])
pq.write_table(pa.Table.from_pylist(st, schema=ST_SCHEMA), f'{OUT}/statements.parquet', compression='zstd')
pq.write_table(pa.Table.from_pylist([dict(id=i['id'], ok=i['ok'], ms=i.get('ms'), n_errors=i.get('n_errors'),
                                          exception=i.get('exception'), first_error=(i.get('errors') or [''])[0] if i.get('errors') else None,
                                          bad_axioms=i.get('bad_axioms') or [], atom_rows=i.get('atom_rows', 0)) for i in items]),
             f'{OUT}/proofs.parquet', compression='zstd')
json.dump(stats, open(f'{OUT}/stats.json', 'w'), indent=1)
srcs = sorted(set(zip(SR.column('source').to_pylist(), SR.column('source_revision').to_pylist())))
lic = {}
for di, f in rowfiles[:50]:
    t = pq.read_table(f, columns=['source', 'source_licence'])
    for a, b in zip(t.column('source').to_pylist(), t.column('source_licence').to_pylist()):
        lic.setdefault(a, set()).add(b)
man = dict(package_id=PKG, producer='LVR-FormalMath-02 Euler', branch='lvr-formalmath-02',
           code_revs=sorted([a or '', b or ''] for a, b in revs), toolchain='leanprover/lean4:v4.37.0-rc2',
           mathlib='0c200c9b54fe785fbaeea52be8f47c60245788bc', lake_manifest_sha256_expected='1248d33d3a6dcea8891d2144373c3b22d608df2f414a1efac9eb9050a8aa5b65',
           sources=[dict(source=a, revision=b, licence=' | '.join(sorted(lic.get(a) or [])), licences=sorted(lic.get(a) or [])) for a, b in srcs],
           atom_rule='ATOM v1.1 = learned-variable-recurrence scripts/lp_views.py@e0631593 --v11 (isstep and v1.1 exclusions applied before child counting; '
                     'exact-span ties keep the lowest ordinal); pilot1_keep flags the Pilot 1 192-char subset',
           span_dedup='one row per (proof file, start_byte, end_byte), lowest ordinal among eligible steps',
           region='solution = main theorem decl; pre-solution = other decls (elaborated decl name)',
           problem_cluster_id="provisional: 'pc:' + first 16 hex of sha256(alpha-normalized statement, fm02/py/normalize.py); canonical cross-source clustering by FormalMath-03",
           original_family_size='verified proofs (files) with this family_id in this package, before any cap',
           uses_local_helper='a used constant of the step is a non-main declaration of the same proof file',
           parent_lineage=('statement: parent_id = stmt:<first 16 hex of the proof\'s own original normalized-statement sha256>; former wb:<name> parent in rows.wb_name and statements.wb_names; statement_match = true (originals: identity enforced at prep; migrated: deterministic transform of the original statement, receipt in migration_receipt.jsonl)' if REBIND else 'as prepared'),
           statements_extra="fs_sha256 = sha256 of the whole whitespace-normalized formal statement (prompt-local defs + theorem), set for Nemotron (problem identity for statements with n_local_defs > 0); placeholder_def / vacuity_flags = text-level vacuity flags (prompt def := True/False; lanes: concl_true, hyp_false, binder_default_by)",
           pp_options={'pp.unicode.fun': True}, limits={'maxHeartbeats': 400000, 'maxRecDepth': 2048, 'wall_s': 45},
           verification='no errors; all new decls axioms within {propext, Classical.choice, Quot.sound}; statement identical to source statement up to whitespace; native_decide proofs dropped by text prefilter',
           screen_status='pending (FormalMath-01/03); advisory miniF2F-lean4@5746b7d6 + PutnamBench@d409f06a hits in advisory_screen_hits',
           row_schema=[f.name + ':' + str(f.type) for f in schema] if schema else [], stats=stats)
# optional extra files shipped inside the package (e.g. the migration receipt): FM02_EXTRA_FILES=src[=name]:src[=name]
import shutil
for spec in filter(None, os.environ.get('FM02_EXTRA_FILES', '').split(':')):
    src, _, name = spec.partition('=')
    shutil.copyfile(src, os.path.join(OUT, name or os.path.basename(src)))
man['extra_files'] = [x.partition('=')[2] or os.path.basename(x.partition('=')[0]) for x in filter(None, os.environ.get('FM02_EXTRA_FILES', '').split(':'))]
json.dump(man, open(f'{OUT}/manifest.json', 'w'), indent=1)
with open(f'{OUT}/SHA256SUMS', 'w') as f:
    for p in sorted(os.listdir(OUT)):
        if p != 'SHA256SUMS':
            f.write(f'{sha_file(os.path.join(OUT, p))}  {p}\n')
print(json.dumps(stats, indent=1)[:6000])
print('manifest.json', sha_file(f'{OUT}/manifest.json'), 'SHA256SUMS', sha_file(f'{OUT}/SHA256SUMS'))
