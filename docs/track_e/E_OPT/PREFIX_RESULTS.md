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
