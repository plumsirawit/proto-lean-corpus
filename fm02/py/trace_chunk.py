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

# --- atomize (skipped with FM02_RAW_ONLY=1: v0.7 cold replay needs only the raw tracer output)
if os.environ.get('FM02_RAW_ONLY') == '1':
    json.dump({'wall_s': int(wall), 'restarts': sum(s['restarts'] for s in state.values()), 'raw_only': True,
               'skip_statement_mismatch': n_stmt_mismatch, 'skip_native_decide': n_native},
              open(f'{OUT}/stats-{TASK}.json', 'w'), indent=1)
    sys.exit(0)
import postproc
lines = (l for w in state for l in open(state[w]['out']))
C = postproc.run(lines, byid, OUT, TASK, TRACER_REV, os.environ.get('FM02_ATOM_REV', TRACER_REV))
C['skip_statement_mismatch'] = n_stmt_mismatch; C['skip_native_decide'] = n_native; C['wall_s'] = int(wall); C['restarts'] = sum(s['restarts'] for s in state.values())
json.dump(dict(C), open(f'{OUT}/stats-{TASK}.json', 'w'), indent=1)
print(json.dumps(dict(C)))
