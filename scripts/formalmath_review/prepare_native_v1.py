"""Offline historical gate adapter. Pass trusted paths and the sealed archive SHA."""
from batch_v1 import compact, need, parse, programs, SCHEMA, sha
import gzip
import io
from pathlib import Path
import sys
import zipfile


def prepare(packet, commitment, reference, tree, dest, binary, environment):
    need(sha(packet.read_bytes()) == commitment, 'gate pin')
    gate = zipfile.ZipFile(packet)
    index = parse(gate.read('index.json'))
    with zipfile.ZipFile(reference) as archive:
        with zipfile.ZipFile(io.BytesIO(archive.read('reference/draw/bindings.zip'))) as traces:
            names = {sha(traces.read(n)):n for n in traces.namelist() if n.endswith('.gz')}
            files = {}
            for dec in index['decisions']:
                name = 'parents/'+dec['member']
                if name not in files:
                    data = gate.read(name)
                    item = parse(data)
                    path = parse(gzip.decompress(traces.read(names[item['key'][1]])))['file']
                    need(path.startswith('Mathlib/') and '..' not in Path(path).parts and path.endswith('.lean'), 'path')
                    source = (tree/path).read_bytes()
                    need(sha(source)==item['key'][0], 'source')
                    files[name] = item,path,source,sha(data)
    items = []
    dest.mkdir(mode=0o700)
    for ordinal,dec in enumerate(index['decisions']):
        item,path,src,pin = files['parents/'+dec['member']]
        x = item['records'][dec['record']]
        q = x['parent']
        chosen, = [s for s in q['selection'] if s['reason']=='selected']
        j,k = chosen['index']
        seq = q['inventory'][j][2][k]
        body = src[:item['prefix_end']]+b'\n'
        frame = compact([body.decode(),[path,['review',q['bounds'][:2]]]])+b'\n'
        steps = []
        need(x['verdict']==dec['result']=='match' and q['decl']==dec['declaration'], 'unbound')
        for (lo,hi,pair),(l,r,_,kind),node,state in zip(
                dec['chain'],seq[2],x['records'][:-1:2],x['records'][1:-1:2],strict=True):
            a,b,ids,end,pre,post = state
            need([lo,hi]==[l,r]==[a,b] and node[:4]==['nodes',a,b,1], 'span')
            candidate, = node[4]
            need(sha(compact([pre,src[lo:hi].decode()]))==pair, 'identity')
            steps.append(dict(span=[lo,hi],kind=kind,address=candidate[0],pair_id=pair,before=pre,
                              after=post,ids_before=ids,ids_after=end))
        binding = dict(target=index['target'],checker=programs(),lean_binary=binary,
                       producer_archive=commitment,member_digest=pin,record=dec['record'],
                       source_sha256=item['key'][0],trace_sha256=item['key'][1],module_path=path,
                       source_frame_sha256=sha(body),prefix_end=item['prefix_end'],parent=q['bounds'],
                       by_span=seq[:2],declaration=q['decl'],steps=steps,
                       original_graph=x['comparison']['original'],replay_graph=x['comparison']['replay'])
        raw = compact(binding)
        key = sha(raw)
        directory = dest/key
        directory.mkdir(mode=0o700)
        (directory/'binding.json').write_bytes(raw)
        (directory/'frame.jsonl').write_bytes(frame)
        items.append(dict(key=key,frame=sha(frame),ordinal=ordinal))
    need(len(items)==32 and sum(len(d['chain']) for d in index['decisions'][3:])==82, 'cohort')
    for title,subset in [('confirmed',items[:3]),('pending',items[3:])]:
        data = compact(dict(schema=SCHEMA,items=subset,target=index['target'],programs=programs(),
                            lean_binary=binary,environment=environment))
        (dest/(title+'.json')).write_bytes(data)
        print(title,len(subset),sha(data))


if __name__=='__main__':
    packet,pin,reference,tree,dest,binary,env=sys.argv[1:]
    prepare(Path(packet),pin,Path(reference),Path(tree),Path(dest),binary,env)
