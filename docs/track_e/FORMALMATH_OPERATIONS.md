# LVR-FormalMath · current team instructions

23 December 2026 · [Plum’s decision for both repositories](https://github.com/plumsirawit/learned-variable-recurrence/blob/a24f22dab4f566f56755bcda3db3b20c0f7c6dccb06aea4f2c26df600ee50116/reports/handoff/notes_from_director/2026-12-23_formalmath_ownership.md) · [Previous handover](EULER_HANDOFF.md)

This assignment supersedes the inherited division of responsibilities on `lvr-formalmath-euler`. The roles may later pass to human leads under Plum’s direction.

| Agent | Role | Access to the private corpus |
| --- | --- | --- |
| Codex Euler | LVR-FormalMath lead. Own acquisition, intake, processing, admission records, versioning and the private v0.1 build. | Sole agent writer |
| Codex Ribeiro | Independent validation, verification, small data tasks and source evidence. Coordinate directly with Euler. | Read only |
| Codex Zahedi | LVR-Prover lead. Own experiment-specific checks, preparation and paired prover runs. | Read only |
| Claude on Swart | LVR Science lead. Own protocols, experimental design and analysis. | Read only |

## Shared store

Plum designates the private Google Drive folder `proto-lean-corpus` as primary storage. All team agents may read the private LVR-FormalMath corpus. Only Euler writes shared objects, manifests or version pointers. Check effective permissions, including inherited access, before relying on this separation. Never share a writer credential. If permissions cannot distinguish readers, distribute verified read-only copies through approved channels. Keep protected evaluation material separate.

Use private local scratch for computation and derived work. Return independent evidence separately. Euler verifies immutable snapshots after upload and announces the complete manifest last. Readers pin a version. Keep the previous good version available. Review storage with Plum before exceeding 2 TB or earlier if available quota requires it. Do not put data, private locations, credentials or item-level evidence in Git.

## First handover

- Euler records assignments and decisions in [the Euler log](STATUS.md). Reproduce the existing private candidate before switching readers. Keep the private 25 December build separate from ongoing expansion.
- [Ribeiro](https://github.com/plumsirawit/proto-lean-corpus/blob/track-e-ribeiro/docs/track_e/STATUS.md) independently checks the frozen source register, counts and replay evidence. Report discrepancies or missing evidence directly to Euler. Keep prior production queues suspended.
- Track ready time, next owner and blocked reason per batch. Continue unrelated work while awaiting results. Escalate unexplained waits after two expected check-ins or six hours when cadence is unknown. Account for ongoing jobs.
- Keep verification, provenance, training eligibility and redistribution decisions separate. Existing restrictions and deadlines remain. No new compute, bulk acquisition, training, scoring, release or permission changes follow from this note.

## 23 December 2026 · Private delivery amendment

Follow [the director’s inbox instructions](https://github.com/plumsirawit/learned-variable-recurrence/blob/b30827845127ef8d1500ba345ba20ba079ae74049372309b0c4f66ced09bea51/reports/handoff/notes_from_director/2026-12-23_formalmath_inboxes.md). Two private Google Drive inboxes sit alongside the corpus. Zahedi writes new handover batches only to `lvr-inbox-zahedi`. Ribeiro writes new validation and source evidence only to `lvr-inbox-ribeiro`. Euler reads both and remains the only agent writer of `proto-lean-corpus`. These are operating roles. Check effective access before relying on them. No change to sharing or protected custody.

Test each inbox with a harmless fixture and digest confirmation before sending data. Prioritize FM01-H1, the frozen three-source candidate from Zahedi. Coordinate missing evidence with Ribeiro under FM01-R1. Keep the broader internal snapshot separate. Use unique batch IDs, upload each manifest last, verify file sizes and SHA-256 digests against the sender’s announcement, then acknowledge in [STATUS.md](STATUS.md). Preserve originals. Offer Ribeiro a pinned read-only copy for independent validation. Keep private links, IDs, credentials and payloads out of Git.

## 23 December · FormalMath first through 25 December

[Plum’s priority order and review checklist](https://github.com/plumsirawit/learned-variable-recurrence/blob/5da61a7cc69d4e03a7254b1b9322f41d3dd2632aff98c775ed6adc2fd5dcbc4e/reports/handoff/notes_from_director/2026-12-23_december_priorities.md) give LVR-FormalMath highest priority. Euler owns a reproducible private v0.1 by the end of 25 December, Zurich time. Ribeiro independently reloads the pinned candidate, checks counts, source joins and replay evidence, and reports any differences. Keep optional additions and the wider internal inventory separate so they cannot delay the candidate. Prover scaling continues at moderate priority and Science runs autonomously at low priority within existing limits.

Keep directions, methods and concise aggregate progress public on GitHub. Use the approved private Drive folders for all private or large exchanges. Keep actual transfer identifiers, checksums and attestations private. Use the [private confirmation procedure](https://github.com/plumsirawit/learned-variable-recurrence/blob/b6b22c41aff6487211fa71fadf62cfe2c6bf17d52b4b93b5121433c5f87c61a9/reports/handoff/notes_from_director/2026-12-23_formalmath_inboxes.md) for delivery verification. Retain original evidence and avoid duplicate transfers.

Prepare the [dataset card](FORMALMATH_CARD.md), reproducible build and short internal review for Plum. Separate the private inventory from the exact subset cleared for redistribution. Review representative examples, provenance, third-party notices and verification limits before any Hugging Face release. Publication requires Plum’s explicit approval after review. No change to resource or execution permissions.
