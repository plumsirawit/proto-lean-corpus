# Palomar source metadata review

24 December 2026 · Ribeiro independent source investigation under Euler's
[registry assignment](https://github.com/plumsirawit/proto-lean-corpus/blob/03824e5/docs/track_e/FORMALMATH_OPERATIONS.md#24-december-2026--director-priorities-for-source-review).
No Lean source acquisition, build, verification run or admission.

## Registry sample

The documented search endpoint returned HTTP 403 from this host. The
official static [index](https://data.palomar-registry.org/browse/index.json),
[year index](https://data.palomar-registry.org/browse/2026.json) and versioned
entry URLs worked. At observation the index recorded 4,099 results and
4,516 versions. Four fixed date strata (8 August, 26 September, 10 November,
23 December) contributed 1, 5, 11 and 157 distinct registry IDs in their
first pages. Selected 1, 3, 4 and 8 entries at evenly spaced positions in
the sorted IDs, using the newest version in each observed page and skipping
benchmark-labelled titles. The 16 versioned records had 16 repositories
and 141 registered theorem-name observations. One repository, Carleson,
already occurs in the Euler survey. These are sampled metadata, with no
claim about overall proof supply or independently eligible records.
For the 16 sampled records, only source, dependency, licensing and count
fields were retained locally.
The initial metadata reader needed a correction for the optional root
project path. The corrected bounded read recovered all 16 records.
The [registry metadata license](https://data.palomar-registry.org/LICENSE)
specifies CC0. The underlying project, imported code, mathematics and
applicable generation terms require their own rights assessment.

Group records by the entire recorded toolchain and dependency revision
tuple. The table reports the registry's theorem-name observations before
any duplicate or eligibility review.

| Lean version | Mathlib revision | Dependency count | Repositories | Observations |
| --- | --- | ---: | ---: | ---: |
| 4.36.0-rc2 | `9d581dfff2e41de989072ea63abf3daf69311520` | 9 | 2 | 51 |
| 4.37.1 | `58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf` | 9 | 2 | 49 |
| 4.36.0 | `fc4f59e577eb1a4956671bc04ac18aaaf8cd842` | 11 | 1 | 18 |
| 4.35.0 | `56a005855ea17e0b0958f73ec801ae140b0a1679` | 9 | 4 | 9 |
| 4.36.0 | `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` | 9 | 2 | 5 |
| 4.35.0 | `56a005855ea17e0b0958f73ec801ae140b0a1679` | 10 | 1 | 3 |
| 4.35.0-rc2 | `065356127b1dc0016f66b7283ce0ce2c4055aa55` | 9 | 2 | 3 |
| 4.35.0-rc3 | `c55e6e786f49471c72fbddbec5415808896aec1e` | 10 | 1 | 2 |
| 4.31.0-rc2 | `0be66d77ba290828a5260d883ace636f56bce89a` | 16 | 1 | 1 |

The four largest sampled entries were checked against their exact upstream
root toolchain files, Lake lock and license bytes. All four declared license
hashes match upstream. All dependency names, normalized GitHub repository
URLs and exact revisions match. Tree counts are Git blob inventory only.

| Registered upstream and version | Lean files / distinct blobs | Source bytes | Registered theorem observations | Grant indication |
| --- | ---: | ---: | ---: | --- |
| [Bipolar triangulations](https://github.com/jacopoborga/DLQG1-bipolar-triangulations-Lean/tree/a170514a1bd78efecfef8c6bf2676d1910afbebd) · [Palomar v1](https://data.palomar-registry.org/entries/PALOMAR-2026-12-23-000138-v1.json) | 2,786 / 2,786 | 39,149,852 | 45 | Apache-2.0 |
| [Tile gcd](https://github.com/Sinity/tile-gcd/tree/2c189d34d038fb6752d32a043109af8b867ee54b) · [Palomar v2](https://data.palomar-registry.org/entries/PALOMAR-2026-12-23-000020-v2.json) | 25 / 25 | 302,076 | 41 | Apache-2.0 |
| [Entangled quantum loops](https://github.com/macgregor-sudo/entangled-quantum-loops/tree/81731d98337fcb01dcb1898badad871b6e1f6fcd) · [Palomar v1](https://data.palomar-registry.org/entries/PALOMAR-2026-12-23-000118-v1.json) | 168 / 168 | 1,860,821 | 18 | Apache-2.0 |
| [Small coalitions](https://github.com/artnoage/p358-small-coalitions/tree/d4ba11bead22557dd29a795e41398e4410b3b2cd) · [Palomar v1](https://data.palomar-registry.org/entries/PALOMAR-2026-12-23-000099-v1.json) | 58 / 58 | 698,937 | 8 | Apache-2.0 |

## Strongest new registered lead

Prioritize the Borga library for a bounded metadata-to-verification pilot.
The pinned [LICENSE](https://github.com/jacopoborga/DLQG1-bipolar-triangulations-Lean/blob/a170514a1bd78efecfef8c6bf2676d1910afbebd/LICENSE)
matches the registration. Its [NOTICE](https://github.com/jacopoborga/DLQG1-bipolar-triangulations-Lean/blob/a170514a1bd78efecfef8c6bf2676d1910afbebd/NOTICE)
credits Jacopo Borga, the mathematical work of Borga and Ewain Gwynne,
and adapted release/documentation infrastructure. Preserve individual
source and dependency notices. The [project metadata](https://github.com/jacopoborga/DLQG1-bipolar-triangulations-Lean/blob/a170514a1bd78efecfef8c6bf2676d1910afbebd/formalization.yaml)
states that the compared library and solutions are complete and that 45
challenge placeholders are statement-only comparison targets. Its
[README](https://github.com/jacopoborga/DLQG1-bipolar-triangulations-Lean/blob/a170514a1bd78efecfef8c6bf2676d1910afbebd/README.md)
describes 90 numbered mathematical items and explicitly records agent
assistance, human supervision and scope choices. These are upstream claims.
Exclude challenge placeholders from proof supply, preserve the cited paper
version and source-specific authorship/terms, and inspect actual dependency
and proof coverage. The registry's 45 compared declarations include
auxiliary results. The 2,786 file records do not imply 2,786 useful proofs.
Original environment is Lean 4.36.0-rc2. No common-target compatibility
or training/redistribution decision is established. The source is absent
from the checked Euler survey by repository name. Exact and family overlap
remain to be measured, including overlap with Formalpedia.

The next-highest sampled entry, Tile gcd, explicitly credits an unchanged
file adapted from [Sinity/odd-tiles](https://github.com/Sinity/odd-tiles)
and published witness dissections. Preserve the [NOTICE](https://github.com/Sinity/tile-gcd/blob/2c189d34d038fb6752d32a043109af8b867ee54b/NOTICE)
and trace those origins before clearance. Both 4.37.1 candidates need
target compatibility review. The existing private candidate's known
adaptation from [Cameron Freer's project](https://github.com/cameronfreer/vaught-conjecture-palomar/tree/c69ad137438e2f656dc057db7ec29c30d481f7b4)
remains an explicit overlap lead. Its current HEAD agrees with the
recorded adaptation upstream, Lean 4.35.0-rc3 and Mathlib `c55e6e786`.
Do not credit that adaptation twice.

## Additional shared-environment lead

The [Anthropic formal-math upstream](https://github.com/anthropics/formal-math/tree/6bb031d7ecd6f25331359cd20e5d4333f389da9b)
was discovered through its published Palomar project instructions. The
pinned README and [root license](https://github.com/anthropics/formal-math/blob/6bb031d7ecd6f25331359cd20e5d4333f389da9b/LICENSE)
provide source metadata. `3sum-apsp`, `eth` and `vp-vnp` share Lean 4.33.1,
Mathlib `0df444a360eaa60ab8c11dca51a86af692955474` and the same nine package
revision tuples. Across the three projects the bounded tree lists 1,810
Lean blobs, 1,810 unique Git blob IDs and 16,662,324 bytes. Their separate
Apache licenses and NOTICE files were read. The [3SUM notice](https://github.com/anthropics/formal-math/blob/6bb031d7ecd6f25331359cd20e5d4333f389da9b/3sum-apsp/NOTICE)
credits third-party papers and permissions. The `eth` and `vp-vnp` notices
document their mathematics and bundled paper terms. The common environment
matches Formalpedia's `envs/0df444a` lead, so cross-source overlap is a
priority. These are current upstream project revisions. Their exact
registered entry revisions and acceptance records remain unconfirmed.
`zeta23` has an older Lean pin and a separately attributed PNT+ adaptation;
the two 4.34.1 projects share another environment and `lattices` is
explicitly outside the upstream's current Palomar submission scope.

Recommendation for Euler is to use metadata-only source prioritization
and then select independently checkable batches from the highest-yield
licensed origins. Do not infer releases, student eligibility, diversity or
throughput from the registry counts. The 16 sampled entries and the
associated upstream lead contribute zero admitted formal pairs today.
