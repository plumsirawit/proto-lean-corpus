# E-Opt H3 · original-prefix replay development results

22 December 2026, first completed paired development comparison. The frozen plan
`26e86ce8b363b8cfeb3c2f475e24f272a9b2120d0ebce0c0fc35cd6ff5a29ce6`
selected nine development modules (three prefix complexity strata per source) with
four identical claims per module. Nine disjoint validation modules remain untouched.
Each arm preserved the same exact upstream environment, original declaration
and proof span, semantic module and axiom/reference checks. We alternated arm
order, repeated each group and independently attempted fresh-name replay.
The filesystem cache was shared and its initial state was unmeasured. The
rounds measure fresh process and warmed operation, without claiming cold disk.

## Paired results

The figures are sums of individual group wall times, not concurrent service
elapsed time. CPU totals from individual calls exclude failed calls with
missing time receipts. The complete service cgroup charge includes these calls.

| Source | Claims | Matching / unresolved, each round | Individual wall s R0 / R1 | Batch wall s R0 / R1 | Fresh independent matches |
|---|---:|---:|---:|---:|---:|
| Differential geometry | 12 | 12 / 0 | 65.77 / 60.62 | 18.99 / 16.47 | 12 |
| Class-field theory | 12 | 9 / 3 | 90.93 / 86.10 | 90.97 / 88.93 | 8 |
| InfoGeometry | 12 | 12 / 0 | 69.58 / 66.13 | 17.46 / 17.61 | 9 |
| All | 36 | 33 / 3 | 226.28 / 212.84 | 127.42 / 123.02 | 29 |

There were zero observed disagreements among resolved pairs. Three claims were
unresolved in each round, all from class-field theory. Two module batches
required individual fallback in both rounds. Failed independent fresh checks
remain unresolved for admission. No checks are waived. Matching original-name
receipts alone are insufficient to credit a whole proof.

Aggregate stage wall improvement is 1.78x and 1.73x in the two rounds.
Geometry improves 3.46x and 3.68x, InfoGeometry 3.99x and 3.76x, and
class-field theory shows no improvement. Reported per-call CPU sums are
199.47/190.68 seconds individual and 84.24/83.69 seconds batched; three
individual and five batch/fallback calls per round lack separate CPU receipts.
These incomplete sums do not establish a CPU-efficiency ratio.

## Complete charging and next experiment

The initial instrumentation failure charged one rounded core-second. The
second service completed seven groups before the summary failed on missing
per-call CPU values, charging 749 rounded core-seconds. A bounded successor
used the seven exact immutable group receipts and completed the last two.
It used 508.05 CPU seconds (509 charged), including 145.80 seconds of environment
rehash preparation. Preparation wall 145.86 s, experiment wall 202.49 s,
experiment CPU 362.25 s, peak cgroup memory 3.90 GB. I/O controller absent,
so no physical I/O byte claim. Final aggregate receipt
`5b797767a9b9d71c72fa1ee921ba08eda0459bab92e1d2a9d63134c5ca8c9993`.
The three services cost 1,259 charged core-seconds, plus 3,600 conservative
setup and reconciliation seconds charged to the E-Opt ledger (1.350 total
core-hours out of 128). No GPU time. The failed attempts and all partial
receipts remain preserved.

H3 merits an untouched paired validation for the two productive source classes,
with the complete frozen three-source validation workload and its class-field
failure/fallback controls. Use per-module cgroup accounting if feasible and
retain exact original and independent check requirements. The development sample
does not justify switching universally to batch replay. The class-field failures
need a non-benchmark-specific investigation of local environment and replay
diagnostics. The downstream common cohort has no newly admitted positions at
this frozen observation, so end-to-end improvement and projected CPU efficiency
remain unmeasured. Existing independent screening, rights and proof checks
remain required.

## Untouched validation · completed 22 December

The exact frozen sample commitment matched the development plan. Nine disjoint
modules and 36 claims were measured without outcome-dependent sampling. All
independent fresh checks and both original prefix arms ran again.

| Source | Matching / unresolved, each round | Individual wall s R0 / R1 | Batch wall s R0 / R1 | Fresh independent matches |
|---|---:|---:|---:|---:|
| Differential geometry | 12 / 0 | 66.79 / 59.92 | 19.36 / 16.22 | 12 |
| Class-field theory | 6 / 6 | 100.29 / 96.40 | 100.49 / 100.39 | 5 |
| InfoGeometry | 12 / 0 | 73.63 / 70.12 | 19.06 / 18.65 | 11 |
| All | 30 / 6 | 240.71 / 226.44 | 138.91 / 135.27 | 28 |

No observed disagreements among resolved pairs. Two of nine batches required
individual fallback in each round. Six unresolved claims per round in
class-field theory require further local diagnosis. The validation wall
speedups are 1.73x and 1.67x overall, 3.45x and 3.69x for geometry, 3.86x
and 3.76x for InfoGeometry, 1.00x and 0.96x for class-field. The per-call
CPU totals were 175.39/168.77 seconds individual and 59.87/58.06 seconds
batch, with respectively six and eight missing costs in each round; the
whole-service cgroup charge includes them. The total was 1,095.06 CPU seconds
(1,096 rounded charged), with 144.71 CPU seconds preparation and 950.34
experiment. Preparation wall 144.80 s, experiment wall 267.90 s,
peak cgroup memory 7.56 GB. Zero GPU. Archived receipt
`e9bccd6256dea77cd51283653366ee0ab61478e7344a9261295aabbe046b5c4a`.
Total E-Opt charge including previous failures and conservative setup is
5,955 core-seconds (1.654 core-hours). No outstanding reservation at 22:05 UTC.

The source-specific H3 improvement reproduced on disjoint modules. Use
existing batch replay where productive and retain separate fresh-name checks
and individual fallback. For class-field, no gain established; investigate
memory and prefix complexity before increasing batch size. Across the 72
development and validation claims, 63 resolved paired matches each round
and 57 independently fresh matches. These measures overlap and must not be
summed as admissions. There are zero new downstream admissions on the
unchanged consumer snapshot, and end-to-end speedup remains unmeasured.
