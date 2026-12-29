# LVR-FormalMath v0.5 decision packet

30 December 2026 · For Plum through the LVR director

Keep all three v0.5 pools held. Carry forward the published Mathlib v0.4 baseline and prepare the cleared Formalpedia subset for release, pair training and a separate statement-only self-training pool. Each use requires Plum's approval of the exact package for that use. The release package is targeted for about 8 January 2027. [Declared-licence decision](https://github.com/plumsirawit/learned-variable-recurrence/commit/230f4e2c) · [Accepted exclusions and residual audit](https://github.com/plumsirawit/learned-variable-recurrence/commit/555311ebb096a4ec62b84bb33a2e361a67f5896e05e7dbf42c97029271e430ee)

| Source | Verified input counts | Rights rating and recommendation |
| --- | --- | --- |
| Mathlib v0.4 baseline | 6,651 file outcomes, 3,438,698 raw events, 1,160,027 pair occurrences and 931,060 distinct pairs. The release preserves 2,710 file exclusions. | Apache-2.0 under the declared-licence policy. The exact v0.4 publication was approved and passed isolated screening with zero remaining flags. Carry its approved content into the proposed v0.5 release. Hold any new pair-training or statement-only pool for its own screening, coverage and exact owner approval. Historical split and exposure warnings carry forward. |
| Formalpedia | Cutoff of 39,655 file receipts and 37,753 statement paths, with 71,059,671 pair occurrences and 18,984,456 distinct raw pairs. The successful-trace projection has 37,732 statements and 39,634 proof files. Its pre-exclusion trace candidate has 157,545,078 events, 71,058,579 pair occurrences and 18,983,544 distinct raw pairs. | Permissive under the publisher's Apache-2.0 declaration and Plum's policy. Prepare each of the three uses after the applicable eligibility checks. Keep the 21 failed or partial outcomes outside the projection, along with publisher exclusions and existing sketch, open-dependency and quarantine holds. The statement-only pool also excludes the 127 disproved propositions in the projection. |

The pinned Formalpedia export states, “Everything in this repository is licensed under Apache 2.0.” AI-generated submissions remain undocumented in the platform terms, a recorded gap under Plum's decision. Crossref and DataCite lookup completed through the approved route. Of 164 DOI values, 124 matched exactly, 116 through Crossref and eight through DataCite. Sixty-four exact records included licence or rights metadata. The 40 unresolved values are bibliographic gaps. The declared-licence decision governs the rating. [Pinned publisher declaration](https://github.com/prove2me/formalpedia/blob/919d330fa98a790175cff0dde487f3b2602b875f/README.md) · [Publisher-policy evidence](https://github.com/plumsirawit/learned-variable-recurrence/blob/230f4e2c/reports/handoff/notes_from_director/2026-12-29_declared_licence_policy_v05.md) · [Mathlib v0.4 revision](https://huggingface.co/datasets/plumsirawit/LVR-FormalMath-v0.4/tree/462fc86c91cbda13000023d2bdb4488a1f81a96b)

## Formalpedia contamination evidence

The isolated comparison covered the full successful-trace projection, with zero exact surface flags and zero unmatchable rows. The normalized statement checks flagged 212 distinct rows across families. The table incorporates the director's keep ruling on the earlier PutnamBench NEAR item. Rows can appear in more than one family.

| Family | Flagged statements | SAME | NEAR | GENERAL | UNRELATED |
| --- | ---: | ---: | ---: | ---: | ---: |
| miniF2F Valid ∪ Test | 55 | 1 | 0 | 1 | 53 |
| PutnamBench | 143 | 0 | 0 | 1 | 142 |
| Development panel | 92 | 2 | 0 | 0 | 90 |

The development-panel normalized proof check flagged 19,740 proof files, including 76 linked to flagged statements and 19,664 proof-only flags. All 40 sampled proof-only flags were artifacts. Plum dropped proof-only flags as a class. The accepted exclusions remove the SAME statements and every linked proof from all uses. [Review criteria and rulings](https://github.com/plumsirawit/learned-variable-recurrence/blob/555311ebb096a4ec62b84bb33a2e361a67f5896e05e7dbf42c97029271e430ee/reports/handoff/notes_from_director/2026-12-29_v05_flag_review_criteria.md)

| Targeted check | Coverage | Labelled result |
| --- | --- | --- |
| Lean Workbook α-renamed signatures vs miniF2F | 2,188 candidate statements and 488 references | 1 SAME, previously identified |
| FamousTheorems declared Mathlib names vs development panel | 603 named candidates of 800 and 710 references | 8 SAME, 7 newly identified |
| FamousTheorems signatures without declared names vs development panel | 197 candidates, of which 178 normalized, and all 710 references normalized | 0 exact α-signature hits and 19 unresolved candidate signatures |

Across the 219 distinct reviewed statements used for the back-test, the frozen signature-window rule found 2 of 10 SAME items. Adding the two targeted signals found 9 of 10. Both approaches produced zero false flags among the 209 GENERAL or UNRELATED items in that set. One known SAME item used a different declared Mathlib name. Whole-corpus recall remains unmeasured. The residual run finished before the 31 December noon cutoff. Its 19 normalization gaps remain open and must be identified and withheld or resolved before freezing Formalpedia. Type-level matching is outside the current gate.

The applied exclusion manifest removes 10 statements and their 10 linked proofs from every Formalpedia pool. The bound candidate views retain 37,722 statements and 39,624 proof files. The statement-only view has 37,595 proved propositions before the remaining freeze checks. The manifest SHA-256 is `4e215cba300afe72b0f826b30e36aef14fc1fac0e4a323e0b08109a46685ed56`.

## Open gates and owner decisions

| Gate | Work before approval | Exact decision for Plum |
| --- | --- | --- |
| Shared freeze | Recheck the latest Formalpedia snapshot, retain publisher exclusions and existing holds, retain the accepted exclusions and identify and withhold or resolve the 19 remaining signature gaps, and verify the combined candidate with both release screens. Preserve source attribution and existing Mathlib exclusions. | Confirm the disposition of the 19 unresolved signatures through the director and authorize any further isolated work needed to identify or resolve them. The authorized DOI readback is complete. |
| Redistribution | Build the four Parquet configurations with per-source counts, the card, LICENSE, NOTICE, attribution and removal-request route. Verify offline loading. Ribeiro's audit is advisory. | Approve redistribution and upload of the exact v0.5 release package by digest. |
| Pair training | Identify the exact screened pool and its permitted use, with applicable live training coverage and separate source counts. | Approve the exact pair-training pool and its use. |
| Statement-only self-training or RLVR | Produce a separate private Formalpedia theorem-statement manifest from the screened candidate, excluding disproved propositions and all held items. Verify its count and digest. Any Mathlib-derived statement pool requires its own review. | Approve the exact statement-only pool for Programme C2 and its use. |

v0.6 remains a lower-priority, GREEN-only acquisition track. No exact new source slice has cleared. [Producer milestone](2026-12-27_formalmath_programmes_a_to_c.md) · [Aggregate custody and comparison record](STATUS.md)
