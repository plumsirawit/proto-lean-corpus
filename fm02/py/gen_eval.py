"""Searched-lane pilot evaluation (aggregates only).

usage: gen_eval.py OUT.json GEN_DIR
Candidate pass rate on 4.37, statements with >= 1 verified proof (pass@K) overall and by origin (workbook / goedel_pset),
supervised chars per verified proof, text-level vacuity flags of proved statements (as prep_lanes.vac), GPU-hours per 10k statements."""
import sys, os, re, json, glob, collections
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of
OUT, G = sys.argv[1:3]
ws = lambda s: re.sub(r'\s+', ' ', s or '').strip()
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
items = {json.loads(l)['id']: json.loads(l) for l in open(f'{G}/items.jsonl')}
ok = {}
for f in glob.glob(f'{G}/trace/items-*.jsonl'):
    for l in open(f):
        r = json.loads(l); ok[r['id']] = bool(r.get('ok'))
sup = collections.Counter()
for f in glob.glob(f'{G}/trace/rows-*.parquet'):
    t = pq.read_table(f, columns=['proof_id', 'tactic'])
    for pid, tac in zip(t.column('proof_id').to_pylist(), t.column('tactic').to_pylist()): sup[pid] += len(tac) + 1
gs = json.load(open(f'{G}/gen_stats.json')); st = json.load(open(glob.glob(f'{G}/trace/stats-*.json')[0]))
ver = [i for i in ok if ok[i]]
by = collections.defaultdict(lambda: [set(), set()])
for i, it in items.items():
    by[it['subject']][0].add(it['parent_id'])
    if ok.get(i): by[it['subject']][1].add(it['parent_id'])
proved = {items[i]['parent_id']: items[i] for i in ver}
vf = collections.Counter(f for it in proved.values() for f in vac(statement_of(it['code'], it['theorem']) or ''))
n_st = gs['statements']; half = n_st // 2
res = dict(statements=n_st, k=gs['k'], samples=gs['samples'], candidates=gs['candidates'], attempted=len(ok), verified=len(ver),
           candidate_pass_rate=round(len(ver) / max(len(ok), 1), 4), statements_proved=len(proved),
           pass_at_k=round(len(proved) / n_st, 4),
           by_origin={k: dict(statements=half, proved=len(v[1]), pass_at_k=round(len(v[1]) / half, 4)) for k, v in by.items()},
           sup_per_verified_proof=round(sum(sup[i] for i in ver) / max(len(ver), 1)), sup_chars_verified=sum(sup[i] for i in ver),
           vacuity_flags_proved=dict(vf), gen_tokens_per_sample=round(gs['gen_tokens'] / gs['samples']), gen_tokens_per_s=gs['gen_tokens_per_s'],
           gpu_h_per_10k_statements=round(1e4 / n_st * (gs['gen_s'] + gs['load_s']) / 3600, 1), lean_core_h=round(st.get('wall_s', 0) * 8 / 3600, 2),
           lean_core_h_per_10k_statements=round(1e4 / n_st * st.get('wall_s', 0) * 8 / 3600, 1),
           fail_stall=st.get('fail_stall', 0), fail_axioms=st.get('fail_axioms', 0), skip_native_decide=st.get('skip_native_decide', 0))
json.dump(res, open(OUT, 'w'), indent=1); print(json.dumps(res, indent=1))
