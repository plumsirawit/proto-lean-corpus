# Release lineage · policy 1

The goal is commercially usable open weights, preferably Apache-2.0, subject to final review. These are internal engineering decisions. They confer no legal clearance, publication authority or automatic license on derived work.

| Inventory | Decision |
|---|---|
| GREEN candidates | CC0, verified public domain, MIT, permissive BSD, Apache-2.0, CC BY with attribution, explicitly compatible permissions. Require positive review of the specific upstream work and every input before use. |
| YELLOW | GPL, LGPL, AGPL, MPL, CC BY-SA, custom terms, standard arXiv distribution licenses and ambiguous obligations. Separate review inventory only. |
| RED | Noncommercial, no derivatives, explicit no-AI restrictions, missing licenses and unauthorized proprietary inputs. Exclude from the unrestricted line. |
| Unresolved | Missing evidence of provenance, conflicting or unverified terms, uncertain permissions or unknown exposure. Quarantine. Never infer consent from visibility or a permissive license. |

Apply the strictest applicable restriction. Review original authorship and rights for every work inside mirrors, mixed corpora, files and generated material. A license field is a lead. Keep exact texts and hashes for grants, author notices, modifications and obligations. Record explicit AI permission independently. Honor objections even where a license appears permissive. Separate software licenses from data and output terms. Review corpus software, training software, data, teachers and resulting weights independently. The legacy compilation proposal does not govern Track E.

Keep a private machine-readable rights manifest bound to each batch or checkpoint digest. Link source spans, proof identities, trace inputs, generated supervision, teacher revision and decoding terms, tokenizer fitting data, training or retrieval inputs, and parent checkpoints by content hash. Resolve the entire graph before use. Missing edges, cycles, revoked parents, changed bytes and unreviewed uses block adoption. Stop descendants of affected parents, preserve evidence and issue replacement IDs. A historical or synthetic asset can carry a blocked record without being approved. No student training, fitting, retrieval, distillation or generated supervision outside reviewed GREEN ancestry. F2, split, replay, fidelity and sealed-set protections remain independent gates.

## Existing F2 evidence reviewed at D2 f533217

The [input](https://github.com/plumsirawit/learned-variable-recurrence/blob/f533217/reports/track_d2/f2/input.json), [records](https://github.com/plumsirawit/learned-variable-recurrence/blob/f533217/reports/track_d2/f2/records.json), [BPE](https://github.com/plumsirawit/learned-variable-recurrence/blob/f533217/reports/track_d2/f2/bpe.json) and [recovery](https://github.com/plumsirawit/learned-variable-recurrence/blob/f533217/reports/track_d2/f2/recover.json) aggregates are consistent with the reported Mathlib-only lineage. 2,360 dense and 1,187 supervision files, 213 withheld. No external teachers reported. The 15,924 complete proofs, action and segment views and 8,192-ID tokenizer have identifiable origins at collection level. Four recovery images reflect an engineering run. Numerical equality does not establish rights.

Mathlib at `0c200c9b54fe785fbaeea52be8f47c60245788bc` has an Apache-2.0 root license. That makes it a candidate. The reviewed aggregates do not bind every contributing notice, third-party origin, trace, imported premise, modification, tokenizer training example and checkpoint edge to a reviewed grant. Require the consumer's private audit for those joins before reuse. No retrospective GREEN designation. Leave holdouts and pre-F2 artifacts closed. A small positive sample cannot clear the rest of F2.

## Superseding consumer evidence at D2 863805c

The [consumer audit](https://github.com/plumsirawit/learned-variable-recurrence/blob/863805c/reports/track_d2/RIGHTS.md) resolves the disposition of the historical F2 snapshot. All four old recovery images and the historical tokenization are held. Of 2,900 contributing files, 2,771 were internally approved for direct spans and 129 held. The [new verification receipt](https://github.com/plumsirawit/learned-variable-recurrence/blob/863805c/reports/track_d2/f2/green_verify.json) covers 55,574 records including 14,791 whole proofs, under a fresh tokenizer. Trace-derived terms, states and actions remain outside this candidate. This is the consumer's review. The producer did not read the entire private D2 register.

D2 staged the three Track E proofs separately and explicitly excluded them from its direct-only trajectory. Five further positive identifiers are now held. Their immutable private exclusion record was matched to the original ordered membership digest. No intersection with the four diagnostic targets. Positive membership never replaces rights review. No weights are approved for release here.

## Withdrawal effective 03:16 UTC · supersedes previous approvals

[Consumer decision 85dc505](https://github.com/plumsirawit/learned-variable-recurrence/blob/85dc505/reports/track_d2/night/withdrawal.json). Seven dense declarations from a work with explicit coding assistant credit reached vocabulary fitting and training. Hold the prior direct pack, vocabulary, tokenizer, all seven seed 29 checkpoints, first tokenized supplement and tokenized pilot projection. Keep the underlying raw E proof receipts intact. No use of prior training artifacts, tokenization or weights. Recovery requires a fresh screened lineage. Keep prior measurements solely as historical evidence.

The [producer rights resolver](../../src/lean_corpus/track_e/rights.py) rejects all 15 public withdrawn identities at the artifact, parent digest and node levels, even if a caller omits private holds. Additional local holds are additive. The ancestry graph still requires independent completeness review. Scan all new source author lines, comments and third-party credits, including possible machine assistance. Preserve counts and private evidence for human review. Corporate affiliation alone is inconclusive. A missing signal cannot certify a teacher-free origin.
