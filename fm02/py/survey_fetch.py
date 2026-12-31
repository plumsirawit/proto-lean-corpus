"""Small-sample fetch for the supply survey (no full downloads until Apex agrees a lane).

usage: survey_fetch.py OUTDIR N
Parquet sources: HTTP range reads of whole row groups from the first train shard until >= N rows (fsspec);
JSONL source: the first N lines of the stream. Writes <name>.sample.jsonl and fetch_meta.json (revision, licence, rows)."""
import sys, os, json, subprocess
import fsspec, pyarrow.parquet as pq
OUT, N = sys.argv[1], int(sys.argv[2]); os.makedirs(OUT, exist_ok=True)
HF = 'https://huggingface.co/datasets'
SRC = {'lwm': ('EPFL-LARA/lean-world-model-sft', '33d697554323d408a59eeb98010105bb69064022', 'data/train-00000-of-00107.parquet', 'apache-2.0'),
       'stp': ('kfdong/STP_Lean_0320', '8759699c72a373a49497cde1341a4a94c3845b2f', 'data/train-00000-of-00010.parquet', 'mit'),
       'leanabell': ('stoney0062/Leanabell-Prover-Traindata-SFT', '1f1faf82920cb8590dc5c8c091dd46ba91a133bf', 'traindata_sft_without_cot.jsonl', 'apache-2.0')}
meta = {}
for name, (repo, rev, path, lic) in SRC.items():
    url = f'{HF}/{repo}/resolve/{rev}/{path}'; n = 0
    with open(f'{OUT}/{name}.sample.jsonl', 'w') as fo:
        if path.endswith('.parquet'):
            with fsspec.open(url, block_size=8 << 20, client_kwargs={'trust_env': True}).open() as fh:
                pf = pq.ParquetFile(fh); meta[name + '_row_groups'] = pf.num_row_groups; meta[name + '_shard_rows'] = pf.metadata.num_rows
                for g in range(pf.num_row_groups):
                    for r in pf.read_row_group(g).to_pylist():
                        fo.write(json.dumps(r, ensure_ascii=False, default=str) + '\n'); n += 1
                    if n >= N: break
        else:
            p = subprocess.Popen(['curl', '-sSL', url], stdout=subprocess.PIPE)
            for line in p.stdout:
                fo.write(line.decode()); n += 1
                if n >= N: break
            p.kill()
    meta[name] = dict(repo=repo, revision=rev, file=path, licence=lic, rows=n)
    print(name, meta[name], flush=True)
json.dump(meta, open(f'{OUT}/fetch_meta.json', 'w'), indent=1)
