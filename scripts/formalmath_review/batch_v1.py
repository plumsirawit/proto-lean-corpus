"""Native receipt v1. For execution only inside Euler's audited isolation."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
SCHEMA = 'ribeiro-native-v1'


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def compact(x):
    return json.dumps(x, allow_nan=False, sort_keys=True, separators=(',', ':')).encode()


def parse(raw):
    def unique(items):
        value = dict(items)
        need(len(value) == len(items), 'duplicate_key')
        return value
    return json.loads(raw, object_pairs_hook=unique)


def programs():
    return {n: sha((ROOT/n).read_bytes()) for n in ('NativeChain.lean', 'native_controls.py', 'batch_v1.py')}


def graph(obj):
    root, rows = obj
    nodes = []
    used = set()
    for i, row in enumerate(rows):
        tag = row[0]
        refs = {'app':[1,2], 'lam':[2,3], 'forall':[2,3], 'let':[2,3,4],
                'mdata':[2], 'const':[], 'bvar':[], 'fvar':[], 'nat':[], 'sort':[]}
        need(tag in refs, 'constructor')
        copy = row.copy()
        if tag in ('lam','forall','let'):
            copy[1] = None
        for j in refs[tag]:
            idx = row[j]
            need(type(idx) is int and 0 <= idx < i, 'reference')
            used.add(idx)
            copy[j] = nodes[idx]
        nodes.append(sha(compact(copy)))
    need(type(root) is int and root == len(rows)-1 and used == set(range(root)), 'root')
    return nodes[root]


def check(b, wire, raw):
    source, (file, (mode, parent)) = parse(wire)
    data = source.encode()
    need(mode == 'review' and file == b['module_path'] and parent == b['parent'][:2]
         and sha(data) == b['source_frame_sha256'], 'binding')
    verdict, rows = parse(raw)
    steps = b['steps']
    n = len(steps)
    need(verdict == 'compare_receipt' and n and len(rows) == 3*n+3, 'native')
    need(rows[0] == ['inventory',[parent,[b['by_span'],n]]], 'inventory')
    prior = None
    cursor = b['by_span'][0]
    for i, step in enumerate(steps):
        tag, (lo,(hi,(kind,paths))) = rows[1+2*i]
        label, (ids,(end,(pre,post))) = rows[2+2*i]
        need(tag == 'span' and label == 'states' and paths == [step['address']]
             and [lo,hi] == step['span'] and kind == step['kind']
             and cursor <= lo < hi <= parent[1], 'node')
        cursor = hi
        need(ids and len(ids) == len(pre) and len(end) == len(post)
             and [ids,end,pre,post] == [step[k] for k in ('ids_before','ids_after','before','after')]
             and (prior == (ids,pre) if i else len(ids) == 1), 'chain')
        need(rows[1+2*n+i] == ['fresh',[pre,post]], 'fresh')
        need(sha(compact([pre,data[lo:hi].decode()])) == step['pair_id'], 'identity')
        prior = end,post
    need(prior == ([],[]) and cursor == parent[1], 'open')
    tag,a,b2 = rows[-2]
    proof,(pending,(strict,(lean,_))) = rows[-1]
    need(tag == 'graphs' and proof == 'proof' and type(pending) is int and pending == 0
         and lean is True and strict is (a == b2), 'proof')
    need(sha(compact(a)) == b['original_graph'] and sha(compact(b2)) == b['replay_graph']
         and graph(a) == graph(b2), 'graphs')
    return strict


def seal(path, data):
    tmp = path.with_suffix('.partial')
    with tmp.open('xb') as stream:
        stream.write(compact(data)+b'\n')
        stream.flush()
        os.fsync(stream.fileno())
    os.link(tmp, path)
    tmp.unlink()


def preflight(folder, plan, pin):
    # Euler supplies the external isolation receipt. Validate the raw controls again.
    env = (folder/'environment.json').read_bytes()
    need(sha(env) == plan['environment'], 'environment')
    settings = parse(env)
    need(settings['target'] == plan['target'] and settings['binary'] == plan['lean_binary']
         and settings['programs'] == plan['programs'] and settings['isolation'] is True
         and settings['async_elab'] is False and settings['added_project_options'] == [], 'settings')
    control = parse((folder/'controls.json').read_bytes())
    need(control['snapshot'] == pin and control['environment'] == plan['environment'], 'controls')
    for i, expected in enumerate(('compare_receipt','missing','ambiguous','continuation','incomplete','open')):
        directory = folder/f'control{i}'
        raw = (directory/'stdout').read_bytes()
        need(not (directory/'stderr').read_bytes() and control['exits'][i] == 0
             and sha(raw) == control['outputs'][i], 'control_process')
        status, events = parse(raw)
        need(status == expected, 'control_outcome')
        if i == 0:
            need(events[-2][0] == 'graphs' and events[-2][1] == events[-2][2]
                 and sum(row[0]=='fresh' for row in events)==2, 'positive_control')


def batch(path, pin, results, stops, execute=False, deadline=0, limit=0):
    raw = path.read_bytes()
    need(sha(raw) == pin, 'snapshot')
    plan = parse(raw)
    need(plan['schema'] == SCHEMA and plan['programs'] == programs() and stops, 'pins')
    if execute or (results/"controls.json").exists():
        preflight(results, plan, pin)
    if execute:
        need("invented" not in plan and 0 < limit <= 32 and sha(Path('/lean/bin/lean').read_bytes()) == plan['lean_binary'], 'preflight')
    def guard():
        need(not any(os.path.lexists(f) for f in stops), 'STOP')
        if execute:
            need(time.time()+60 < deadline, 'deadline')
    calls = 0
    seen = set()
    for item in plan['items']:
        guard()
        key = item['key']
        need(len(key)==64 and bytes.fromhex(key).hex()==key and key not in seen, 'key')
        seen.add(key)
        src = path.parent/key
        blob = (src/'binding.json').read_bytes()
        wire = (src/'frame.jsonl').read_bytes()
        need(sha(blob)==key and sha(wire)==item['frame'] and wire.count(b'\n')==1
             and wire.endswith(b'\n'), 'input')
        b = parse(blob)
        need(b['target']==plan['target'] and b['lean_binary']==plan['lean_binary']
             and b['checker']==plan['programs'] and b['steps'], 'target')
        body,(name,(mode,span)) = parse(wire)
        need(mode=='review' and span==b['parent'][:2] and name==b['module_path']
             and sha(body.encode())==b['source_frame_sha256'], 'frame')
        dest = results/key
        receipt = dest/'receipt.json'
        context = dict(schema=SCHEMA,key=key,snapshot=pin,environment=plan['environment'],frame=item['frame'])
        if execute:
            if dest.exists():
                continue
            if calls >= limit:
                break
            try:
                dest.mkdir(mode=0o700)
            except FileExistsError:
                continue
            calls += 1
            guard()
            start = time.monotonic()
            with (dest/'stdout').open('xb') as out, (dest/'stderr').open('xb') as err:
                try:
                    code = subprocess.run(['/lean/bin/lean','-j1','-t0','--run',str(ROOT/'NativeChain.lean')],
                                          input=wire,stdout=out,stderr=err,timeout=55).returncode
                except subprocess.TimeoutExpired:
                    code = 'timeout'
            seal(receipt,dict(context,exit=code,seconds=time.monotonic()-start,
                              stdout=sha((dest/'stdout').read_bytes()),stderr=sha((dest/'stderr').read_bytes())))
        reason = 'pending'
        strict = None
        if receipt.exists():
            try:
                r = parse(receipt.read_bytes())
                output = (dest/'stdout').read_bytes()
                errors = (dest/'stderr').read_bytes()
                need(r == dict(context,exit=0,seconds=r['seconds'],stdout=sha(output),stderr=sha(errors))
                     and type(r['exit']) is int and not errors and 0 <= r['seconds'] <= 55, 'process')
                strict = check(b,wire,output)
                reason = 'native_match'
            except (ValueError,KeyError,TypeError,IndexError,OSError,RecursionError) as exc:
                reason = str(exc) if str(exc) in {'process','native','inventory','node','chain','fresh',
                    'identity','open','proof','graphs','constructor','reference','root'} else 'malformed'
        for i,t in enumerate(b['steps']):
            print(compact(dict(context,index=i,pair_id=t['pair_id'],decision=reason,strict=strict,
                               eligible=False)).decode(),flush=True)
        if execute:
            need(reason=='native_match','stop_on_hold')


if __name__=='__main__':
    import argparse
    cli=argparse.ArgumentParser()
    cli.add_argument('plan',type=Path)
    cli.add_argument('pin')
    cli.add_argument('results',type=Path)
    cli.add_argument('--stop',type=Path,action='append',required=True)
    cli.add_argument('--execute',action='store_true')
    cli.add_argument('--deadline',type=int,default=0)
    cli.add_argument('--limit',type=int,default=0)
    batch(**vars(cli.parse_args()))

