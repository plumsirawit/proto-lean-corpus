# Production measurements · 21 December 2026

Use [current offers](STATUS.md) and the [consumer report](https://github.com/plumsirawit/learned-variable-recurrence/blob/6af3dd4/reports/track_e/STATUS.md) for accepted supply. Everything below is private discovery or verification work. No student grants are issued here. The [release policy](RIGHTS.md) applies independently to source works, teachers, processing software, supervision and models.

## E1 · How much of OProofs is repeated?

[OProofs](https://huggingface.co/datasets/OProver/OProofs/tree/3bae0c06157639c0a673679635c669d19c99e906) has 73 train shards. The [authors](https://arxiv.org/abs/2605.17283) describe mixed sources and proof synthesis. The release has no per-row upstream grant or environment column. Its Apache label is insufficient to approve all underlying statements. Treat exact upstream matches as leads for reacquisition and rights review.

The initial five-shard survey covered 388,193 rows. The expanded run covered all 6,804,694. Withhold 1,597 preliminary label hits and retain 6,803,097 rows for text statistics. No empty statement or proof fields. Exact UTF-8 hashes give **1,824,315 statements, 6,746,097 proofs and 6,753,042 pairs**. That is 50,055 repeated pairs and 3.70 distinct pairs per distinct statement. A text key cannot establish family novelty, cleanliness, compilability or origin.

* Use the pinned repository metadata and each training object's LFS identity. Read the last 131,072 bytes, require a single row group and read the two adjacent compressed columns from offset zero through the start of the third column. Check content ranges, lengths and SHA-256. Never decode prompts or reasoning. Hold layout drift. Shard 50 exceeded the initial 90 MiB limit and passed separately at 96 MiB.
* The 219 ranges total 3,794,184,668 bytes including previously cached inputs. The private sorted receipt list hashes to `fb3f3d5ba725938a8594b369656609acd904a6708e487a2457e485ad6c09f8a4`. This binds the discovered byte slices. It does not attest to a full LFS download. Rebuild with [formal_index.rebuild](../../src/lean_corpus/track_e/formal_index.py) in a private directory. Use a fresh output to reproject, or resume matching key files. A clean 12-process local replay took 83.66 s, 913.47 CPU s. The original acquisition and scan took approximately 12 minutes including the retry. No GPU.
* Each key line holds the 64 hex characters of the statement digest then 64 of the proof digest. Sort unique lines in byte order with bounded disk spill, count unique first and last halves independently. No declaration text is needed for this merge. Rechecking and aggregation took 13.19 s, 20.98 CPU s and about 1.5 GiB peak process RSS.

A [second text pass](../../src/lean_corpus/track_e/surface.py) replaced one simple declaration name and collapsed whitespace. Of 6,803,097 label-negative pairs, 8,546 did not match that narrow grammar. The remaining 6,794,551 gave 1,657,014 surface keys. These can still contain comments, imports or other contextual differences. A grammar miss or identical key alone is never a split decision.

Of the label-negative pairs, 6,697,045 statement fields contained imports. Only eight proof fields began with the token sequence tested by the simple `by` prefix check. Marker scans flagged 3,633,500 proof fields and 2,567,133 statement fields for comments, quotation or command syntax. 7,847 proof fields contained possible hole markers. These are overlapping text signals, including possible comments. Do not concatenate or strip these fields blindly. The scan used 18 workers, 123.27 s wall and 1,891.70 CPU s before final unique sorting.

### Statement overlap probes

| Pinned training object | Rows | Label holds | Exact distinct statements | Also in OProofs |
|---|---:|---:|---:|---:|
| [NuminaMath-LEAN](https://huggingface.co/datasets/project-numina/NuminaMath-LEAN/tree/51fa67f1f647ae1ecd81eef9f19306aa8a7b3a94) single shard | 104,155 | 361 | 103,758 | 46,870 |
| [Goedel-Pset](https://huggingface.co/datasets/Goedel-LM/Goedel-Pset-v1/tree/79fc4fbe87b4c694a941bc63ad92dc38d39d41db) first of four | 433,149 | 8 | 432,292 | 46,620 |
| [Lean Workbook](https://huggingface.co/datasets/internlm/Lean-Workbook/tree/2e066e310b2c6d2c27616927ae131f82901c8f1c) wkbk_1009 | 25,214 | 0 | 13,517 | 9,683 |

Three objects verified by full SHA-256, 289,962,699 bytes in total. Only the formal statement column was decoded. The three samples were pairwise disjoint by exact text. Workbook rows include repeated statements across tactics. First-shard results cannot be extrapolated to the rest. Wall time 22.00 s, 19.10 CPU s. Pset carries an MIT grant. Numina and Workbook have Apache cards. Underlying competition and teacher terms still need resolution. The [Goedel SFT](https://huggingface.co/datasets/Goedel-LM/SFT_dataset_v2/tree/da71b450f771880ea314a8860532ee26bf494753) first footer describes 32,315 conversation rows with role and content fields. Hold for a separate code-only extraction pass. Preserve [MathCorpus upstream review](SURVEY.md) per repository and file.

### Original modules

First pilot on 131 additional Lean distribution modules, two proposals each, yielded 143 stable typed pairs and 135 distinct proof texts. The 60% type yield gate stopped expansion after 53.67 s. Paired checks used 606.5 CPU s. All 143 boundaries matched. Restrict the follow-up to 53 modules with two successes each and sample six fresh items where available. Continue with the same 60% type and 40% distinct body thresholds over attempted items, plus module-specific minimum yields. Cap at 32 CPUs, 64 GiB and 110 minutes including the pilot. Preserve errors, local results, syntax, compiled agreement and screening as distinct stages.

## E2 and E4 · Local inference

[Goedel Formalizer](https://huggingface.co/Goedel-LM/Goedel-Formalizer-V2-8B/blob/fe2d362d899601abe79d7d5e95eaa7fe9883a0cb/README.md) and [Goedel Prover](https://huggingface.co/Goedel-LM/Goedel-Prover-V2-8B/blob/dfd02e6271a58375dfbf3ece0175277cf6b6a89a/README.md) both name [Qwen3-8B](https://huggingface.co/Qwen/Qwen3-8B/blob/b968826d9c46dd6066d109eabc6255188de91218/LICENSE). The [base card](https://huggingface.co/Qwen/Qwen3-8B-Base/blob/49e3418fbbbca6ecbdf9608b4d22e5a407081db4/README.md) and teacher cards report Apache-2.0. Reviewed for local evaluation. Exact upstream pretraining data and the original base revision used in tuning are unconfirmed. Preserve terms and output review separately before student use. [Kimina](https://huggingface.co/project-numina/Kimina-Autoformalizer-7B/blob/ddd47cb477d93b3ca990468e1c0d5ad6b60973dd/README.md) remains an alternative with a different base. No checkpoint training.

[Offline driver](../../src/lean_corpus/track_e/teacher.py) uses local safetensors only, greedy generation, seed 41, bf16, one L40S, eight tasks per batch, torch 2.7.1 and transformers 4.55.4. The model directories occupy 32,794,869,054 bytes. Private pins record repo, revision, grant, base, SHA-256 by filename for top-level JSON, TXT and safetensors files, offline evaluation use and empty student uses. File digests were checked against upstream LFS hashes or Git blob IDs at acquisition. Disable remote code and network loading. Set private caches. Decline when free GPU memory is below 21,500 MiB.

| Batch | Attempts | Token cap each | Generated tokens | Decode seconds | Total invocation seconds | First-pass result |
|---|---:|---:|---:|---:|---:|---|
| Translation A | 8 | 256 | 203 | 3.55 | 56.37 | 8 exact |
| Proof A | 8 | 256 | 786 | 8.94 | 54.09 | 8 paired |
| Translation B | 8 | 384 | 242 | 3.16 | 9.95 | 4 exact |
| Proof B | 8 | 384 | 1,483 | 17.51 | 24.20 | 3 paired |
| Translation B revision | 8 | 384 | 254 | 3.49 | 23.91 | 6 exact |

Peak allocated VRAM 17.14 GB. Wall times include load, tokenization and decoding, excluding acquisition and Lean. First two definitive paired verification batches took 23.2 and 20.3 s wall on eight workers, including baseline and fidelity checks. The revised comparison batch took 17.9 s. The first invalid comparison driver and manual repairs are separate diagnostic runs. Throughput depends on cache state and contention. The samples are small and guided.

Adapted 16 exercises from the [Open Logic Project](https://github.com/OpenLogicProject/OpenLogic/tree/0c87d6b912a97f6d74dff9e9425ff52f7fa39bbb/content/sets-functions-relations), CC BY 4.0. Preserve edition credits, license, original locations, modifications and hashes privately. The formalizer saw adapted English and supplied variables, with no reference conclusions. Proof generation used separate frozen formal statements and no proof hints from the controls. Remove line comments only after offline review, keep all raw completions private and check the resulting exact declaration. The translator's placeholder is never a proof.

[Checks](../../src/lean_corpus/track_e/production.py) compare whole quantified types in both directions under fixed binders. Check original and fresh names, outer assignment offsets, closed terms, axiom sets and references separately. An early harness tried applying a whole theorem after introducing its parameters. All eight comparisons failed, were retained and rerun after correcting the harness. The family-union reference required an explicit SetNotation import. Its translation still failed.

* **Meaning.** 12 of 16 matched directly. A separately proved equivalence between empty membership and equality to the empty set supported one more. A revised prompt repaired left inverse direction and an unintended uniqueness assertion. Keep the original equivalent emptiness formulation. Its revised version weakened the hypotheses. Final coverage 15 of 16 across attempts, one unresolved. These controls measure fidelity to the reviewed, typed interpretation.
* **Proofs.** 11 of 16 fixed problems passed unaided after surface cleaning, and two additional manual repairs passed. Repaired a witness extraction and a library name in one proof and an equality direction in another. The baseline had complete proofs for all 16 after correcting the import. Zero marginal theorem coverage. The translation and proof counts cannot be multiplied. No raw output, informal trace or audit field is student-visible.

## E3 · Switching between partitions of an incidence graph

[Constructive generator](../../src/lean_corpus/track_e/incidence.py). Use seed 19 separately for 4 by 5, 5 by 5 and 5 by 6. Request up to 320 graphs per stratum, with a bounded sampling loop. Require a connected bipartite graph with minimum degree two and distinct neighborhoods on each side. Canonicalize under independent row and column permutations, also transposition for square graphs. Assign even indices to routing and odd indices to budgets. Use a graph once. The smaller eight-per-shape trial overlaps the final run.

* Routing proves an equivalence by eliminating a disjunction, unpacking a conjunction and reconstructing the witness in the opposite partition. A mistaken argument order in the first generator failed all 12 initial routing proofs. Retain that failure record. The corrected pilot passed all 24 checks.
* Budgets combine natural-number lower bounds by row and upper bounds by column. A permutation of the edge sum links the intermediate inequalities. Explicit addition monotonicity and transitivity supply the bound.

All **595** final statements and proof texts are distinct and passed isolated paired checks plus syntax boundaries in 143.04 s on 14 workers, 1,386.38 CPU s, peak process RSS 1,354,712 KiB. Routing accounts for 298, median 3,257.5 proof bytes. Budgets accounts for 297, median 562. There is only one proof-reference signature per strategy. Count two related strategies, with strong dependence within each. Avoid simply scaling graph sizes. Keep related examples together in family splits. No evidence of generalization or incremental D2 benefit yet.

## E4 · Metadata to source review

[OAI inventory](../../src/lean_corpus/track_e/oai.py) follows the [official arXiv metadata channel](https://info.arxiv.org/help/oa/index.html). One connection, at least four seconds between live requests, 6 MiB page cap, five pages at most per run. Persist the request, response hash, version dates, attribution, license URI, categories, deletions and continuation token. Use content hashes for immutable snapshots and deduplicate by identifier across update windows. On expired tokens replay the date window in a fresh directory. The dates refer to metadata changes. The record-level license does not certify every historical version.

Two completed math windows for 3–5 and 6–9 February 2025 yielded 1,135 identifiers and 2,036 version entries. Metadata triage puts 403 CC BY 4.0 and 17 CC0 labels on the review list. 620 YELLOW, 95 RED. No full text acquired. Check the selected version, actual license and attribution, author objections and nested sources before acquiring a document. A candidate label gives no training permission. Keep version-specific permission separate from AI consent.

## Audit and resource ledger

Private review inventory index SHA-256 `3eaa8354d7e99ef93a0b0ffabb3172ff88eeea7d2560b05aefb68b49083732a2`. Sixteen linked records cover model and tokenizer terms, parent model cards, text sources and modifications, raw inference attempts, failed and repaired checks, constructor trials, source probes and bibliography. All student uses empty. These review records cannot substitute for an objective-specific GREEN graph.

The first production window consumed about 41 GiB local scratch including pinned teacher files, indexes and duplicate-check workspaces. Private timestamps, receipts, limits and logs are retained separately. No protected scores, remote inference, paid API, weight release or student run.

### Additional acquisition evidence · 18:52 UTC

The [OProver construction description, section 2.2](https://arxiv.org/html/2605.17283v1) names Numina, Workbook and Goedel among the inputs. The [model card](https://huggingface.co/m-a-p/OProver-8B) also identifies autoformalized web and repository sources. The observed intersections are consistent with those reports. They cannot identify each record's upstream lineage, whether a theorem was re-proved or which teacher produced a proof. Prioritize checked direct upstream grants and treat these data as separate from approved training material.

The 53-module follow-up reached its per-module ceilings or exhausted proposals after 2,394 additional attempts. Paired Lean and syntax checks retained 2,238 distinct types and 2,126 distinct proof bodies. Paired checks consumed 15,080.06 CPU seconds. Wall time through the parser was 1,001.66 seconds. Separate compiled inspection used 172 groups with recursive splitting. Quarantine 371 support disagreements and four unresolved declarations. 1,863 declarations matched. Preserve structural duplicates against previous batches for custodian reconciliation.

### MathCorpus index-wide reconciliation · 18:53 UTC

Pinned [lean-source](https://huggingface.co/datasets/MathCorpus/lean-source/tree/d59c6aa1bd923f1c7479c1bba09058f3f1cfefb6) manifests only. Verified all 149 file digests, 406,458,934 bytes including two cached manifests, in 16.73 seconds. Decode repository, commit, hash and size columns. No source blobs, paths, contents or benchmark queries. Two initial count checks failed because manifests enumerate all files. Reconcile against each revision's file count and separately retain its publication count.

The [census](../../src/lean_corpus/track_e/manifest_inventory.py) reconciled 9,108,143 path records across 11,365 revisions to 6,093,615 distinct file hashes. The publisher lists 9,108,105 published path records. The 38-record difference spans 21 revisions. Hold all 186,434 path records of those revisions, including any shared content hash until per-source review. The local aggregate replay took 45.52 s, 46.62 CPU s and 1,291,004 KiB peak RSS.

| Disjoint hash inventory | Files |
|---|---:|
| Only candidate GREEN hints at complete revisions | 5,781,844 |
| Only YELLOW hints at complete revisions | 124,596 |
| Both GREEN and YELLOW hints, complete revisions | 2,274 |
| At least one partially published revision | 184,901 |

These are file hashes. They cannot estimate proof counts, clean tokens or redistribution permissions. The first group represents 120,361,842,510 bytes before compression. Check upstream repository, exact file, nested provenance, objections and environment before use. No approval by majority license. Private census digest `77bf5d64bce2518c12013c1a9b3412b30368c563d37d4823e799409d3aa4fad9`.

## Resumable production on ribeiro

The active reservation runs through 31 December 2026 Zurich time. Stop production at 22:50 UTC and all activity by 22:59:59 UTC on that date. The unchanged half-hour check-in cadence ends at 22:35 UTC on 31 December. Existing workload cutoffs, cumulative compute budgets, research permissions and STOP conditions remain binding. Do not replay expired jobs automatically.

The [dispatcher](../../src/lean_corpus/track_e/worklist.py) accepts ordered local Python stages from a trusted launcher only. A separate user service owns each queue. A nonblocking lock prevents duplicate supervisors for the same root. The first invocation binds the scripts, arguments, dependencies, order and absolute deadline. Cached work is private. Each producer checks its own pins and writes per-item receipts before advancing a summary. Reentry skips completed stages. A supervisor crash can resume the current stage under its original cutoff. Failed stages and their children stay held or skipped. Independent work continues. The supervisor checks a common stop marker and deadline and the service bounds the whole process tree. There is no inference about new work after the last stage.

* **Lean distribution** excludes the previous pilot and volume attempts and earlier staged identities. This pass includes shorter terms. Try three then eight proposals where available. Continue a module with at least half stable replays and one third distinct bodies. Stop expanding a stratum below 40% normalized type or 32% distinct body yield after 64 attempts. Check syntax separately. Only modules on the existing compiled comparison list can proceed to that check. Remaining work is local evidence only.
* **Constructive logic** uses [minimal transversals](../../src/lean_corpus/track_e/blocker.py). For five or six propositions, form the irredundant disjunction of conjunctions from a connected antichain. Compute the dual conjunction of disjunctions using all minimal sets meeting every edge. Prove the two directions by selecting witnesses and splitting on a clause still unmet. Quotient vertex renaming and exchange of duals before generation. Seed 21. Check outer value spans and replay both names. Advance from 16 to 256 to 1,576 cumulative targets only with at least 97% success and zero repeated successful type digests. Count one template and measure dependency signatures separately.
* **Acquisition** deduplicates the four weekly arXiv OAI windows from 10 February to 9 March 2025 against the earlier inventory by identifier. Metadata only. On the fixed MathCorpus revision, count a hash once if all its occurrences belong to one repository revision, its size is 500–256,000 bytes and the upstream manifest is complete. Rank works with a permissive hint and at least ten such hashes after a repository-name risk filter. This is a sampling priority. It establishes neither licensing nor theorem novelty.
* Review direct grant and project notes before sampling. For the first three selected projects, restrict paths to the chosen mathematical subtrees, reject risk labels and take the first 12 by deterministic row digest among deduplicated files of 2,500–128,000 bytes. Expand to 128 per source only with at least one third showing theorem or lemma syntax without hold markers. Require size and SHA-256 agreement against each manifest. Preserve source, notices, upstream pins and provenance separately. No external code execution or grants at intake.
