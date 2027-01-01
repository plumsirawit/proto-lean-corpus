"""Formal-only diff of iiis-lean/NuminaMath-LEAN-Sol@d2052841 against banked Numina (Cobra 1 Jan; Apex Round-3 condition).

usage: numina_sol_diff.py SOL_DIR OUT_JSON
Reads only uuid, formal_statement, formal_proof, source, statement_source, proof_source, question_type, is_english and
match_metadata.source_dataset; the NL fields (problem, solution, answer) are never read into the output or compared.
Excludes every olympiads-ref row (source, statement_source, proof_source or NL-match source_dataset). Formal-only: a non-empty
formal_proof with a theorem and no sorry/admit. Compares against (a) the banked Numina prepared items (uuid from
'numina:<uuid>' parents; whitespace-normalized code), (b) verified Numina uuids in the delivered fm02-numina-v1 package,
(c) clusters (norm_statement sha256) of every delivered FM02 package. Aggregates only."""
import sys, os, re, json, glob, hashlib, collections
import pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of, norm_statement
import signal
class _TO(Exception): pass
def _alarm(*a): raise _TO()
signal.signal(signal.SIGALRM, _alarm)
SD, OUT = sys.argv[1:3]; R = os.environ['R']
ws = lambda s: re.sub(r'\s+', ' ', s or '').strip(); h = lambda s: hashlib.sha256(s.encode()).hexdigest()
NAME = re.compile(r'(?m)^\s*(?:theorem|lemma)\s+(\S+)')
bank_uuid, bank_code = set(), set()
for l in open(R + '/work/numina/items.jsonl'):
    it = json.loads(l); bank_uuid.add(it['parent_id'].split(':', 1)[1]); bank_code.add(h(ws(it['code'])))
ver_uuid = set()
for f in glob.glob(R + '/handoff/fm02-numina-v1/rows-*.parquet'):
    ver_uuid.update(p.split(':', 1)[1] for p in set(pq.read_table(f, columns=['parent_id']).column('parent_id').to_pylist()))
VC = set()
for p in glob.glob(R + '/handoff/fm02-*/statements.parquet'):
    if 'goedel-v2-v1' in p: continue
    VC.update(x for x in pq.read_table(p, columns=['norm_sha256']).column('norm_sha256').to_pylist() if x)
C = collections.Counter(); src = collections.Counter(); chars = collections.Counter(); clus = collections.defaultdict(set)
for l in open(SD + '/train.jsonl'):
    r = json.loads(l); C['rows'] += 1
    mm = (r.get('match_metadata') or {}).get('source_dataset') or ''
    tags = ' '.join(str(r.get(k) or '') for k in ('source', 'statement_source', 'proof_source')) + ' ' + mm
    src[(str(r.get('source')), str(r.get('statement_source')), str(r.get('proof_source')))] += 1
    if 'olympiads-ref' in tags or 'olympiads_ref' in tags:
        C['excluded_olympiads_ref'] += 1; continue
    fp = r.get('formal_proof') or ''
    if not fp.strip(): C['no_formal_proof'] += 1; continue
    if re.search(r'\bsorry\b|\badmit\b', fp): C['proof_has_sorry'] += 1; continue
    m = NAME.search(fp)
    if not m: C['no_theorem'] += 1; continue
    C['formal_candidates'] += 1
    st = statement_of(fp, m.group(1)) or ''
    signal.alarm(5)
    try: key = h(norm_statement(st))
    except _TO: C['norm_timeout'] += 1; continue
    finally: signal.alarm(0)
    u = r.get('uuid') or ''; code_new = h(ws(fp)) not in bank_code
    cls = ('uuid_banked' if u in bank_uuid else 'uuid_new') + ('_verified' if u in ver_uuid else '') + ('_code_new' if code_new else '_code_banked')
    C[cls] += 1
    net = code_new and key not in VC
    C['net_new_code_and_cluster'] += net; C['code_new_cluster_in_delivered'] += code_new and key in VC
    if net: chars['proof_chars_net_new'] += len(fp); clus['net_new'].add(key)
C['net_new_clusters'] = len(clus['net_new']); C['bank_uuid'] = len(bank_uuid); C['bank_verified_uuid'] = len(ver_uuid); C['delivered_clusters'] = len(VC)
out = dict(counts=dict(C), chars=dict(chars), top_sources=[[list(k), v] for k, v in src.most_common(25)])
json.dump(out, open(OUT, 'w'), indent=1); print(json.dumps(out, indent=1))
