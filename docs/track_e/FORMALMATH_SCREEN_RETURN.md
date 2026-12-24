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
