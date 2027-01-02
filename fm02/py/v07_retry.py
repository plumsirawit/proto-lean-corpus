"""Replay retry for stalled files (FM02_STALL was the 45 s default in the Wave A chains).

usage: v07_retry.py ids   REPLAY_DIR FLAT_ITEMS OUT_ITEMS        -> items whose replay record is a stall (or missing)
       v07_retry.py merge REPLAY_DIR RETRY_DIR OUT_DIR           -> originals minus stalled ids + retry records (retry wins)
"""
import json, os, sys, glob, subprocess, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v07_pilot import read_jsonl_zst


def recs(d):
    for p in sorted(glob.glob(f'{d}/raw-*.jsonl.zst')):
        for l in read_jsonl_zst(p):
            try:
                yield p, json.loads(l)
            except ValueError:
                pass


cmd = sys.argv[1]
if cmd == 'ids':
    rd, flat, out = sys.argv[2:5]
    seen, stall = set(), set()
    for _, r in recs(rd):
        seen.add(r['id'])
        if 'stall' in str(r.get('exception') or ''):
            stall.add(r['id'])
    n = 0
    with open(out, 'w') as f:
        for l in open(flat):
            it = json.loads(l)
            if it['id'] in stall or it['id'] not in seen:
                f.write(l); n += 1
    print(json.dumps(dict(replayed=len(seen), stalled=len(stall), retry_items=n)))
elif cmd == 'merge':
    rd, rt, out = sys.argv[2:5]
    os.makedirs(out, exist_ok=True)
    for p_ in glob.glob(f'{out}/raw-*.jsonl.zst'):     # never mix with an earlier (single-file) merge
        os.remove(p_)
    retry = {r['id']: r for _, r in recs(rt)}
    C = collections.Counter(retry_records=len(retry), retry_still_stalled=sum('stall' in str(r.get('exception') or '') for r in retry.values()))
    # sharded: one output per original raw file (minus replaced ids) + raw-retry; compare's memory then stays per-shard
    # (2 Jan: a single merged raw-0 made the Nemotron final OOM at 64 GB). Replaced ids never appear twice.
    def zw(path):
        return subprocess.Popen(['zstd', '-q', '-6', '-c'], stdin=subprocess.PIPE, stdout=open(path, 'wb'))
    cur, zp = None, None
    for p, r in recs(rd):
        if p != cur:
            if zp:
                zp.stdin.close(); zp.wait()
            cur = p; zp = zw(f'{out}/{os.path.basename(p)}'); C['shards'] += 1
        if r['id'] in retry:
            C['replaced'] += 1; continue
        zp.stdin.write((json.dumps(r, ensure_ascii=False) + '\n').encode()); C['kept'] += 1
    if zp:
        zp.stdin.close(); zp.wait()
    zp = zw(f'{out}/raw-retry.jsonl.zst')
    for r in retry.values():
        zp.stdin.write((json.dumps(r, ensure_ascii=False) + '\n').encode())
    zp.stdin.close(); zp.wait()
    json.dump(dict(C), open(f'{out}/merge.json', 'w'), indent=1); print(json.dumps(dict(C)))
