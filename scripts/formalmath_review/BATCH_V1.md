# Ribeiro native comparison v1

Euler runs in its existing approved, offline harness only. The Python
driver is **not a sandbox**. Retain the isolation, closure, caps,
control order, STOP and reservation checks in README. Mount programs,
control receipts and inputs read-only, each child in fresh containment
without access to peer cases, evidence write handles or expected results.
Provide private results on the trusted supervisor side. No nested
parallelism. Enforce the outer cgroup kill and STOP monitoring during
each case. The previous 900-second commissioning budget is separate.
Use existing P0 validation allocations only. Review code before running.

## Historical selection

Use this commit's scripts/formalmath_review directory. SHA-256 pins:

- NativeChain.lean d88d383c33c9089c9808ccbdd53bbb30ade316e6c88d7785c90915652faaab2e
- native_controls.py 3d71cfc46f8bbb556c65b732a77de11941e4a965bba5df7a90fba25414fd8ec7
- batch_v1.py c7960f4a6635ba78dc04c03f317617cf6783438e87ef41bf9863eab7f1ebbef0
- prepare_native_v1.py 19293e202b4b7ddbc63b7ae182da7749da9a348fbf302014880e0d9fdc7a0592

Use the exact historical second gate archive, its previously committed
digest, original ordinary evidence outer zip, pinned Mathlib source
root, new private directory and compiler digest. Environment is SHA-256
of the immutable environment.json bytes. Record target (the original
index target), binary (Lean SHA-256), programs (first three pins above
keyed by filename), isolation true, async_elab false, added_project_options
empty array, closure review and launcher commitments. Revalidate the
actual runtime independently before any call. Never substitute a compiler.

```sh
python3 -B prepare_native_v1.py "$GATE" "$GATE_SHA" "$REFERENCE" "$TREE" "$INPUT" "$BINARY_SHA" "$ENV_SHA"
python3 -B test_batch_v1.py
python3 -I -B native_controls.py
python3 -B batch_v1.py "$INPUT/pending.json" "$PIN" "$RESULTS" --stop "$STOP_PATH" --deadline "$END_UTC_EPOCH" --limit 2 --execute
python3 -B batch_v1.py "$INPUT/pending.json" "$PIN" "$RESULTS" --stop "$STOP_PATH"
```

Pin pending.json independently before use. Repeat --stop for every
applicable marker. Never run confirmed.json. Start with two in original
order then proceed through the same plan in bounded slices after clean
local comparisons and Euler review. No per-parent request. Hold failures
and preserve partial directories. Restart skips all claimed keys. Resolve
interrupted claims explicitly in a separate attempt with predecessor
commitments. No expired job retries. Return completed subsets promptly
without waiting for all cases. Keep the five-action and four-action
original approvals immutable and separately joined by exact identity.

## Private schema and trust boundary

- Plan JSON: schema ribeiro-native-v1, programs, target, lean_binary,
  environment, ordered items [{key,frame,ordinal}]. Digests are lowercase
  SHA-256. key hashes binding.json bytes, frame hashes frame.jsonl.
  Direct batches use the same schema with immutable evidence references
  and complete proof chains. Keep separate source routes and manifests.
- Each key directory holds binding.json and frame.jsonl. The adapter
  defines exact fields. Bind original source, parser selection, complete
  parent ranges, ordered actions, syntax kinds, unique addresses, goal
  identifiers and arrays and original/replay graph commitments. One
  JSON line of nested pairs [source,[module_path,["review",[lo,hi]]]].
  Byte spans are UTF-8 half-open. Pair IDs hash compact ASCII JSON
  [ordered goals,literal tactic]. Never initialize from returned states.
- Capture all six synthetic process outputs individually in control0
  through control5 with stdout and stderr, as in the existing isolated
  wrapper. controls.json contains snapshot (plan SHA), environment,
  exits and outputs (six exit integers and stdout SHA strings in order).
  Preserve raw process, isolation and settings receipts separately.
- Trusted supervisor seals results/key/{stdout,stderr,receipt.json}.
  Receipt fields are schema,key,snapshot,environment,frame,exit,seconds,
  stdout and stderr digests. Immutable attempt directories prevent
  conflicting writes. Include external launcher, process and cgroup
  records and a complete archive manifest. Record requested, queued,
  started, ended, ready, delivered and reviewed UTC separately.
- Offline mode revalidates bytes and emits JSONL rows containing the
  receipt context, action index, pair_id, decision, strict and eligible
  false. Native match is a comparison. Only Ribeiro readback of the
  authenticated packet, pins, previous evidence and controls can confer
  independent action credit. Missing, malformed, unsupported or changed
  cases remain pending or held. No training, split, rights or release grant.

## Origin cache v1 · independent static pass

Run offline on the two plans with an owner-reviewed local tree,
previously verified revision and full license SHA. Give the cache a
new private directory and share that directory across plan readbacks.

```sh
python3 -B origin_v1.py "$TREE" "$REVISION" "$LICENSE_SHA" "$CACHE" "$PLAN" "$PIN" --stop "$STOP_PATH"
python3 -B test_origin_v1.py
```

Repeat --stop for all applicable guards. Use no network, no local Git
filters and no vendor code. Keep cached evidence, output and the
original unmodified attribution and license bytes private. Bind their
hashes to the sealed delivery. Never trust a cache supplied with a
candidate without authenticating its independent commitments.

Repository evidence keys include the commit, tree, root license and
notice filenames. File evidence adds the path, exact SHA-256 and
scanner revision. Scope is plain pinned Mathlib source only. Flag
signals for manual review, including possible derivation, custom
restrictions and missing attribution. Signal absence is inconclusive.
The review_key helper additionally binds the immutable evidence key,
policy digest, intended role, transitive dependency decision digests
and withdrawal snapshot. Reuse a prior decision only after checking
that key, its signed authority and current active status. Treat missing
parents, incomplete closure, unresolved origin and expired decisions
as holds. This inventory never issues a grant. Euler owns the registry.
