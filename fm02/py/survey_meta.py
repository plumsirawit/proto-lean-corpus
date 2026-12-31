"""v0.6.1 supply survey, metadata only (no data download): Hugging Face Hub API + dataset-viewer sizes for Lean 4 proof
datasets, and GitHub API (via gh) for Mathlib-ecosystem libraries: pinned rev, licence, toolchain, .lean file count/bytes.

usage: survey_meta.py OUT.json
Network: HF /api/datasets (discovery search + named candidates), datasets-server /size, GitHub repos/commits/contents/trees.
Reads the HF token file only to authenticate (never printed). Nothing is downloaded beyond JSON metadata and lean-toolchain."""
import sys, os, json, time, base64, subprocess, urllib.request, urllib.parse, urllib.error
OUT = sys.argv[1]
TOK = None
for p in [os.environ.get('HF_HOME', '') + '/token', os.path.expanduser('~/.cache/huggingface/token')]:
    if p and os.path.exists(p): TOK = open(p).read().strip(); break

def get(url, auth=True):
    for a in range(3):
        try:
            rq = urllib.request.Request(url, headers={'User-Agent': 'fm02-survey/0.1', **({'Authorization': 'Bearer ' + TOK} if TOK and auth else {})})
            with urllib.request.urlopen(rq, timeout=60) as r: return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 404): return {'_error': e.code}
            time.sleep(2 + 3 * a)
        except Exception as e:
            err = str(e)[:120]; time.sleep(2 + 3 * a)
    return {'_error': 'network'}

HF_NAMED = [
 # already in v0.6 (for reference / revision drift)
 'internlm/Lean-Workbook', 'Goedel-LM/SFT_dataset_v2', 'Goedel-LM/Goedel-Pset-v1', 'Goedel-LM/Lean-workbook-proofs', 'AI-MO/NuminaMath-LEAN',
 'kfdong/STP_Lean_0320', 'EPFL-LARA/lean-world-model-sft', 'nvidia/Nemotron-Math-Proofs-v1',
 # candidates
 'internlm/Lean-Github', 'kfdong/STP_Lean', 'kfdong/STP_Lean_SFT', 'stoney0062/Leanabell-Prover-Traindata-SFT',
 'stoney0062/Leanabell-Prover-Traindata-RL', 'uw-math-ai/APRIL', 'formalmathatepfl/solved_problems_finetuning_iter1',
 'deepseek-ai/DeepSeek-Prover-V1', 'ScalableMath/Lean-STaR-base', 'ScalableMath/Lean-STaR-plus', 'FrenzyMath/Herald_proofs',
 'FrenzyMath/Herald_statements', 'l3lab/ntp-mathlib', 'l3lab/ntp-mathlib-instruct-st', 'l3lab/ntp-mathlib-instruct-context',
 'kaiyuy/leandojo-lean4-tactics', 'tasksource/leandojo', 'AI-MO/Kimina-Prover-Promptset', 'AI-MO/NuminaMath-LEAN-solutions',
 'Goedel-LM/Goedel-Pset-v1-solved', 'Goedel-LM/Lean-workbook-proofs-v2', 'Goedel-LM/MathOlympiadBench', 'bytedance-research/BFS-Prover-V2-data',
 'ByteDance-Seed/Seed-Prover', 'SphereLab/FormalMATH-All', 'SphereLab/FormalMATH-Lite', 'PAug/ProofAug', 'ChristianZ97/lean4-sft',
 'MaxwellJryao/lean4_proofs', 'cat-searcher/minif2f-lean4', 'AI-MO/minif2f_test', 'hoskinson-center/proofnet', 'amitayusht/PutnamBench',
 'Lean-Github/Lean-Github', 'RickyDeSkywalker/Lean4-proofs', 'Vivacem/Lean4-Proof', 'xinhaii/lean4-proof', 'thomas-sounack/minif2f',
 'opencompass/Lean4-Bench', 'math-ai/lean4-proofs', 'open-r1/lean-proofs', 'PrimeIntellect/lean-proofs', 'Kimina/Kimina-Prover-Data',
 'tonic/lean-workbook-proofs', 'ufal/leanuniverse', 'AI4M/leandojo-informalized', 'Harmonic/aristotle-proofs', 'princeton-nlp/Goedel-Pset',
]
HF_SEARCH = ['lean4', 'lean-4', 'lean_4', 'lean', 'prover', 'mathlib', 'formal', 'theorem', 'leandojo', 'minif2f', 'autoformal']

GH = ['leanprover-community/mathlib4', 'ImperialCollegeLondon/FLT', 'fpvandoorn/carleson', 'dwrensha/compfiles',
      'AlexKontorovich/PrimeNumberTheoremAnd', 'leanprover-community/physlean', 'HEPLean/PhysLean', 'teorth/pfr',
      'leanprover-community/sphere-eversion', 'google-deepmind/formal-conjectures', 'teorth/equational_theories',
      'leanprover-community/batteries', 'leanprover-community/aesop', 'FormalizedFormalLogic/Foundation', 'lecopivo/SciLean',
      'mo271/FormalBook', 'YaelDillies/LeanCamCombi', 'leanprover-community/con-nf', 'emilyriehl/infinity-cosmos',
      'Verified-zkEVM/ArkLib', 'kbuzzard/ClassFieldTheory', 'AlexKontorovich/PrimeNumberTheoremAnd', 'math-inc/strongpnt',
      'ImperialCollegeLondon/FLT-regular', 'eric-wieser/lean-matrix-cookbook', 'leanprover-community/lean4-metaprogramming-book',
      'leanprover/lean4', 'leanprover/verso', 'cedar-policy/cedar-spec', 'AeneasVerif/aeneas', 'loefflerd/Lean-Bernoulli',
      'ufmg-smite/lean-smt', 'teorth/analysis', 'b-mehta/exponential-ramsey', 'bhavik-mehta/unit-fractions',
      'leanprover-community/mathlib4_with_LeanInfer', 'Deep-Math/IMO-Steps', 'ByteDance-Seed/Seed-Prover', 'harmonic-ai/IMO2025',
      'deepseek-ai/DeepSeek-Prover-V2', 'Goedel-LM/Goedel-Prover-V2', 'MoonshotAI/Kimina-Prover-Preview', 'project-numina/kimina-prover-preview',
      'Lean-zh/lean4-proofs', 'internlm/InternLM-Math', 'lean-dojo/LeanDojo', 'lean-dojo/ReProver', 'wellecks/ntptutorial',
      'opencompl/lean-mlir', 'leanprover-community/ProofWidgets4', 'girving/ray', 'fpvandoorn/LeanCourse24', 'hrmacbeth/math2001',
      'avigad/mathematics_in_lean_source', 'leanprover-community/mathematics_in_lean', 'Seasawher/mathlib4-help']

def gh(path):
    try:
        r = subprocess.run(['gh', 'api', '-H', 'Accept: application/vnd.github+json', path], capture_output=True, text=True, timeout=120)
        return json.loads(r.stdout) if r.returncode == 0 else {'_error': (r.stderr or '')[:120]}
    except Exception as e:
        return {'_error': str(e)[:120]}

res = {'hf': {}, 'hf_discovered': {}, 'gh': {}}
def hf_info(rid):
    d = get(f'https://huggingface.co/api/datasets/{rid}?blobs=true')
    if '_error' in d: return {'error': d['_error']}
    card = d.get('cardData') or {}
    sib = d.get('siblings') or []
    tags = d.get('tags') or []
    lic = card.get('license') or [t[8:] for t in tags if t.startswith('license:')]
    sz = get('https://datasets-server.huggingface.co/size?dataset=' + urllib.parse.quote(rid), auth=False)
    rows = None
    try: rows = sz['size']['dataset']['num_rows']
    except Exception: pass
    return dict(sha=d.get('sha'), last_modified=d.get('lastModified'), created=d.get('createdAt'), licence=lic, gated=d.get('gated'),
                downloads=d.get('downloads'), likes=d.get('likes'), n_files=len(sib), bytes=sum((s.get('size') or 0) for s in sib),
                viewer_rows=rows, tags=[t for t in tags if t.startswith(('size_categories', 'task_categories', 'arxiv', 'language'))][:8],
                files=[s['rfilename'] for s in sib][:12])
for rid in HF_NAMED:
    res['hf'][rid] = hf_info(rid); print('hf', rid, res['hf'][rid].get('error', res['hf'][rid].get('viewer_rows')), flush=True)
seen = set(res['hf'])
for q in HF_SEARCH:
    L = get(f'https://huggingface.co/api/datasets?search={q}&sort=downloads&direction=-1&limit=200')
    if isinstance(L, dict): continue
    for d in L:
        rid = d['id']
        if rid in seen: continue
        seen.add(rid)
        res['hf_discovered'][rid] = dict(downloads=d.get('downloads'), likes=d.get('likes'), last_modified=d.get('lastModified'),
                                         licence=[t[8:] for t in (d.get('tags') or []) if t.startswith('license:')],
                                         size=[t for t in (d.get('tags') or []) if t.startswith('size_categories')], query=q)
# detail for discovered sets that look sizable or are downloaded
for rid, d in list(res['hf_discovered'].items()):
    big = any(s in ' '.join(d['size']) for s in ('10K<n<100K', '100K<n<1M', '1M<n<10M', '10M<n<100M', 'n>1T', '100M'))
    if (d.get('downloads') or 0) >= 200 or big:
        d.update(detail=hf_info(rid)); print('hf+', rid, d['detail'].get('viewer_rows'), flush=True)
for rep in dict.fromkeys(GH):
    r = gh(f'repos/{rep}')
    if '_error' in r or 'full_name' not in r: res['gh'][rep] = {'error': r.get('_error', 'unknown')}; continue
    br = r.get('default_branch'); c = gh(f'repos/{rep}/commits/{br}')
    tc = gh(f'repos/{rep}/contents/lean-toolchain?ref={br}')
    try: tcs = base64.b64decode(tc['content']).decode().strip()
    except Exception: tcs = None
    sha = c.get('sha'); tr = gh(f'repos/{rep}/git/trees/{sha}?recursive=1') if sha else {}
    lean = [t for t in tr.get('tree', []) if t.get('type') == 'blob' and t['path'].endswith('.lean')]
    res['gh'][rep] = dict(full_name=r['full_name'], licence=(r.get('license') or {}).get('spdx_id'), stars=r.get('stargazers_count'),
                          pushed_at=r.get('pushed_at'), archived=r.get('archived'), default_branch=br, head=sha,
                          head_date=(c.get('commit') or {}).get('committer', {}).get('date'), lean_toolchain=tcs,
                          lean_files=len(lean), lean_bytes=sum(t.get('size', 0) for t in lean), tree_truncated=tr.get('truncated'),
                          top_dirs=sorted({t['path'].split('/')[0] for t in lean})[:15])
    if rep == 'leanprover-community/mathlib4':
        for sub in ('Archive', 'Counterexamples', 'Mathlib', 'MathlibTest'):
            L = [t for t in lean if t['path'].startswith(sub + '/')]
            res['gh'][rep][f'{sub}_files'] = len(L); res['gh'][rep][f'{sub}_bytes'] = sum(t.get('size', 0) for t in L)
    print('gh', rep, res['gh'][rep].get('licence'), res['gh'][rep].get('lean_files'), res['gh'][rep].get('lean_toolchain'), flush=True)
json.dump(res, open(OUT, 'w'), indent=1)
print('hf_named', len(res['hf']), 'hf_discovered', len(res['hf_discovered']), 'gh', len(res['gh']))
