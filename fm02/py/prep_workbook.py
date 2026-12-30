"""Source 1 / 1b: Goedel Lean-workbook-proofs (MIT) + InternLM Lean-Workbook proved subset (Apache-2.0).
Writes items.jsonl (one released proof per line, code verbatim) and parents.jsonl."""
import sys, json, re, collections
import pyarrow.parquet as pq
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from normalize import statement_of, norm_statement, digitmask, h

S, OUT = sys.argv[1], sys.argv[2]
wb = json.load(open(f'{S}/lean-workbook/lean_workbook.json'))
stmt = {}
for r in wb:
    m = re.search(r'theorem\s+(\S+)', r['formal_statement'])
    if m:
        stmt[m.group(1)] = r
items, C = [], collections.Counter()
seen = set()
T = pq.read_table(f'{S}/goedel-wb-proofs/train.parquet').to_pylist()
for r in T:
    pid, code = r['problem_id'], r['full_proof']
    C['goedel_rows'] += 1
    key = h(re.sub(r'\s+', ' ', code))
    if key in seen:
        C['goedel_dup_code'] += 1; continue
    seen.add(key)
    items.append(dict(id=f'goedel-wb:{len(items)}', source='goedel-lean-workbook-proofs',
                      source_revision='hf:Goedel-LM/Lean-workbook-proofs@b731852af8d8ab11498fda27bce9020738c01c59',
                      source_licence='MIT', theorem=pid, code=code))
HDR = 'import Mathlib\nimport Aesop\nset_option maxHeartbeats 400000\nopen BigOperators Real Nat Topology Rat\n\n'
for r in wb:
    for p in r.get('proof') or []:
        C['internlm_proofs'] += 1
        m = re.search(r'theorem\s+(\S+)', r['formal_statement'])
        if not m:
            C['internlm_noname'] += 1; continue
        st = r['formal_statement']
        body = st[:st.rfind('sorry')] if st.rstrip().endswith('sorry') else None
        if body is None:
            C['internlm_nosorry'] += 1; continue
        code = HDR + p if p.lstrip().startswith(('theorem', 'import')) else HDR + body.rstrip() + '\n  ' + p.strip()
        if p.lstrip().startswith('import'):
            code = p
        key = h(re.sub(r'\s+', ' ', code))
        if key in seen:
            C['internlm_dup_code'] += 1; continue
        seen.add(key)
        items.append(dict(id=f'internlm-wb:{len(items)}', source='internlm-lean-workbook',
                          source_revision='hf:internlm/Lean-Workbook@2e066e310b2c6d2c27616927ae131f82901c8f1c',
                          source_licence='Apache-2.0', theorem=m.group(1), code=code))
parents = {}
def ws(x):
    return re.sub(r'\s+', ' ', x or '').strip()


for it in items:
    name = it['theorem']
    s = statement_of(it['code'], name) or ''
    ref = statement_of(stmt[name]['formal_statement'], name) if name in stmt else None
    it['statement_match'] = ref is not None and ws(ref) == ws(s)
    C['statement_match_' + str(it['statement_match'])] += 1
    if ref is not None:
        s = ref
    ns = norm_statement(s)
    it['parent_id'] = 'wb:' + name if name in stmt else 'stmt:' + h(ns)[:16]
    it['family_id'] = 'dm:' + h(digitmask(ns))[:16]
    it['family_method'] = 'digitmask_normalized_statement'
    it['norm_statement_sha256'] = h(ns)
    if it['parent_id'] not in parents:
        parents[it['parent_id']] = dict(parent_id=it['parent_id'], theorem=name, statement=s, norm=ns,
                                        norm_sha256=h(ns), family_id=it['family_id'],
                                        split=(stmt.get(name) or {}).get('split'), tags=(stmt.get(name) or {}).get('tags'))
    C['items_' + it['source']] += 1
with open(f'{OUT}/items.jsonl', 'w') as f:
    for it in items:
        f.write(json.dumps(it, ensure_ascii=False) + '\n')
with open(f'{OUT}/parents.jsonl', 'w') as f:
    for p in parents.values():
        f.write(json.dumps(p, ensure_ascii=False) + '\n')
C['parents'] = len(parents); C['families'] = len({p['family_id'] for p in parents.values()})
C['wb_statements'] = len(stmt); C['wb_with_proof'] = sum(1 for r in wb if r.get('proof'))
print(json.dumps(C, indent=1))
