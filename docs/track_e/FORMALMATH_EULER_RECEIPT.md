# Euler screening receipt preflight

The [separate verifier](../../src/lean_corpus/track_e/formalmath_euler_authority.py)
is for validation of the successor. It returns counts and commitments
only. It cannot admit a row or activate the successor. The three
historical requests retain their Zahedi bindings, original return
format and verifier. Never choose a verifier from the incoming bytes
or retry verification under a different signer.

## Before submission

Bind each new frozen request to the dedicated Euler authority outside
the return. Pin the exact independently confirmed public key record.
Use a distinct screening key. Never use the login key or Zahedi key.
Keep the key record, request, receipt and all derived evidence private.
An independent pin confirms key identity. The account operator remains
trusted under the [same-account decision](https://github.com/plumsirawit/learned-variable-recurrence/blob/b581fe4668429fa49fdc14a63fdc9f3151e1a31bb2e75fe8d9db2415a5b1e4b3/reports/handoff/notes_from_director/2026-12-24_euler_benchmark_custody.md).

Use the verifier's `policy` function with the current base policy,
procedure, verified reference and independent audit revision commitments.
Issue the withdrawal status for this policy. Pin `freeze` over the
coverage, pending ledger, reviewed family evidence, current withdrawal
document and trusted key record digest before handing off the request.

## Verification

Keep the [existing canonical decision lines](FORMALMATH_SCREEN_RETURN.md).
Sign the exact canonical manifest in the `formalmath-euler-screen-v1`
SSH namespace. Use the same string for the schema and
`euler-formalmath` for the authority. Add the producer's frozen
`binding`, integer withdrawal `generation` and `audit_pin` of the
completed independent screening audit to the manifest.

The trusted caller checks the audit against the exact freeze and
decision payload before supplying its digest. It pins one manifest
per request and epoch, detects conflicts and records adoption separately.
Never accept an audit pin or a key solely from a return. For every read
supply the same pins and reopen authoritative state and the clock
under STOP guards before and after verification. Reverification gives
no additional credit. A changed registry, authority or policy requires
a fresh freeze. A signature alone cannot establish completeness of
the automated audit or absence of semantic overlap.

See [synthetic tests](../../tests/test_formalmath_euler_authority.py).
Production still requires full reference and audit reproduction, tested
worker isolation, independently pinned signing, agreement with all three
frozen comparisons, split enforcement and an end-to-end clean reload.
