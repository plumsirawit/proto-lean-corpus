"""Supply-survey pilot evaluation (aggregates only).

usage: survey_eval.py OUT.json SURVEY_DIR TRACE_ROOT
Per source: pass rate overall and by flag (novel / in_pool / in_released / padded), ATOM rows and supervised chars per
verified proof, unique supervised chars, verified novel clusters, core-hours per 1,000 attempts."""
import sys, json, glob, collections, hashlib
import pyarrow.parquet as pq
OUT, D, T = sys.argv[1:4]; res = {}
for s in ('lwm', 'stp', 'leanabell'):
    flags = {}
    for l in open(f'{D}/{s}/chunks/chunk-00000.jsonl'):
        it = json.loads(l); flags[it['id']] = it
    ok = {}
    for f in glob.glob(f'{T}/trace-{s}/items-*.jsonl'):
        for l in open(f):
            r = json.loads(l); ok[r['id']] = bool(r.get('ok'))
    st = json.load(open(f'{T}/trace-{s}/stats-0.json'))
    sup = collections.Counter(); nrows = collections.Counter(); keys = set(); usup = 0
    for f in glob.glob(f'{T}/trace-{s}/rows-*.parquet'):
        t = pq.read_table(f, columns=['proof_id', 'goals_before', 'tactic'])
        for pid, g, tac in zip(*(t.column(c).to_pylist() for c in ('proof_id', 'goals_before', 'tactic'))):
            n = len(tac) + 1; sup[pid] += n; nrows[pid] += 1
            k = hashlib.blake2b(json.dumps([g, tac], ensure_ascii=False).encode(), digest_size=8).digest()
            if k not in keys: keys.add(k); usup += n
    att = [i for i in flags if i in ok]; ver = [i for i in att if ok[i]]
    R = dict(attempted=len(att), verified=len(ver), pass_rate=round(len(ver) / max(len(att), 1), 4),
             skipped_by_prefilter=len(flags) - len(att), rows_per_proof=round(sum(nrows[i] for i in ver) / max(len(ver), 1), 1),
             sup_per_proof=round(sum(sup[i] for i in ver) / max(len(ver), 1)), sup_chars=sum(sup[i] for i in ver), unique_sup_chars=usup,
             core_h_per_1k=round(st.get('wall_s', 0) * 8 / 3600 / max(len(att), 1) * 1000, 2),
             verified_novel_clusters=len({flags[i]['norm_statement_sha256'] for i in ver if flags[i]['novel']}),
             verified_pool_clusters=len({flags[i]['norm_statement_sha256'] for i in ver if flags[i]['in_pool']}))
    for fl in ('novel', 'in_pool', 'in_released', 'padded'):
        a = [i for i in att if flags[i][fl]]; v = [i for i in a if ok[i]]
        R[f'{fl}_attempted'] = len(a); R[f'{fl}_pass_rate'] = round(len(v) / max(len(a), 1), 4)
        R[f'{fl}_sup_per_proof'] = round(sum(sup[i] for i in v) / max(len(v), 1))
    subj = collections.defaultdict(lambda: [0, 0])
    for i in att:
        subj[flags[i]['subject']][0] += 1; subj[flags[i]['subject']][1] += ok[i]
    R['by_subject'] = {k: dict(attempted=a, pass_rate=round(v / max(a, 1), 3)) for k, (a, v) in sorted(subj.items(), key=lambda x: -x[1][0])[:8]}
    res[s] = R; print(s, json.dumps(R), flush=True)
json.dump(res, open(OUT, 'w'), indent=1)
