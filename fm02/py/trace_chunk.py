"""Trace one chunk of items with W parallel tracer workers, then atomize and write rows.

usage: trace_chunk.py ITEMS.jsonl TASK_ID N_TASKS WORKERS OUTDIR
Env: FM02_TRACER (exe), FM02_MATHLIB (cwd), FM02_LEAN_PATH (node-local copy), FM02_STALL (s, default 300)
Item-level outcome goes to OUTDIR/items-<task>.jsonl; ATOM rows to OUTDIR/rows-<task>.parquet.
"""
import sys, os, re, json, time, subprocess, collections, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atom import atomize, v11_ok
import hashlib

ITEMS, TASK, NT, W, OUT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
TR, ML = os.environ['FM02_TRACER'], os.environ['FM02_MATHLIB']
STALL = int(os.environ.get('FM02_STALL', '45'))       # per-proof wall limit (s)
GRACE = int(os.environ.get('FM02_GRACE', '60'))       # extra allowance after (re)start for the Mathlib import
TOOLCHAIN = 'leanprover/lean4:v4.37.0-rc2'
MATHLIB = '0c200c9b54fe785fbaeea52be8f47c60245788bc'
TRACER_REV = os.environ.get('FM02_TRACER_REV', 'unknown')
os.makedirs(OUT, exist_ok=True)
tmp = os.environ.get('TMPDIR', '/tmp') + f'/fm02-{TASK}'
os.makedirs(tmp, exist_ok=True)

if os.path.isdir(ITEMS):   # pre-split: ITEMS/chunk-NNNNN.jsonl, one per task
    mine0 = [json.loads(l) for l in open(f'{ITEMS}/chunk-{TASK:05d}.jsonl')]
else:
    mine0 = [json.loads(l) for i, l in enumerate(open(ITEMS)) if i % NT == TASK]
mine = [it for it in mine0 if it.get('statement_match', True) is not False]
n_stmt_mismatch = len(mine0) - len(mine)
# Addendum 9 section 3: native_decide proofs are inadmissible (Lean.ofReduceBool); drop by text prefilter before compiling
n_native = sum('native_decide' in it['code'] for it in mine)
mine = [it for it in mine if 'native_decide' not in it['code']]
byid = {it['id']: it for it in mine}
# split among workers
parts = [mine[w::W] for w in range(W)]


def grow(st):
    """Advance st['off'] over complete lines appended since the last call; return the complete-line count."""
    try:
        with open(st['out'], 'rb') as f:
            f.seek(st['off']); b = f.read()
    except FileNotFoundError:
        return st['n_done']
    k = b.rfind(b'\n')
    if k >= 0:
        st['n_done'] += b[:k + 1].count(b'\n'); st['off'] += k + 1
    return st['n_done']


def truncate_tail(st):
    """Drop an incomplete last line (worker killed mid-write)."""
    with open(st['out'], 'ab') as f:
        f.truncate(st['off'])


procs = {}
state = {}
for w, part in enumerate(parts):
    if not part:
        continue
    inp = f'{tmp}/in-{w}.jsonl'
    with open(inp, 'w') as f:
        for it in part:
            f.write(json.dumps({'id': it['id'], 'code': it['code']}, ensure_ascii=False) + '\n')
    state[w] = dict(inp=inp, out=f'{tmp}/out-{w}.jsonl', n=len(part), done=0, failed=[], restarts=0, off=0, n_done=0)


LEAN_PATH = os.environ['FM02_LEAN_PATH']
ENV = dict(os.environ, LEAN_PATH=LEAN_PATH)


def start(w, skip):
    st = state[w]
    cmd = [TR, 'items', 'Mathlib', st['inp'], st['out'], str(skip)]
    procs[w] = subprocess.Popen(cmd, cwd=ML, env=ENV, stdout=subprocess.DEVNULL, stderr=open(f'{tmp}/err-{w}.log', 'a'),
                                start_new_session=True)
    st['last'] = time.time() + GRACE; st['lastn'] = grow(st)


for w in state:
    start(w, 0)
t0 = time.time()
while procs:
    time.sleep(1)
    for w in list(procs):
        st, p = state[w], procs[w]
        n = grow(st)
        if n != st['lastn']:
            st['lastn'] = n; st['last'] = time.time()
        rc = p.poll()
        stalled = rc is None and time.time() - st['last'] > STALL
        if stalled:
            import signal
            try:
                os.killpg(p.pid, signal.SIGKILL)   # own process group only (start_new_session)
            except ProcessLookupError:
                pass
            p.wait(); rc = -999
        if rc is None:
            continue
        del procs[w]
        n = grow(st); truncate_tail(st)
        if n >= st['n']:
            continue
        # item n crashed or stalled: record it and restart after it
        bad = parts[w][n]['id']
        rec = json.dumps({'id': bad, 'ok': False, 'exception': 'stall' if rc == -999 else f'exit {rc}', 'line_no': n}) + '\n'
        with open(st['out'], 'ab') as f:
            f.write(rec.encode())
        grow(st)
        st['restarts'] += 1
        if n + 1 < st['n']:
            start(w, n + 1)
wall = time.time() - t0

# --- keep the raw tracer output (lets ATOM be re-derived without re-tracing)
import shutil
with open(f'{OUT}/raw-{TASK}.jsonl.zst', 'wb') as fz:
    zp = subprocess.Popen(['zstd', '-q', '-6', '-T2', '-c'], stdin=subprocess.PIPE, stdout=fz)
    for w in state:
        with open(state[w]['out'], 'rb') as fi:
            shutil.copyfileobj(fi, zp.stdin)
    zp.stdin.close(); zp.wait()

# --- atomize
import pyarrow as pa, pyarrow.parquet as pq
C = collections.Counter(); rows = collections.defaultdict(list)
srcs = collections.defaultdict(list); decls = collections.defaultdict(list)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def slice_bytes(b, sp):
    if not sp:
        return None
    return b[sp[0]['byte']:sp[1]['byte']]

fitems = open(f'{OUT}/items-{TASK}.jsonl', 'w')
for w in state:
    for line in open(state[w]['out']):
        try:
            r = json.loads(line)
        except ValueError:
            C['partial_line'] += 1; continue
        it = byid.get(r['id'])
        if it is None:
            continue
        C['items'] += 1
        ok = bool(r.get('ok'))
        rec = dict(id=r['id'], ok=ok, ms=r.get('ms'), n_errors=r.get('n_errors'), exception=r.get('exception'),
                   errors=[e.get('msg', '')[:200] for e in (r.get('errors') or [])][:2],
                   bad_axioms=sorted({a for d in (r.get('decls') or []) for a in d.get('bad_axioms', [])}))
        if not ok:
            C['fail'] += 1
            if r.get('exception'):
                C['fail_' + r['exception'].split()[0][:20]] += 1
            elif rec['bad_axioms']:
                C['fail_axioms'] += 1
            elif not r.get('decls'):
                C['fail_nodecl'] += 1
            else:
                C['fail_error'] += 1
            fitems.write(json.dumps(rec, ensure_ascii=False) + '\n'); continue
        C['pass'] += 1
        steps = r['steps']
        A, AC = atomize(steps)
        C.update({'atom.' + k: v for k, v in AC.items()})
        rec['atom_rows'] = len(A)
        fitems.write(json.dumps(rec, ensure_ascii=False) + '\n')
        main = it.get('theorem')
        code_b = it['code'].encode()
        srcs['proof_id'].append(it['id']); srcs['code'].append(it['code']); srcs['sha256'].append(sha(code_b))
        srcs['source'].append(it['source']); srcs['source_revision'].append(it['source_revision'])
        dinfo = {}
        for cm in r.get('cmds') or []:
            if not cm or not cm.get('decl_name'):
                continue
            sig = slice_bytes(code_b, cm.get('sig_span')); val = slice_bytes(code_b, cm.get('val_span'))
            d = dict(decl_kind=cm.get('decl_kind'), decl_span=cm.get('decl_span'),
                     decl_sig_sha256=sha(re.sub(rb'\s+', b' ', sig).strip()) if sig is not None else None,
                     decl_body_sha256=sha(re.sub(rb'\s+', b' ', val).strip()) if val is not None else None)
            dinfo[cm['decl_name']] = d
            decls['proof_id'].append(it['id']); decls['parent_id'].append(it['parent_id'])
            decls['decl_name'].append(cm['decl_name']); decls['decl_kind'].append(d['decl_kind'])
            decls['is_main'].append(cm['decl_name'] == main)
            decls['decl_start_byte'].append(cm['decl_span'][0]['byte'] if cm.get('decl_span') else None)
            decls['decl_end_byte'].append(cm['decl_span'][1]['byte'] if cm.get('decl_span') else None)
            decls['decl_sig_sha256'].append(d['decl_sig_sha256']); decls['decl_body_sha256'].append(d['decl_body_sha256'])
        for st, cls, tac, p1 in A:
            d = dinfo.get(st['decl'], {})
            ok11, why = v11_ok(st, cls, tac)
            if not ok11:
                C['v11_drop_' + why] += 1
            rows['atom_v11'].append(ok11); rows['pilot1_keep'].append(p1)
            C['pilot1_keep_' + str(p1)] += 1
            rows['is_original'].append(st['original']); rows['is_substantive'].append(st.get('substantive'))
            rows['used_constants'].append(st.get('used_constants') or [])
            rows['decl_kind'].append(d.get('decl_kind'))
            rows['decl_start_byte'].append(d['decl_span'][0]['byte'] if d.get('decl_span') else None)
            rows['decl_end_byte'].append(d['decl_span'][1]['byte'] if d.get('decl_span') else None)
            rows['decl_sig_sha256'].append(d.get('decl_sig_sha256')); rows['decl_body_sha256'].append(d.get('decl_body_sha256'))
            rows['ordinal'].append(st['ord'])
            rows['source'].append(it['source']); rows['source_revision'].append(it['source_revision'])
            rows['source_licence'].append(it['source_licence']); rows['parent_id'].append(it['parent_id'])
            rows['family_id'].append(it['family_id']); rows['family_method'].append(it['family_method'])
            rows['proof_id'].append(it['id']); rows['file'].append(it['id'] + '.lean'); rows['decl'].append(st['decl'])
            rows['start_line'].append(st['start']['line']); rows['start_col'].append(st['start']['column'])
            rows['end_line'].append(st['end']['line']); rows['end_col'].append(st['end']['column'])
            rows['start_byte'].append(st['start']['byte']); rows['end_byte'].append(st['end']['byte'])
            rows['kind'].append(st['kind']); rows['atom_class'].append(cls); rows['tactic'].append(tac)
            rows['tactic_source'].append(st['text'])
            rows['goals_before'].append(st['goals_before']); rows['goals_after'].append(st['goals_after'])
            region = 'solution' if (main and st['decl'] == main) else 'pre-solution'
            rows['region'].append(region); rows['region_method'].append('elaborated_decl_name')
            rows['toolchain'].append(TOOLCHAIN); rows['mathlib_rev'].append(MATHLIB)
            rows['proof_origin'].append('migrated' if it.get('migrated') else 'upstream')
            rows['migrated'].append(bool(it.get('migrated', False))); rows['migration_note'].append(it.get('migration_note', ''))
            rows['tracer_rev'].append(TRACER_REV)
            rows['norm_statement_sha256'].append(it.get('norm_statement_sha256', ''))
            rows['statement_match'].append(it.get('statement_match'))
            rows['subject'].append(it.get('subject'))
            C['region_' + region] += 1
            g = '\n'.join(st['goals_before'])
            C['sup_chars'] += len(tac) + 1; C['total_chars'] += len(g) + len(tac)
            for L in (1200, 2400, 4096):
                if len(g) > L:
                    C[f'state_gt{L}'] += 1
fitems.close()
if rows:
    pq.write_table(pa.table(dict(rows)), f'{OUT}/rows-{TASK}.parquet', compression='zstd')
if srcs:
    pq.write_table(pa.table(dict(srcs)), f'{OUT}/sources-{TASK}.parquet', compression='zstd')
if decls:
    pq.write_table(pa.table(dict(decls)), f'{OUT}/decls-{TASK}.parquet', compression='zstd')
C['skip_statement_mismatch'] = n_stmt_mismatch; C['skip_native_decide'] = n_native; C['wall_s'] = int(wall); C['restarts'] = sum(s['restarts'] for s in state.values())
json.dump(dict(C), open(f'{OUT}/stats-{TASK}.json', 'w'), indent=1)
print(json.dumps(dict(C)))
