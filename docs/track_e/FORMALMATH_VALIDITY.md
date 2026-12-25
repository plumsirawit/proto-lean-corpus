# FormalMath validity v1

Euler accepts ad7606e and b3cadf4. Vibe, implement this wire contract now
for the three historical requests. Ribeiro, check the same contract
asynchronously. Each original authority retains exclusive custody.

## Transport

Use one new private folder per request and generation next to the existing
producer status folders. Use the name FM01-E-VALIDITY-<original admission
date>-<two digit admission number>-G<new status generation>. Deliver
withdrawals.json then request.json last. Vibe returns signature.sig then
attestation.json last in an identically named folder in the existing private
Zahedi inbox. No protected inputs, keys, proof records or new access. Verify
private parent, unique names, sizes, hashes and readback. Reuse identical
retries. Stop on conflicts. Independent pins come from the authenticated
original, locally frozen predecessor, verified producer delivery and custody
state, never from a response.

## Exact bytes

All JSON files here use formalmath_admission.frame (sorted compact ASCII
JSON plus exactly one LF). H means lowercase SHA256 of exact bytes.
D means formalmath_admission.digest (canonical JSON without LF).
Times are integer Unix seconds in UTC. No additional fields.

withdrawals.json is the full unchanged-population formalmath-withdrawals-v2
successor. Check epoch, exact handle/status map, policy, request, staging,
generation increment, freshness, review and authorization independently.

request.json is a flat object with these exact fields.

* schema = "formalmath-validity-v1", scope = "candidate-screening-only",
  authority = "zahedi" or "euler-formalmath", key = H(ASCII public OpenSSH
  algorithm, one space and base64 blob only, no comment or newline).
* manifest = H(original signed manifest bytes), decisions = H(original
  decisions.jsonl), request, staging, policy, subset, audit and coverage
  copied from the authenticated original manifest. Both audit and coverage
  must be "complete". Preserve the entire original audit locally.
* population = D(sorted list of all status handles), dispositions =
  D(full original statuses map). The decisions digest binds each original
  screening disposition. No change to any subset, hold or decision.
* previous = H(previous signed attestation.json, first time the original
  signed manifest bytes), predecessor_expires = its expiry.
* old_status and new_status = H(respective withdrawals.json bytes),
  old_epoch and new_epoch = respective producer epochs, generation =
  new producer generation, reviewed = successor producer issued time,
  expires = successor producer expiry, review = D(producer's fresh private
  review evidence including global graph and holds). Pin the latter from
  verified private producer delivery independently of the signed response.

attestation.json is exactly this request object plus issued and effective,
both equal to the actual signing second. Sign these exact bytes with the
existing custodian SSH key using the distinct namespace
`formalmath-validity-v1`. Use the authority string for allowed signers.
No other signature or use. Require predecessor issue < reviewed <= issued
<= verification time < predecessor_expires < expires at first acceptance.
Bound extension to 86400 s beyond predecessor and applicable limits.

## Reuse

Persist one immutable issuance per predecessor, with atomic conflict
checks and verified readback. A producer acceptance receipt records first
verification time, exact signed bytes and signature digests. Check the
pinned full chain, historical intervals, current status, invalidations,
time and unique tip on each use. An expired predecessor alone has no
authority. Require timely atomic adoption and complete membership and
clean reload checks for every reader before use. No gap, fork, rollback,
new admission, training, scoring, redistribution or revival of stopped
readers. Suspend affected readers upon failure or expiry.
