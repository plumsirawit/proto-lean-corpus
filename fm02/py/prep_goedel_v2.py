"""Source 2: Goedel-Prover-V2 SFT dataset (Apache-2.0), Goedel-LM/SFT_dataset_v2 @ da71b450.
For each released sample: header + statement from the user prompt's lean4 block; proof = the last lean4 block of the
last assistant message. Kept only if the proof block has no `sorry` and restates the prompt's theorem statement
verbatim up to whitespace (statement_match). `set_option maxHeartbeats N` with N = 0 or N > 400000 is capped at 400000
(verification budget, recorded as heartbeat_cap). Exact duplicate proofs (whitespace-normalized) are dropped.
usage: prep_goedel_v2.py SHARD_GLOB OUTDIR"""
import sys, os, json, re, glob, collections
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of, norm_statement, digitmask, h

REV = 'hf:Goedel-LM/SFT_dataset_v2@da71b450f771880ea314a8860532ee26bf494753'
BLOCK = re.compile(r'```lean4?\s*\n(.*?)```', re.S)
HB = re.compile(r'set_option\s+maxHeartbeats\s+(\d+)')
WB = re.compile(r'^lean_workbook(_plus)?_\d+$')


def cap(code):
    n = [0]
    def f(m):
        v = int(m.group(1))
        if v == 0 or v > 400000:
            n[0] += 1; return 'set_option maxHeartbeats 400000'
        return m.group(0)
    return HB.sub(f, code), n[0] > 0


def ws(s):
    return re.sub(r'\s+', ' ', s).strip()


_a = sys.argv[1]
shards = sorted(glob.glob(_a + '/train-*.parquet')) if os.path.isdir(_a) else [_a]
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
C = collections.Counter(); seen = set(); parents = {}
fo = open(f'{OUT}/items.jsonl', 'w'); n = 0
for sh in shards:
    for r in pq.read_table(sh).to_pylist():
        C['samples'] += 1
        msgs = r['messages'] or []
        user = next((m['content'] for m in msgs if m['role'] == 'user'), '')
        asst = [m['content'] for m in msgs if m['role'] == 'assistant']
        ub = BLOCK.findall(user)
        if not ub or not asst:
            C['skip_noblock'] += 1; continue
        prompt = ub[-1]
        ab = BLOCK.findall(asst[-1])
        if not ab:
            C['skip_noproof'] += 1; continue
        proof = ab[-1]
        if re.search(r'\bsorry\b|\badmit\b', proof):
            C['skip_sorry'] += 1; continue
        m = re.search(r'(?m)^\s*(?:theorem|lemma)\s+(\S+)', prompt)
        if not m:
            C['skip_noname'] += 1; continue
        name = m.group(1)
        ps = statement_of(prompt, name)
        if not re.search(r'(?m)^\s*(?:theorem|lemma)\s+' + re.escape(name) + r'(\s|$)', proof):
            C['skip_name_missing'] += 1; continue
        qs = statement_of(proof, name)
        if ps is None or qs is None or ws(ps) != ws(qs):
            C['skip_statement_mismatch'] += 1; continue
        if re.search(r'(?m)^\s*import\s', proof):
            code = proof
        else:
            hdr = prompt[:prompt.find(m.group(0).lstrip('\n'))] if m.group(0).lstrip('\n') in prompt else ''
            code = hdr + proof
        code, capped = cap(code)
        key = h(ws(code))
        if key in seen:
            C['dup_code'] += 1; continue
        seen.add(key)
        ns = norm_statement(ps)
        pid = ('wb:' + name) if WB.match(name) else ('stmt:' + h(ns)[:16])
        fam = 'dm:' + h(digitmask(ns))[:16]
        if pid not in parents:
            parents[pid] = dict(parent_id=pid, theorem=name, statement=ps, norm=ns, norm_sha256=h(ns), family_id=fam)
        fo.write(json.dumps(dict(id=f'goedel-v2:{n}', source='goedel-prover-v2-sft', source_revision=REV,
                                 source_licence='Apache-2.0', theorem=name, code=code, parent_id=pid, family_id=fam,
                                 family_method='digitmask_normalized_statement', norm_statement_sha256=h(ns),
                                 heartbeat_cap=capped, shard=os.path.basename(sh)), ensure_ascii=False) + '\n')
        n += 1; C['items'] += 1; C['capped'] += capped
fo.close()
with open(f'{OUT}/parents.jsonl', 'w') as f:
    for p in parents.values(): f.write(json.dumps(p, ensure_ascii=False) + '\n')
C['parents'] = len(parents); C['families'] = len({p['family_id'] for p in parents.values()})
C['parents_wb'] = sum(p.startswith('wb:') for p in parents)
print(json.dumps(C, indent=1))
