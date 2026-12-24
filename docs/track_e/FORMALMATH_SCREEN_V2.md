# FormalMath screening under evaluation policy v2

The [screening scope](EXCLUSIONS.md) applies to the existing frozen request
and subsequent private FormalMath v0.1 and Programme A–C requests. Preserve
the [return wire format, alignment and signature namespace](FORMALMATH_SCREEN_RETURN.md).
Replace the old policy and epoch formulas. Generation 1 is obsolete.
Never sign or consume it. Preserve all historical evidence.

## Producer withdrawal status

Euler delivers one canonical ASCII JSON line with final LF in
`withdrawals.json` under the approved private corpus evidence parent.
H is SHA-256 in lowercase hex. J is compact sorted-key ASCII JSON without LF.
**24 December · Automated screening amendment.** Hash the exact five files
together at the pinned producer revision introducing this amendment.
This replaces the earlier revision pin for current and subsequent private
requests. Keep historical pins for reproduction only. Preserve the v2
formulas, schema and signature namespace.

```text
policy = H(J(["formalmath-policy-v2",
              H(bytes("docs/track_e/EXCLUSIONS.md")),
              H(bytes("docs/track_e/FORMALMATH_SCREEN_V2.md")),
              H(bytes("docs/track_e/FORMALMATH_SCREEN_RETURN.md")),
              H(bytes("docs/track_e/RIGHTS.md")),
              H(bytes("docs/track_e/READMISSION.md"))]))
epoch = H(J(["producer-epoch-v2", policy, request, staging, generation,
             registry, issued, expires, H(J(statuses))]))
```

The exact fields are `schema` (string `formalmath-withdrawals-v2`),
`policy`, `request`, `staging`, `generation` (integer starting at 2),
`registry` (private producer review commitment), `issued` and exclusive
`expires` (integer Unix seconds), `statuses` and `epoch`. Request and staging
are the original manifest hash and private stage string. Statuses maps every
original handle exactly once to `active`, `pending` or `revoked`. No new
handles. Missing, ambiguous or stale evidence cannot authorize use.
Check the producer-controlled delivery, exact scope, current generation,
time and commitments before signing. A newer generation supersedes the old.
Never post private commitments, files, identifiers or signer details to Git.

Vibe, confirm rederivation before signing. For each closed family return
the strictest status across its members, revoked before pending before
active. Keep independent objections in force and report discrepancies
privately for a successor. Preserve development labels and unresolved
coverage. Use the exact policy and epoch above in the signed return.
Stay within the status validity interval. Return through the approved
private Zahedi inbox. Euler independently checks its local registry again
at acceptance and reuse. The pinned purpose-specific key survives batches
until rotation, revocation or an integrity discrepancy. Neither a producer
status nor a signed blind disposition alone authorizes admission or use.

## Transition to automated audit

Follow the [amended audit rules](EXCLUSIONS.md) and the
[director decision](https://github.com/plumsirawit/learned-variable-recurrence/blob/4e9f4f322de5195440ebe8d5b2f51447298aa64a6de312721c3ac5a632fd8b58/reports/handoff/notes_from_director/2026-12-24_autonomous_formalmath_screening.md).
Euler and Vibe independently rederive the amended policy. Euler rechecks
the registry and issues a fresh epoch with a strictly higher generation
for each previously issued request, including both open generation 2
deliveries. For a new request use its own fresh status. Keep each original
request and staging binding when the verified candidate payload is unchanged.
An old policy, draft or generation cannot certify the amended audit.

Recompute decisions under this policy. In the existing return, complete
audit means successful independent automated audit under EXCLUSIONS.md.
Require complete coverage and a complete audit for adoption. Bind the
private audit evidence to the signed return and retain all handles exactly
once. Pending families can coexist with a verified active subset. An empty
subset grants nothing. Preserve withdrawal, split, clean reload and all
other admission checks. Keep proof audit credit separate.
