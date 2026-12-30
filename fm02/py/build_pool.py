"""Statement pool for the searched-proof lane (recipe Addendum 7): statements with no released proof in any FormalMath-02 source.

usage: build_pool.py OUTDIR WORKBOOK_JSON GOEDEL_PSET_DIR PROVEN_ITEMS.jsonl [PROVEN_ITEMS.jsonl ...]
A statement is "proven" if its alpha-normalized statement hash (fm02/py/normalize.py) occurs in any released-proof item file,
whether or not that proof verifies on 4.37 (strict reading: search only where no released proof exists).
Pool entries are deduplicated by normalized statement (one per cluster). Writes OUTDIR/pool.jsonl, OUTDIR/pool_stats.json,
and OUTDIR/pilot.jsonl (deterministic sample: 400 Workbook-origin + 400 Goedel-Pset-only clusters)."""
import sys, os, re, json, glob, hashlib, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of, norm_statement, h
import pyarrow.parquet as pq

OUT, WB, GP, PROVEN = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
os.makedirs(OUT, exist_ok=True)
WB_REV = 'hf:internlm/Lean-Workbook (snapshot in src/lean-workbook)'
GP_REV = 'hf:Goedel-LM/Goedel-Pset-v1@79fc4fbe87b4c694a941bc63ad92dc38d39d41db'
HDR = 'import Mathlib\nimport Aesop\n\nset_option maxHeartbeats 400000\n\nopen BigOperators Real Nat Topology Rat\n\n'
C = collections.Counter()

proven = set()
for f in PROVEN:
    for l in open(f):
        i = l.find('"norm_statement_sha256": "')
        if i >= 0:
            proven.add(l[i + 26:i + 26 + 64])
C['proven_clusters'] = len(proven)

pool = {}                      # norm sha -> entry
srcs = collections.defaultdict(set)


def add(src, pid, name, full_code, stmt):
    ns = norm_statement(stmt); k = h(ns)
    srcs[k].add(src)
    if k in proven:
        C[f'{src}_has_released_proof'] += 1; return
    C[f'{src}_unproved'] += 1
    if k not in pool:
        pool[k] = dict(pool_id=f'pool:{k[:16]}', norm_statement_sha256=k, origin=src, origin_id=pid, theorem=name, code=full_code)


wb = json.load(open(WB))
for i, r in enumerate(wb):
    fs = r.get('formal_statement') or ''
    m = re.search(r'(?m)^\s*(?:theorem|lemma)\s+(\S+)', fs)
    if not m:
        C['wb_no_theorem'] += 1; continue
    C['wb_statements'] += 1
    st = statement_of(fs, m.group(1)) or ''
    code = HDR + st.strip() + ' := by\n  sorry\n'
    add('workbook', f"wb:{i}", m.group(1), code, st)
for f in sorted(glob.glob(GP + '/train-*.parquet')):
    t = pq.read_table(f, columns=['problem_id', 'formal_statement'])
    for pid, fs in zip(t.column('problem_id').to_pylist(), t.column('formal_statement').to_pylist()):
        m = re.search(r'(?m)^\s*(?:theorem|lemma)\s+(\S+)', fs or '')
        if not m:
            C['gp_no_theorem'] += 1; continue
        C['gp_statements'] += 1
        st = statement_of(fs, m.group(1)) or ''
        pre = fs[:fs.find(m.group(0))] if m.group(0) in fs else ''
        pre = re.sub(r'set_option\s+maxHeartbeats\s+0\b', 'set_option maxHeartbeats 400000', pre)
        code = pre + st.strip() + ' := by\n  sorry\n'
        add('goedel_pset', pid, m.group(1), code, st)
for k, e in pool.items():
    e['in_sources'] = sorted(srcs[k])
C['pool_clusters'] = len(pool)
C['pool_from_workbook'] = sum('workbook' in e['in_sources'] for e in pool.values())
C['pool_goedel_pset_only'] = sum(e['in_sources'] == ['goedel_pset'] for e in pool.values())
C['clusters_in_both_wb_and_gp'] = sum(len(v) > 1 for v in srcs.values())
with open(f'{OUT}/pool.jsonl', 'w') as fo:
    for e in pool.values():
        fo.write(json.dumps(e, ensure_ascii=False) + '\n')
# deterministic pilot sample
key = lambda e: hashlib.sha256(('pilot1:' + e['pool_id']).encode()).hexdigest()
wbp = sorted((e for e in pool.values() if 'workbook' in e['in_sources']), key=key)[:400]
gpp = sorted((e for e in pool.values() if e['in_sources'] == ['goedel_pset']), key=key)[:400]
with open(f'{OUT}/pilot.jsonl', 'w') as fo:
    for e in wbp + gpp:
        fo.write(json.dumps(e, ensure_ascii=False) + '\n')
C['pilot'] = len(wbp) + len(gpp)
json.dump(dict(C, workbook_rev=WB_REV, goedel_pset_rev=GP_REV), open(f'{OUT}/pool_stats.json', 'w'), indent=1)
print(json.dumps(C, indent=1))
