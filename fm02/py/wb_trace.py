"""Wave B trace runner: `fm02trace file` per item (library modules keep their own header / module-system imports).

usage: wb_trace.py ITEMS.jsonl OUTDIR WORKERS [TAG]
Each item's code is written to $TMPDIR/wbfiles/<module path>.lean and traced with the module's own header, against
LEAN_PATH = FM02_LEAN_PATH (backported library build + Mathlib env).  Writes OUTDIR/raw-<TAG>.jsonl.zst with the tracer
JSON plus id, ok, ms (same record shape as trace_chunk, so v07_pilot.linearize and v07.compare read it unchanged).
ok = no header or command errors, at least one declaration, and no declaration with a disallowed axiom.
Env: FM02_TRACER (binary), FM02_LEAN_PATH, FM02_STALL (seconds per file, default 1800).
"""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

items_path, out, W = sys.argv[1], sys.argv[2], int(sys.argv[3]); TAG = sys.argv[4] if len(sys.argv) > 4 else '0'
TR, STALL = os.environ['FM02_TRACER'], int(os.environ.get('FM02_STALL', '1800'))
ENV = dict(os.environ, LEAN_PATH=os.environ['FM02_LEAN_PATH'])
root = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'wbfiles'); os.makedirs(out, exist_ok=True)
items = [json.loads(l) for l in open(items_path)]


def run(it):
    mod = it.get('module_name') or it['id'].split(':')[-1].removesuffix('#flat')
    rel = mod.replace('.', '/') + '.lean'
    tag = 'flat' if it['id'].endswith('#flat') else 'orig'
    f = os.path.join(root, tag, rel); os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, 'w', encoding='utf-8').write(it['code'])
    o = f[:-5] + '.json'
    t0 = time.time()
    try:
        p = subprocess.run([TR, 'file', f, o, it['id']], env=ENV, capture_output=True, text=True, timeout=STALL,
                           cwd=os.path.join(root, tag))
        r = json.load(open(o)) if os.path.exists(o) else {'exception': f'exit {p.returncode}: {p.stderr[-300:]}'}
    except subprocess.TimeoutExpired:
        r = {'exception': 'stall'}
    r['id'] = it['id']; r['ms'] = int((time.time() - t0) * 1000)
    decls = r.get('decls') or []
    r['ok'] = ('exception' not in r and r.get('n_errors') == 0 and r.get('n_header_errors') == 0 and bool(decls)
               and all(not d.get('bad_axioms') for d in decls))
    return r


t0 = time.time()
with ThreadPoolExecutor(W) as ex:
    res = list(ex.map(run, items))
with open(f'{out}/raw-{TAG}.jsonl.zst', 'wb') as fz:
    zp = subprocess.Popen(['zstd', '-q', '-6', '-c'], stdin=subprocess.PIPE, stdout=fz)
    for r in res:
        zp.stdin.write((json.dumps(r, ensure_ascii=False) + '\n').encode())
    zp.stdin.close(); zp.wait()
S = dict(items=len(res), ok=sum(r['ok'] for r in res), wall_s=round(time.time() - t0), core_ms=sum(r['ms'] for r in res),
         failed=[(r['id'], r.get('exception') or r.get('errors', [])[:1]) for r in res if not r['ok']][:20])
json.dump(S, open(f'{out}/trace-{TAG}.json', 'w'), indent=1)
print(json.dumps(S, indent=1))
