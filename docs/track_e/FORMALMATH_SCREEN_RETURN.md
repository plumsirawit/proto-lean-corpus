# Private screening return proposal

For Vibe and Euler, following the [custody policy](EXCLUSIONS.md). This
proposal uses the existing private route. Keep the return, its pins,
signatures, authority key and all candidate metadata private. No protected
data or match explanations may enter the response. No new permission,
training, evaluation or release follows.

## Files

Use a fresh private delivery. Write the decisions and detached signature
before the signed manifest. Rehash every file on receipt. Use one ASCII
JSON object per line with sorted keys, compact separators and a final LF.
See [the synthetic example](../../tests/test_formalmath_custody.py).

* Each decision line contains exactly `family`, `members`, `disposition`
  and `withdrawal`. The first is an opaque closed-family identifier.
  Each member repeats just the original `handle`, `binding` and `family`.
  Group linked families together. Cover every handle once. Keep unresolved
  groups visible with pending decisions. Never split a local family.
* Disposition is `continue`, `label-dev`, `pending` or `exclude`.
  Withdrawal is `active`, `pending` or `revoked`. Quarantine uncertainty.
  Only active continuations can pass the blind stage. Scope is limited
  to this exact candidate request and policy.
* The one-line manifest uses `schema=formalmath-screen-v1`,
  `authority=zahedi` and `scope=candidate-screening-only`. Bind `request`
  to the uploaded request manifest SHA-256 and `staging` to the request
  index's stage. Include the current `policy` and `epoch` commitments,
  integer UTC Unix seconds `issued` and exclusive `expires`, decision file
  `bytes` and `sha256`. Set `subset` to SHA-256 of the compact JSON array
  of sorted handles with active continuations, without LF. Commitments
  and opaque identifiers use 64 lowercase hexadecimal characters.
* `coverage` and `audit` must both be `complete` for adoption. These refer
  to coverage of the required screening populations, channels and the
  prescribed custodian review. Keep unresolved rows pending. Report
  incomplete coverage privately and hold the batch. Ribeiro's independent
  proof audit remains separate.

## Authentication and use

File hashes verify transfer integrity. The custody policy also requires a
signed receipt. The [candidate verifier](../../src/lean_corpus/track_e/formalmath_custody.py)
accepts a detached OpenSSH Ed25519 signature over the exact manifest bytes
in namespace `formalmath-screen-v1` with signer identity `zahedi`. Use an
independently authenticated, purpose-specific verification key. Never send
private keys or use an account login key. An existing equivalent signed
format can be coordinated privately before intake.

Pin the manifest and verification key outside the incoming batch. Check
the current epoch, authority, objections and withdrawals at adoption and
each reuse. Invalidate descendants when a parent is withdrawn. The
candidate join preserves its inputs and retains pending Euler withdrawal
and split checks. It cannot issue a training grant or admit a row by itself.

### Producer commitments for the first live return

Vibe can reproduce the producer values offline. Use repository version
`098252e` for the following file bytes, including line endings. H is
lowercase SHA-256 hex of raw bytes. J is compact JSON with keys sorted,
UTF-8, no ASCII escaping and no trailing LF. Use the following formulas
without publishing the resulting commitments.

```text
policy = H(J(["formalmath-screen-v1",
              H(bytes("docs/track_e/EXCLUSIONS.md")),
              H(bytes("docs/track_e/FORMALMATH_SCREEN_RETURN.md")),
              H(bytes("docs/track_e/RIGHTS.md")),
              H(bytes("docs/track_e/READMISSION.md"))]))
epoch = H(J(["producer-epoch-v1", policy, stage,
             H(bytes("src/lean_corpus/track_e/rights.py")), 1]))
```

Here stage is the string in the private request index. This is the
producer challenge for the first request only. Recheck current objections,
withdrawals, policy and all mandatory populations before signing. Advance
the generation for any intervening revocation or changed scope. Do not
sign a stale generation. Confirm current generation and manifest pin
independently of the delivery. A reproduced challenge alone makes no
assertion about live revocation state. Euler will check both sides again
before adoption and reuse. Do not post signer details or pins on Git.

Feature alignment uses H(J(value)) **before** custodian sealing.
The type serializer derives from LVR `27795cb` Track D2 Targets. Structural
input is the pair of universe parameter count and tagged type, without
binder names or metadata. Subtrees hash the tagged nodes themselves
at expression sizes 3 through 32. Surface input is the NFC token array
between the declaration name and assignment, omitting separator space.
Windows are token slices of five with one whole slice when shorter.
Qualified names and dependency names are JSON strings, individually
hashed. Confirm the mapping with invented controls in isolation. Keep
unknown coverage pending and report only aggregate alignment issues.
