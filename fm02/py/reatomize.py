"""Re-derive item outcomes and ATOM rows from saved raw tracer output (raw-<task>.jsonl.zst), with the current atom.py.

usage: reatomize.py ITEMS NT RAWDIR OUTDIR TRACER_REV_MAP.json [TASK ...]
TRACER_REV_MAP: {"<task>": "<tracer rev that produced raw-<task>>", ...}; FM02_ATOM_REV names the atom.py rev.
Synthetic (non-original) steps from older tracer revs are dropped, matching the current tracer.
"""
import sys, os, json, subprocess, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import postproc

ITEMS, NT, RAW, OUT, MAP = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
revs = json.load(open(MAP))
tasks = [int(t) for t in sys.argv[6:]] or sorted(int(t) for t in revs)
ATOM_REV = os.environ['FM02_ATOM_REV']
os.makedirs(OUT, exist_ok=True)
allitems = None if os.path.isdir(ITEMS) else [l for l in open(ITEMS)]
for T in tasks:
    raw = f'{RAW}/raw-{T}.jsonl.zst'
    if not os.path.exists(raw):
        print('missing', raw); continue
    if allitems is None:
        mine0 = [json.loads(l) for l in open(f'{ITEMS}/chunk-{T:05d}.jsonl')]
    else:
        mine0 = [json.loads(l) for i, l in enumerate(allitems) if i % NT == T]
    mine = [it for it in mine0 if it.get('statement_match', True) is not False and 'native_decide' not in it['code']]
    byid = {it['id']: it for it in mine}
    p = subprocess.Popen(['zstd', '-dc', '-T2', raw], stdout=subprocess.PIPE)
    C = postproc.run(io.TextIOWrapper(p.stdout, encoding='utf-8'), byid, OUT, T, revs[str(T)], ATOM_REV)
    p.wait()
    old = {}
    if os.path.exists(f'{RAW}/stats-{T}.json'):
        old = json.load(open(f'{RAW}/stats-{T}.json'))
    for k in ('skip_statement_mismatch', 'skip_native_decide', 'wall_s', 'restarts'):
        if k in old:
            C[k] = old[k]
    C['reatomized_from'] = raw; C['tracer_rev'] = revs[str(T)]; C['atom_rev'] = ATOM_REV
    json.dump(dict(C), open(f'{OUT}/stats-{T}.json', 'w'), indent=1)
    print(T, C['items'], C['pass'], sum(v for k, v in C.items() if k == 'sup_chars'))
