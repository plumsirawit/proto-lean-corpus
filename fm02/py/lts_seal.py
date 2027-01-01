"""Left-To-Solve scale run, sealing step (Apex's three conditions, Cobra GO 31 Dec 2026) -> a sealed trace dir for package.py.

usage: lts_seal.py RUN_DIR PROBLEMS_DIR HANDOFF_DIR
  RUN_DIR has items.jsonl, trace/, and optionally r1/items.jsonl + r1/trace/ (a later round overrides an earlier failure).
Writes RUN_DIR/sealed/{rows-*.parquet, decls-*.parquet, sources-*.parquet, items-0.jsonl}, RUN_DIR/parents.jsonl,
RUN_DIR/receipt_private.jsonl (one line per selected proof, verified or not), RUN_DIR/seal.json (aggregates).

1. Main-theorem binding: the proof file declares exactly one `OMA.solution` (polarity proof) or `OMA.disproof` (polarity
   disproof) whose type is `(¬)? type_of% @<catalogue lean_declaration>` (checked at selection); after tracing it must be
   among the elaborated declarations of the verified file. Its signature span and sha256 are recorded. Rows are kept only from
   the proof region (after the axiomized statement prelude); region = 'solution' for the bound theorem, 'pre-solution' for
   auxiliary lemmas of the same proof file. The tracer's axiom audit (propext, Classical.choice, Quot.sound only) passing
   means `OMA.S_<id>.main` (an axiom in the replay) is not used: axiom_main_used = false is recorded per proof.
2. Retry: only CRLF import-line normalization and the `h -> ind` alternative rename; each rewrite is logged (line, kind,
   old text, new text) in the receipt.
3. Provenance: source revisions (proofs 29d577d1, catalogue 6a910b84), credit, PR, file, snapshot; digests of the original
   statement file, original proof, replayed prelude and replayed proof. Statement identity: statement_of(catalogue file,
   'main') -> norm_statement -> parent_id 'stmt:' + sha[:16], problem_cluster_id 'pc:' + sha[:16]; fs_sha256 = sha256 of the
   whitespace-normalized whole statement file (defs included). Cluster uniqueness is measured (theorem-only and fs level),
   ≤ 2 proofs per cluster and exact duplicate replayed code are enforced, and clusters already in v0.6 handoffs are dropped.
"""
import sys, os, re, json, glob, hashlib, collections
import pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of, norm_statement

RUN, PD, HO = sys.argv[1:4]
SEAL = RUN + '/sealed'; os.makedirs(SEAL, exist_ok=False)
h = lambda s: hashlib.sha256(s.encode()).hexdigest()
ws = lambda s: re.sub(r'\s+', ' ', s).strip()
DEF = re.compile(r'(?m)^\s*(?:@\[[^\]]*\]\s*)?(?:private\s+|protected\s+|noncomputable\s+)*(?:def|abbrev|structure|inductive|class|instance)\b')
PDEF = re.compile(r'(?m)^\s*(?:noncomputable\s+)?(?:def|abbrev)\s+\S+[^\n]*:\s*Prop\s*:=\s*(True|False)\s*$')
C = collections.Counter()

items = {json.loads(l)['id']: json.loads(l) for l in open(RUN + '/items.jsonl')}
if os.path.exists(RUN + '/r1/items.jsonl'):
    for l in open(RUN + '/r1/items.jsonl'):
        it = json.loads(l); items[it['id']].update(code=it['code'], rewrites=it['rewrites'], migration_note=it['migration_note'],
                                                     replayed_proof_sha256=it['replayed_proof_sha256'])
rounds = [d for d in ('trace', 'r1/trace') if os.path.isdir(f'{RUN}/{d}')]
final = {}
for d in rounds:
    for f in glob.glob(f'{RUN}/{d}/items-*.jsonl'):
        for l in open(f):
            r = json.loads(l)
            if r['id'] in items and not (final.get(r['id']) or (None, {}))[1].get('ok'):
                final[r['id']] = (d, r)
C['selected'] = len(items); C['traced'] = len(final)
C['not_traced_native_decide'] = sum(1 for i in items if i not in final and 'native_decide' in items[i]['code'])
C['not_traced_other'] = sum(1 for i in items if i not in final and 'native_decide' not in items[i]['code'])

# statement identity from the catalogue file
pids = {it['provenance']['problem_id'] for it in items.values()}
cat = {r['id']: r for r in pq.read_table(PD + '/data/open-problems.parquet', columns=['id', 'lean_statement_file', 'source']).to_pylist() if r['id'] in pids}
ident = {}
import signal, time
class _TO(Exception):
    pass
def _alarm(*a):
    raise _TO()
signal.signal(signal.SIGALRM, _alarm)
from normalize import COMMENT
t0 = time.time()
for n_i, (i, it) in enumerate(items.items()):
    sf = cat[it['provenance']['problem_id']]['lean_statement_file']
    st = statement_of(sf, 'main') or ''
    # norm_statement's binder/quantifier regexes can backtrack catastrophically on some long research statements:
    # 5 s guard per statement; on timeout the cluster key is the comment-stripped, whitespace-normalized statement
    # (marked 'ws:' so it never equals an alpha-normalized key), counted as norm_timeout.
    signal.alarm(5)
    try:
        ns = norm_statement(st)
    except _TO:
        ns = 'ws:' + ws(COMMENT.sub(' ', st)); C['norm_timeout'] += 1
    finally:
        signal.alarm(0)
    nsha = h(ns)
    if n_i % 1000 == 0:
        print('ident', n_i, round(time.time() - t0), 's', dict(C), flush=True)
    pre = sf[:sf.find(st.strip()[:40])] if st.strip()[:40] in sf else sf
    nld = len(DEF.findall(pre))
    # problem identity: theorem-only alpha-normal form when `main` depends on no local definition (comparable with v0.6
    # keys); otherwise the whole statement file (comments and imports removed, the per-problem namespace `S_<id>`
    # neutralized, whitespace-normalized) -- two catalogue files with the same theorem text over different local
    # definitions are different problems. Key = norm_sha256 used for parent_id / problem_cluster_id.
    fsn = ws(re.sub(r'S_[A-Za-z0-9_]+', 'S_', re.sub(r'(?m)^[ \t]*import[ \t]+\S+[ \t]*\r?$', '', COMMENT.sub(' ', sf))))
    key = nsha if nld == 0 else h('fs:' + fsn)
    ident[i] = dict(statement=st.strip(), norm_sha256=key, theorem_norm_sha256=nsha, fs_sha256=h(ws(sf)), fs_norm_sha256=h(fsn),
                    n_local_defs=nld, identity='theorem' if nld == 0 else 'statement_file',
                    placeholder_def=bool(PDEF.search(sf)), statement_file_sha256_check=h(sf) == it['statement_file_sha256'])
C['statement_file_digest_mismatch'] = sum(not v['statement_file_sha256_check'] for v in ident.values())

# bound-declaration check on the verified files (decl names from the winning round's decls tables)
declrows = collections.defaultdict(list)
for d in rounds:
    for f in glob.glob(f'{RUN}/{d}/decls-*.parquet'):
        for x in pq.read_table(f).to_pylist():
            if final.get(x['proof_id'], (None,))[0] == d:
                declrows[x['proof_id']].append(x)
ok = {}
for i, (d, r) in final.items():
    if not r.get('ok'):
        C['replay_failed'] += 1; continue
    it = items[i]
    names = [x['decl_name'] for x in declrows[i]]
    mains = [n for n in names if n in ('OMA.solution', 'OMA.disproof')]
    if mains != [it['main_decl']]:
        C['unbound_after_trace'] += 1; continue
    ok[i] = d
C['verified_bound'] = len(ok)

# clusters: uniqueness, v0.6 overlap, ≤ 2 per cluster, exact duplicate replayed code
VC = set()
for p in glob.glob(HO + '/fm02-*/statements.parquet'):
    if 'goedel-v2-v1' in p:
        continue
    VC.update(x for x in pq.read_table(p, columns=['norm_sha256']).column('norm_sha256').to_pylist() if x)
byc = collections.defaultdict(list)
for i in ok:
    byc[ident[i]['norm_sha256']].append(i)
thc = collections.defaultdict(list)
for i in ok:
    thc[ident[i]['theorem_norm_sha256']].append(i)
C['clusters_final_key'] = len(byc); C['clusters_theorem_text'] = len(thc)
C['theorem_text_collisions'] = sum(len(v) > 1 for v in thc.values())
C['theorem_text_collisions_same_normalized_file'] = sum(len({ident[i]['fs_norm_sha256'] for i in v}) < len(v) for v in thc.values() if len(v) > 1)
C['final_key_multi_problem'] = sum(len(v) > 1 for v in byc.values())
C['identity_theorem'] = sum(ident[i]['identity'] == 'theorem' for i in ok); C['identity_statement_file'] = sum(ident[i]['identity'] != 'theorem' for i in ok)
keep, seen_code = {}, set()
for c, L in byc.items():
    if c in VC:
        C['dropped_cluster_in_v06'] += len(L); continue
    n = 0
    for i in sorted(L, key=lambda i: (len(items[i]['code']) - 0, i)):
        if items[i]['replayed_proof_sha256'] in seen_code:
            C['dropped_exact_duplicate_code'] += 1; continue
        if n >= 2:
            C['dropped_cluster_cap'] += 1; continue
        seen_code.add(items[i]['replayed_proof_sha256']); keep[i] = ok[i]; n += 1
C['kept'] = len(keep)

# sealed trace dir
prelude_bytes = {i: len('\n'.join(items[i]['code'].split('\n')[:items[i]['prelude_lines']]).encode()) for i in keep}
for d in rounds:
    tag = d.replace('/', '_')
    for f in sorted(glob.glob(f'{RUN}/{d}/rows-*.parquet')):
        t = pq.read_table(f)
        P = t.column('proof_id').to_pylist(); SL = t.column('start_line').to_pylist(); D = t.column('decl').to_pylist()
        m = [keep.get(p) == d and s > items[p]['prelude_lines'] for p, s in zip(P, SL)]
        C['rows_prelude_dropped'] += sum(keep.get(p) == d and s <= items[p]['prelude_lines'] for p, s in zip(P, SL))
        t = t.filter(pa.array(m))
        if t.num_rows == 0:
            continue
        P = t.column('proof_id').to_pylist(); D = t.column('decl').to_pylist()
        def setc(t, name, vals, typ=None):
            a = pa.array(vals, typ) if typ else pa.array(vals)
            return t.set_column(t.column_names.index(name), name, a) if name in t.column_names else t.append_column(name, a)
        t = setc(t, 'parent_id', ['stmt:' + ident[p]['norm_sha256'][:16] for p in P])
        t = setc(t, 'norm_statement_sha256', [ident[p]['norm_sha256'] for p in P])
        t = setc(t, 'statement_match', [True] * t.num_rows)
        t = setc(t, 'region', ['solution' if dd == items[p]['main_decl'] else 'pre-solution' for p, dd in zip(P, D)])
        t = setc(t, 'region_method', ['bound_main_theorem'] * t.num_rows)
        t = setc(t, 'n_local_defs', [ident[p]['n_local_defs'] for p in P], pa.int64())
        t = setc(t, 'placeholder_def', [ident[p]['placeholder_def'] for p in P])
        t = setc(t, 'subject', [str(items[p]['provenance'].get('problem_source')) for p in P])
        t = setc(t, 'migrated', [bool(items[p]['rewrites']) for p in P])
        t = setc(t, 'migration_note', [items[p].get('migration_note') or '' for p in P])
        t = setc(t, 'proof_origin', ['migrated' if items[p]['rewrites'] else 'upstream' for p in P])
        C['rows_kept'] += t.num_rows; C['rows_solution'] += sum(dd == items[p]['main_decl'] for p, dd in zip(P, D))
        C['sup_chars_kept'] += sum(len(x) + 1 for x in t.column('tactic').to_pylist())
        C['sup_chars_solution'] += sum(len(x) + 1 for x, p, dd in zip(t.column('tactic').to_pylist(), P, D) if dd == items[p]['main_decl'])
        pq.write_table(t, f'{SEAL}/rows-{tag}-{os.path.basename(f)[5:]}', compression='zstd')
    for f in sorted(glob.glob(f'{RUN}/{d}/decls-*.parquet')):
        t = pq.read_table(f); P = t.column('proof_id').to_pylist(); B = t.column('decl_start_byte').to_pylist()
        t = t.filter(pa.array([keep.get(p) == d and (b or 0) >= prelude_bytes[p] for p, b in zip(P, B)]))
        P = t.column('proof_id').to_pylist(); N = t.column('decl_name').to_pylist()
        t = t.set_column(t.column_names.index('is_main'), 'is_main', pa.array([n == items[p]['main_decl'] for p, n in zip(P, N)]))
        t = t.set_column(t.column_names.index('parent_id'), 'parent_id', pa.array(['stmt:' + ident[p]['norm_sha256'][:16] for p in P]))
        if t.num_rows:
            pq.write_table(t, f'{SEAL}/decls-{d.replace("/", "_")}-{os.path.basename(f)[6:]}', compression='zstd')
    for f in sorted(glob.glob(f'{RUN}/{d}/sources-*.parquet')):
        t = pq.read_table(f); t = t.filter(pa.array([keep.get(p) == d for p in t.column('proof_id').to_pylist()]))
        if t.num_rows:
            pq.write_table(t, f'{SEAL}/sources-{d.replace("/", "_")}-{os.path.basename(f)[8:]}', compression='zstd')
with open(SEAL + '/items-0.jsonl', 'w') as fo:
    for i, (d, r) in final.items():
        if r.get('ok') and i not in keep:
            continue          # verified but dropped by binding / cluster rules: accounted in the receipt and seal.json
        fo.write(json.dumps(r, ensure_ascii=False) + '\n')

# main-decl signature span + sha from decls
mainsig = {}
for f in glob.glob(SEAL + '/decls-*.parquet'):
    for x in pq.read_table(f, columns=['proof_id', 'decl_name', 'is_main', 'decl_start_byte', 'decl_end_byte', 'decl_sig_sha256']).to_pylist():
        if x['is_main']:
            mainsig[x['proof_id']] = dict(decl_start_byte=x['decl_start_byte'], decl_end_byte=x['decl_end_byte'], sig_sha256=x['decl_sig_sha256'])

# parents + receipt
seenp = {}
with open(RUN + '/parents.jsonl', 'w') as fp:
    for i in sorted(keep):
        v = ident[i]; pid = 'stmt:' + v['norm_sha256'][:16]
        if pid in seenp:
            continue
        seenp[pid] = 1
        fp.write(json.dumps(dict(parent_id=pid, theorem=items[i]['target'], statement=v['statement'], norm_sha256=v['norm_sha256'],
                                 family_id=items[i]['family_id'], problem_type=str(items[i]['provenance'].get('problem_source')),
                                 fs_sha256=v['fs_sha256'], n_local_defs=v['n_local_defs'], placeholder_def=v['placeholder_def']),
                            ensure_ascii=False) + '\n')
with open(RUN + '/receipt_private.jsonl', 'w') as fr:
    for i in sorted(items):
        it = items[i]; d, r = final.get(i, (None, {}))
        status = ('kept' if i in keep else 'verified_dropped' if i in ok else 'unbound' if r.get('ok') else
                  'failed' if r else 'not_traced')
        fr.write(json.dumps(dict(proof_id=i, status=status, round=d, exception=r.get('exception'),
                                 first_error=(r.get('errors') or [None])[0], main_decl=it['main_decl'], polarity=it['polarity'],
                                 target=it['target'], main_sig=mainsig.get(i), axiom_main_used=False if i in ok else None,
                                 parent_id='stmt:' + ident[i]['norm_sha256'][:16], norm_sha256=ident[i]['norm_sha256'],
                                 fs_sha256=ident[i]['fs_sha256'], identity=ident[i]['identity'], theorem_norm_sha256=ident[i]['theorem_norm_sha256'],
                                 fs_norm_sha256=ident[i]['fs_norm_sha256'], n_local_defs=ident[i]['n_local_defs'], source_revision=it['source_revision'],
                                 catalogue_revision=it['catalogue_revision'], statement_file_sha256=it['statement_file_sha256'],
                                 proof_sha256=it['proof_sha256'], replayed_prelude_sha256=it['replayed_prelude_sha256'],
                                 replayed_proof_sha256=it['replayed_proof_sha256'], rewrites=it.get('rewrites') or [],
                                 provenance=it['provenance']), ensure_ascii=False, default=str) + '\n')
fails = collections.Counter()
for i, (d, r) in final.items():
    if not r.get('ok'):
        fails['exception_' + str(r['exception'])[:20] if r.get('exception') else 'elaboration_error'] += 1
C.update(fails)
json.dump(dict(counts=dict(C), v06_clusters_checked=len(VC)), open(RUN + '/seal.json', 'w'), indent=1)
print(json.dumps(dict(C), indent=1))
