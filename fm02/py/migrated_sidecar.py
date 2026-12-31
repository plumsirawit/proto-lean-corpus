"""Per-proof sidecar for migrated proofs: proof_id -> sha256 of the exact migrated code bytes that were compiled.
The same digest is the `sha256` column of the package's sources.parquet (postproc.py: sha256(item code UTF-8 bytes)).

usage: migrated_sidecar.py OUT.jsonl MIGRATED_ITEMS[:...]   (per-proof; stays on scratch, never in git)"""
import sys, json, hashlib
OUT, MIG = sys.argv[1:3]; n = 0
with open(OUT, 'w') as fo:
    for p in MIG.split(':'):
        for l in open(p):
            r = json.loads(l)
            fo.write(json.dumps(dict(proof_id=r['id'], original_id=r['id'].split('~')[0],
                                     migrated_code_sha256=hashlib.sha256(r['code'].encode()).hexdigest())) + '\n'); n += 1
print('rows', n)
