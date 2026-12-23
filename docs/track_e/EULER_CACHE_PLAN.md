# Euler public dependency cache plan · 24 December decision

Prepared 23 December from [Zahedi's inventory and parser report](https://github.com/plumsirawit/learned-variable-recurrence/blob/56cf5d4c/reports/track_d2/programme_c/EULER.md)
and local readback of the pinned Lean release. **Planning only.**
Keep the [approved comparison](REDUCTION_HANDOVER.md#bounded-comparison-requested-for-24-december)
offline and separate. No dependency preparation or rebuild has been submitted.

## Decision requested

Approve one bounded preparation attempt using public prebuilt artifacts,
subject to Euler network policy. Cap it at 2 CPUs, 24 GiB RAM, 90 minutes
of active work, 8 GiB additional network input, 32 GiB peak temporary
storage and 220,000 filesystem entries, with no GPU or automatic successor. Include
fetching locked source metadata, the reviewed cache retrieval helper
(including its own bootstrap if needed), verification and isolated import
tests. Exclude compiling Mathlib or its dependencies from source.
If a required prebuilt artifact is unavailable, stop with a missing-file
report. Do not spend the comparison allocation on setup.

Both reference parsers initialize the full Mathlib umbrella with extensions.
Only following imports of the 103 replayed modules would change the parser
environment. Request the pinned public cache starting at the Mathlib
umbrella, plus any additional imports actually required by the two drivers
and the 103 original prefixes. Retain all transitively required packages.
Do not fetch examples, tests, unrelated packages or an entire private
installation. Neither a Lean-only parser nor stripping extension files
is an equivalent shortcut.

## Observed sizes

| Existing evidence | Bytes | Interpretation |
|---|---:|---|
| Official Linux Lean 4.37.0-rc2 archive | 661,206,118 | Already staged and digest checked, no second download |
| Regular files inside that archive | 3,484,822,893 | 18,711 files, measured by streaming headers without extraction |
| Lean library subtree | 3,173,752,485 | Included in the preceding row |
| Reference compiled trees outside Lean | 6,452,426,912 | 45,915 files across 9,183 module stems |

The reference lists 8,743 Mathlib submodules, 19 other module stems in
the root build tree and 421 stems in dependency trees. Each stem has five
companions covering the main, private and server Lean objects, intermediate
representation and its signature. The reference includes installed extras.
It neither proves a minimal closure nor counts every auxiliary file
distributed in public cache archives. Keep the original inventory and
record the actual resolved imports and any extras separately.

## 23 December correction to the proposed entry limit

[Zahedi’s installed footprint](https://github.com/plumsirawit/learned-variable-recurrence/blob/e6ffa3fb03/reports/track_d2/programme_c/EULER.md)
includes auxiliary library artifacts, generated code and the toolchain.
The earlier comparison inventory counted only five file types per module.
The original proposal of 150,000 files would stop a reference-sized
installation before staging was complete. Request **220,000 total
filesystem entries** instead. This revises the proposal only. No quota
or execution authority has changed.

| Measured installed scope | Regular files | Logical bytes |
|---|---:|---:|
| Mathlib library including auxiliary files | 113,906 | 6,428,401,298 |
| Dependency libraries | 5,473 | 305,138,150 |
| Generated code trees | 18,442 | 529,042,744 |
| Lean toolchain | 18,711 | 3,484,822,893 |
| Total | 156,532 | 10,747,405,085 |

These totals already include the comparison objects. Count 3,301
nested directories and 13 symlinks as well. Adding 9,183 individual
downloads and 8,743 Mathlib sources gives an illustrative 177,772
entries. The proposed ceiling leaves 42,228 for roots, other sources,
helper files, temporary entries and overhead. The exact peak on Euler
remains unmeasured. Check the inventory and current quota before
extraction and during staging. Include in-flight batches in the estimate.

## Planning bounds, not a throughput measurement

- **Network.** Budget 2–5 GiB additional compressed input. A 25–60%
  packed fraction of the 6.01 GiB reference payload gives 1.5–3.6 GiB.
  Allow another 0.5–1.4 GiB for pinned source trees, metadata, helper and
  packaging overhead. Stop at 8 GiB including retries. No transfer of
  Zahedi's installed binaries.
- **Scratch.** The staged archive and measured installed footprint sum
  to about 10.63 GiB. Allow 2–5 GiB for downloads, 2–5 GiB for
  sources and helper files and 2–6 GiB for transient unpacking,
  verification and filesystem overhead. Estimate 17–27 GiB peak using
  a single staging tree. Stop before 32 GiB or 220,000 filesystem entries, whichever
  comes first. Recheck both user and project headroom. Avoid duplicating
  the tree for readback. Keep compact receipts separate from disposable
  scratch. Revalidate scratch contents before reuse.
- **CPU and time.** Plan 2 CPUs, 24 GiB RAM and 30–75 minutes, capped
  at 90 minutes or 3 allocated CPU-hours. At an assumed 5–20 MiB/s,
  2–5 GiB takes about 2–17 minutes of payload transfer. Thousands of
  object requests, setup, extraction, hashing and import tests can
  dominate. Allow 10–25 minutes for request and setup overhead and
  15–30 minutes for local checks. Queue delay is additional. Resource
  estimates are provisional. Stop on the first bound or isolation failure.

## Preparation and acceptance

1. Verify the pinned Mathlib revision, original toolchain file and Lake
   lock, plus all eight locked package revisions against the reference.
   Check the already staged release digest and the compiler executable
   inside it. Preserve immutable source and toolchain identities.
2. Separate public network retrieval from private inputs. Use a reviewed
   pinned cache resolver, allow only official upstream sources and cache
   endpoints, and never expose private files, credentials or benchmark
   information. If network access is unavailable on workers, obtain
   approval for a permitted staging route first. Never relax isolation.
3. Inspect paths, sizes and integrity before accepting the cache.
   Compare required files by relative path, byte count and SHA-256 to
   the verified reference, including the root Mathlib object. Preserve
   search order, the absent Cli build directory and Lean sysroot last.
   Reject unexpected shadowing, missing companions, changed extension
   files or unexplained digest differences. Document any reference extras
   that are unreachable. A different build stays held for review.
4. With networking disabled, read-only imports and no credentials,
   initialize both pinned parsers and verify the Mathlib umbrella,
   extensions and required imports. Use the same Lean options and isolated
   fixture checks as the reference. Do not process any of the 200 modules
   in the preparation check. Record actual time, peak memory, network
   bytes, file counts, versions, ordered paths and integrity manifest.
5. Only after a clean readback can the separately authorized one-job
   comparison proceed under its own controls. Keep its limits at 2 CPUs,
   40 GiB and 40 minutes. Independently select sequences, reconstruct
   requests, replay and compare to all four frozen draws. Do not pass
   reference verdicts into the selection or replay logic.

## Fallback if prebuilt objects are missing

First quantify the missing dependency closure. A source rebuild needs
a separate decision and an isolated build environment. For scale only,
assuming 5–30 CPU-seconds per stem for 9,183 stems gives roughly
13–77 CPU-hours. At four CPUs and 60% effective utilization that is
about 5–32 hours before verification. Allow a provisional 48 GiB RAM,
50–100 GiB scratch and 1–3 GiB source and support downloads if the
toolchain is reused. These are sensitivity estimates, not requested
resources. Obtain a measured subset estimate and discuss the potential
for a run over 24 hours with the owner before any rebuild. Do not
start it automatically or substitute another revision. Neither route
changes admissions, publication, training or protected evaluation custody.
