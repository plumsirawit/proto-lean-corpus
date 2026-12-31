"""v0.6.1 survey, second pass (metadata + viewer samples only): for a shortlist of HF Lean proof datasets, read the dataset card
(README, licence and Lean-version hints), the dataset-viewer schema, and the viewer's first rows (<= 100 rows per config/split,
no bulk download). From the sample: share of rows holding a Lean theorem with a proof, mean code length, and the share of
sampled statements whose alpha-normalized statement cluster is already in FM02's verified supply or in the searched pool.

usage: survey_cards.py OUT.json"""
import sys, os, re, json, glob, time, urllib.request, urllib.parse, urllib.error
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of, norm_statement, h
OUT = sys.argv[1]; R = os.environ['R']
TOK = None
for p in [os.environ.get('HF_HOME', '') + '/token', os.path.expanduser('~/.cache/huggingface/token')]:
    if p and os.path.exists(p): TOK = open(p).read().strip(); break
def get(url, raw=False, auth=True):
    for a in range(3):
        try:
            rq = urllib.request.Request(url, headers={'User-Agent': 'fm02-survey/0.1', **({'Authorization': 'Bearer ' + TOK} if TOK and auth else {})})
            with urllib.request.urlopen(rq, timeout=90) as r:
                b = r.read(400000); return b.decode('utf-8', 'replace') if raw else json.loads(b)
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 403, 404, 422, 501): return None
            time.sleep(3 + 3 * a)
        except Exception: time.sleep(3 + 3 * a)
    return None
SHORT = ['stoney0062/Leanabell-Prover-Traindata-SFT', 'kfdong/STP_Lean', 'kfdong/STP_Lean_SFT', 'internlm/Lean-Github',
 'MathCorpus/lean-source', 'davinci-prover/agentic-prover-midtrain', 'formalmathatepfl/sft_classic', 'formalmathatepfl/feedback_data_training',
 'formalmathatepfl/sft-one_shot-cleaned', 'formalmathatepfl/ape_training', 'formalmathatepfl/rl_data', 'formalmathatepfl/reasoning_data',
 'EPFL-LARA/lean-compiler-training-corpus', 'EPFL-LARA/lean-world-model-cpt', 'EPFL-LARA/lean-world-model-reasoning-sft',
 'charliemeyer2000/ai4math-lean', 'ricdomolm/numinamath-LEAN-trajs-850k', 'robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1',
 'humanize-prover/proofs-public', 'cobordism/lean-sft-1.6m', 'openbmb/FormalVerse', 'HyperCactus0/LeanTransitionCorpus',
 'AperLumen/theorem-proving-corpus', 'Omega-Factory/deepmind-formal-conjectures-verified', 'CalebManning/lean-progress-data',
 'ScalableMath/Lean-STaR-plus', 'ScalableMath/Lean-STaR-base', 'FrenzyMath/Herald_proofs', 'deepseek-ai/DeepSeek-Prover-V1',
 'Cartinoe5930/prover_dropna', 'BitZone910/theorem_math', 'erbacher/LeanRank-data', 'uw-math-ai/APRIL', 'Publicus/autoformalization-artifacts',
 'mathlib-initiative/mathlib-tactics', 'viai957/lean-prover-data', 'Left-To-Solve/lean-proofs', 'paulibo/lean-proof-compression',
 'iiis-lean/NuminaMath-LEAN-Sol', 'iiis-lean/NuminaMath-LEAN-Proof-Artifacts', 'EmpyreanAether/goedel-v2-lean4-curriculum',
 'xl-zhao/formal_proof_v3_iter3', 'QYyyyyyyy/formal6_merged', 'Cartinoe5930/DeepSeek-Prover-V2-generation', 'totolerigolo/lean4-sft-dataset',
 'Slim205/STP_Lean_SFT_workbook_only', 'pkuAI4M/Lean_github_formal_only_1119', 'formalmathatepfl/qwen3-classic-rl-distl',
 'stepfun-ai/StepFun-Formalizer-Training', 'AI-MO/Kimina-Prover-Promptset', 'stoney0062/Leanabell-Prover-Formal-Statement',
 'FrenzyMath/Herald_statements', 'phanerozoic/Lean4-Mathlib', 'adamtopaz/tauceti-lean-graph', 'schordingerzhu/lean-mathlib-hashmap']
VC = set()
for p in glob.glob(R + '/handoff/fm02-*/statements.parquet'):
    if 'goedel-v2-v1' in p: continue
    VC.update(x for x in pq.read_table(p, columns=['norm_sha256']).column('norm_sha256').to_pylist() if x)
POOL = set()
for l in open(R + '/work/search/pool.jsonl'):
    i = l.find('"norm_statement_sha256": "'); POOL.add(l[i + 26:i + 90])
BLOCK = re.compile(r'```lean4?\s*\n(.*?)```', re.S)
NAME = re.compile(r'(?m)^\s*(?:theorem|lemma)\s+([^\s(:{\[]+)')
def lean_of(row):
    best = None
    for v in row.values():
        if isinstance(v, (list, dict)): v = json.dumps(v, ensure_ascii=False)
        if not isinstance(v, str) or 'theorem' not in v and 'lemma' not in v: continue
        for c in (BLOCK.findall(v) or [v]):
            if NAME.search(c) and ':=' in c and (best is None or len(c) > len(best)): best = c
    return best
res = {}
for rid in SHORT:
    info = get(f'https://huggingface.co/api/datasets/{rid}') or {}
    sha = info.get('sha'); d = dict(sha=sha)
    card = get(f'https://huggingface.co/datasets/{rid}/resolve/{sha or "main"}/README.md', raw=True) or ''
    d['card_licence'] = (info.get('cardData') or {}).get('license')
    d['card_licence_lines'] = [ln.strip()[:160] for ln in card.split('\n') if re.search(r'(?i)licen[cs]e', ln)][:4]
    d['lean_version_hints'] = sorted(set(re.findall(r'(?i)(?:lean(?:4| 4|-toolchain)?[^\n]{0,20}?v?4\.\d+(?:\.\d+)?(?:-rc\d)?|mathlib[^\n]{0,30}?[0-9a-f]{7,40})', card)))[:6]
    d['card_mentions'] = sorted({w for w in ('minif2f', 'putnam', 'proofnet', 'formalmath', 'distill', 'deepseek', 'kimina', 'goedel', 'numina', 'workbook',
                                          'mathlib', 'github', 'synthetic', 'o3', 'gpt', 'claude', 'gemini', 'qwen', 'terms of use', 'non-commercial') if w in card.lower()})
    inf = get('https://datasets-server.huggingface.co/info?dataset=' + urllib.parse.quote(rid), auth=False) or {}
    cfgs = list((inf.get('dataset_info') or {}).items())
    d['configs'] = [(c, sorted((v.get('splits') or {}).keys()), {s: x.get('num_examples') for s, x in (v.get('splits') or {}).items()}) for c, v in cfgs][:6]
    d['features'] = sorted(((cfgs[0][1].get('features') or {}).keys()) if cfgs else [])[:30]
    smp = dict(rows=0, with_lean=0, code_chars=0, in_supply=0, in_pool=0, novel=0, statements=0)
    for c, v in cfgs[:2]:
        sp = next(iter(v.get('splits') or {}), None)
        if not sp: continue
        fr = get('https://datasets-server.huggingface.co/first-rows?' + urllib.parse.urlencode(dict(dataset=rid, config=c, split=sp)), auth=False) or {}
        for r in fr.get('rows', [])[:100]:
            smp['rows'] += 1; code = lean_of(r.get('row') or {})
            if not code: continue
            smp['with_lean'] += 1; smp['code_chars'] += len(code)
            m = NAME.search(code); st = statement_of(code, m.group(1)) if m else None
            if not st: continue
            k = h(norm_statement(st)); smp['statements'] += 1
            if k in VC: smp['in_supply'] += 1
            elif k in POOL: smp['in_pool'] += 1
            else: smp['novel'] += 1
    d['sample'] = smp
    res[rid] = d; print(rid, json.dumps(smp), d['card_licence'], d['lean_version_hints'][:2], flush=True)
json.dump(res, open(OUT, 'w'), indent=1)
