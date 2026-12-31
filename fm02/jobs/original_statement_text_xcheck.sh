set -euo pipefail
O=$R/work/migrate-check-v2
(cd $O && grep ' original_statements_text_private.jsonl$' RECEIPT_SHA256SUMS | sha256sum -c -)
$PY - $O <<'PY'
import sys, json, re, hashlib
O = sys.argv[1]; ws = lambda s: re.sub(r'\s+', ' ', s or '').strip()
n = bad = badh = 0
with open(O + '/original_statements_text_private.jsonl') as a, open(O + '/migrated_statements_private.jsonl') as b, open(O + '/migrated_lineage_private.jsonl') as c:
    for la, lb, lc in zip(a, b, c):
        x, y, z = json.loads(la), json.loads(lb), json.loads(lc); n += 1
        bad += not (x['proof_id'] == y['proof_id'] == z['proof_id'] and x['original_statement_sha256'] == y['original_statement_sha256'])
        badh += hashlib.sha256(ws(x['original_statement']).encode()).hexdigest() != x['original_statement_sha256']
print('crosscheck rows', n, 'order_or_digest_mismatch', bad, 'text_digest_mismatch', badh)
PY
