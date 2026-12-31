set -euo pipefail
O=$R/work/migrate-check-v2
(cd $O && grep ' original_statements_text_private.jsonl$' RECEIPT_SHA256SUMS | sha256sum -c -)
$PY - $O <<'PY'
import sys, json, re, hashlib
O = sys.argv[1]; ws = lambda s: re.sub(r'\s+', ' ', s or '').strip()
rd = lambda f: [json.loads(l) for l in open(O + '/' + f)]
A, B, C = rd('original_statements_text_private.jsonl'), rd('migrated_statements_private.jsonl'), rd('migrated_lineage_private.jsonl')
print('rows', len(A), len(B), len(C))
print('text_vs_digest_sidecar same order', all(x['proof_id'] == y['proof_id'] for x, y in zip(A, B)),
      'digest_equal', sum(x['original_statement_sha256'] == y['original_statement_sha256'] for x, y in zip(A, B)))
print('text_digest_recomputed_equal', sum(hashlib.sha256(ws(x['original_statement']).encode()).hexdigest() == x['original_statement_sha256'] for x in A))
ia = [x['proof_id'] for x in A]; ic = [z['proof_id'] for z in C]
print('unique ids', len(set(ia)), len(set(ic)), 'same_set_as_lineage', set(ia) == set(ic), 'same_order_as_lineage', ia == ic)
L = {z['proof_id']: z for z in C}
print('parent_id_equal_lineage_where_stmt', sum(x['parent_id'] == L[x['proof_id']]['parent_id'] for x in A if L[x['proof_id']]['parent_id'].startswith('stmt:')),
      'of', sum(L[x['proof_id']]['parent_id'].startswith('stmt:') for x in A))
PY
