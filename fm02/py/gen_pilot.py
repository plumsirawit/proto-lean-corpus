"""Searched-proof pilot (recipe Addendum 7): whole-proof sampling with an open-weight prover, then 4.37 verification by the tracer.

usage: gen_pilot.py MODEL_DIR MODEL_REV POOL_SAMPLE.jsonl N_STATEMENTS K OUT_ITEMS.jsonl OUT_STATS.json [TP]
Prompt and chat template follow the Goedel-Prover-V2 model card. Sampling: temperature 1.0, top_p 0.95, max 12,288 new tokens.
Each sample's last ```lean4 block becomes one candidate item (proof_origin=searched) if it restates the pool statement exactly
(whitespace-normalized) and contains no sorry/admit/native_decide; verification happens later in trace_chunk.py."""
import sys, os, re, json, time, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of

MODEL, REV, POOL, NS, K, OUTI, OUTS = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6], sys.argv[7]
TP = int(sys.argv[8]) if len(sys.argv) > 8 else 1
MAXTOK = 12288
PROMPT = ("Complete the following Lean 4 code:\n\n```lean4\n{}```\n\n"
          "Before producing the Lean 4 code to formally prove the given theorem, provide a detailed proof plan outlining the main proof steps and strategies.\n"
          "The plan should highlight key ideas, intermediate lemmas, and proof structures that will guide the construction of the final formal proof.")
BLOCK = re.compile(r'```lean4?\s*\n(.*?)```', re.S)
ws = lambda s: re.sub(r'\s+', ' ', s or '').strip()

pool = [json.loads(l) for l in open(POOL)]
# balanced: first NS/2 of each origin group, in file order (already a deterministic hash order)
half = NS // 2
A = [e for e in pool if 'workbook' in e['in_sources']][:half]; B = [e for e in pool if e['in_sources'] == ['goedel_pset']][:NS - half]
sel = [x for ab in zip(A, B) for x in ab] + A[len(B):] + B[len(A):]  # interleaved so every batch is balanced

from vllm import LLM, SamplingParams
t0 = time.time()
ATTN = os.environ.get('FM02_ATTN')  # e.g. TRITON_ATTN on Blackwell, where the prebuilt FA PTX fails on driver 580
llm = LLM(model=MODEL, tensor_parallel_size=TP, max_model_len=MAXTOK + 4096, gpu_memory_utilization=0.92, seed=0,
          **({'attention_config': {'backend': ATTN}} if ATTN else {}))
tok = llm.get_tokenizer()
t_load = time.time() - t0
sp = SamplingParams(n=K, temperature=1.0, top_p=0.95, max_tokens=MAXTOK, seed=0)
BATCH = 50  # statements per generate() call; items and stats are flushed after each batch so a time-limit kill keeps finished batches
C = collections.Counter(); n = 0; t_gen = 0.0; done = 0
fo = open(OUTI, 'w')
for b0 in range(0, len(sel), BATCH):
    part = sel[b0:b0 + BATCH]
    prompts = [tok.apply_chat_template([{'role': 'user', 'content': PROMPT.format(e['code'])}], tokenize=False, add_generation_prompt=True) for e in part]
    t1 = time.time()
    outs = llm.generate(prompts, sp)
    t_gen += time.time() - t1
    for e, o in zip(part, outs):
        st = statement_of(e['code'], e['theorem']) or ''
        for j, c in enumerate(o.outputs):
            C['samples'] += 1; C['gen_tokens'] += len(c.token_ids); C['finish_' + str(c.finish_reason)] += 1
            b = BLOCK.findall(c.text)
            if not b:
                C['no_block'] += 1; continue
            code = b[-1]
            if re.search(r'\bsorry\b|\badmit\b|native_decide', code):
                C['sorry_or_native'] += 1; continue
            q = statement_of(code, e['theorem'])
            if q is None or ws(q) != ws(st):
                C['statement_changed'] += 1; continue
            code = re.sub(r'set_option\s+maxHeartbeats\s+0\b', 'set_option maxHeartbeats 400000', code)
            fo.write(json.dumps(dict(id=f'searched:{n}', source='searched-goedel-prover-v2-8b', source_revision=f'hf:Goedel-LM/Goedel-Prover-V2-8B@{REV}',
                                     source_licence='model Apache-2.0; statement ' + ('Apache-2.0 (Lean Workbook)' if e['origin'] == 'workbook' else 'MIT (Goedel-Pset-v1)'),
                                     theorem=e['theorem'], code=code, parent_id=e['pool_id'], family_id=e['pool_id'], family_method='pool_cluster',
                                     norm_statement_sha256=e['norm_statement_sha256'], statement_match=True, subject=e['origin'],
                                     proof_origin='searched', sample_idx=j, search_k=K, gen_tokens=len(c.token_ids)), ensure_ascii=False) + '\n')
            n += 1; C['candidates'] += 1
    fo.flush(); done += len(part)
    stats = dict(C, statements=done, statements_planned=len(sel), k=K, tp=TP, max_tokens=MAXTOK, temperature=1.0, top_p=0.95, load_s=round(t_load),
                 gen_s=round(t_gen), gen_tokens_per_s=round(C['gen_tokens'] / max(t_gen, 1)), gpu=os.environ.get('FM02_GPU', ''), model_rev=REV)
    json.dump(stats, open(OUTS, 'w'), indent=1)
fo.close()
print(json.dumps(stats, indent=1))
