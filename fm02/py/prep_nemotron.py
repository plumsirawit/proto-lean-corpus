"""Nemotron-Math-Proofs-v1 (nvidia, @3b328da0; dataset CC-BY-SA-4.0, per-row `license` field kept).
Streams data/lean.jsonl. For each row with a proof: the final lean4 block of the last assistant message. Kept if it has
no sorry/admit, restates the theorem statement (whitespace-normalized) and keeps every prompt definition verbatim.
At most 2 proofs per statement (uuid), preferring those without native_decide, then shorter. maxHeartbeats capped.
Flags for the vacuity screen: n_local_defs, placeholder_def (a prompt def whose body is `True`/`False`).
usage: prep_nemotron.py map LEAN_JSONL OUTDIR TASK NT   (byte range TASK/NT of the file, newline-aligned)
       prep_nemotron.py reduce OUTDIR NT                 (merge map-*.jsonl; best 2 proofs per statement)
       prep_nemotron.py pass2 OUTDIR                     (items_p2.jsonl from pass2_candidates.jsonl)"""
import sys, os, json, re, collections, signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of, norm_statement, digitmask, h

REV = 'hf:nvidia/Nemotron-Math-Proofs-v1@3b328da00f8d4884d350fb13ef55750426e990d1'
BLOCK = re.compile(r'```lean4?\s*\n(.*?)```', re.S)
HB = re.compile(r'set_option\s+maxHeartbeats\s+(\d+)')
DEF = re.compile(r'(?ms)^(?:noncomputable\s+)?(?:def|abbrev|structure|inductive|class|instance)\b.*?(?=^\S|\Z)')
ws = lambda s: re.sub(r'\s+', ' ', s or '').strip()


def cap(code):
    return HB.sub(lambda m: 'set_option maxHeartbeats 400000' if int(m.group(1)) in (0,) or int(m.group(1)) > 400000 else m.group(0), code)


DECL_START = re.compile(r'^(?:/--.*?-/\s*\n)?(?:@\[[^\]]*\]\s*)?(?:noncomputable\s+|private\s+|protected\s+)*(def|abbrev|structure|inductive|class|instance)\b', re.S)
CMD_LINE = re.compile(r'^(?:/--|@\[|noncomputable\b|private\b|protected\b|def\b|abbrev\b|structure\b|inductive\b|class\b|instance\b|theorem\b|lemma\b|example\b|open\b|section\b|namespace\b|end\b|universe\b|variable\b|set_option\b|import\b|attribute\b|/-|--)')
DANGLING_DOC = re.compile(r'/--(.*?)-/(\s*\n)(?=(?:section|namespace|universe|variable|open|set_option|end|noncomputable\s+section)\b)', re.S)


def assemble_fix(code):
    """Meaning-preserving normalisation of Nemotron proof blocks: (1) a docstring dangling before a non-declaration
    command becomes a plain comment; (2) a later verbatim repeat of a definition block is dropped (first kept)."""
    notes = []
    new = DANGLING_DOC.sub(lambda m: '/-' + m.group(1) + '-/' + m.group(2), code)
    if new != code:
        notes.append('dangling_docstring_to_comment'); code = new
    lines = code.split('\n'); starts = [i for i, l in enumerate(lines) if l and not l[0].isspace() and CMD_LINE.match(l)]
    # a docstring opening belongs to the block it precedes
    blocks, i = [], 0
    bounds = starts + [len(lines)]
    for a, b in zip(bounds, bounds[1:]):
        blocks.append('\n'.join(lines[a:b]))
    head = '\n'.join(lines[:starts[0]]) if starts else code
    seen, out, dropped = set(), [], 0
    pending_doc = None
    for blk in blocks:
        if blk.lstrip().startswith('/--') and blk.rstrip().endswith('-/'):
            pending_doc = blk; continue
        full = (pending_doc + '\n' + blk) if pending_doc else blk
        pending_doc = None
        if DECL_START.match(blk.lstrip()):
            k = ws(re.sub(r'/--.*?-/', '', blk, flags=re.S))
            if k in seen:
                dropped += 1; continue
            seen.add(k)
        out.append(full)
    if pending_doc:
        out.append(pending_doc)
    if dropped:
        notes.append(f'dropped_repeated_defs={dropped}')
        code = ('\n'.join([head] + out) if starts and starts[0] > 0 else '\n'.join(out))
    return code, ';'.join(notes)


def lines_in_range(path, task, nt):
    size = os.path.getsize(path); lo = size * task // nt; hi = size * (task + 1) // nt
    with open(path, 'rb') as f:
        if lo:
            f.seek(lo - 1)
            if f.read(1) != b'\n':
                f.readline()            # partial line belongs to the previous task
        while f.tell() < hi:
            l = f.readline()
            if not l:
                break
            yield l.decode('utf-8')


def do_map(inp, OUT, task, nt):
    C = collections.Counter(); parents = {}
    fo = open(f'{OUT}/map-{task:04d}.jsonl', 'w')
    def _alarm(*a):
        raise TimeoutError
    signal.signal(signal.SIGALRM, _alarm)
    for line in lines_in_range(inp, task, nt):
        C['rows'] += 1
        signal.alarm(5)                 # per-row guard: some rows make the statement regexes backtrack for hours
        try:
            map_row(line, C, parents, fo)
        except TimeoutError:
            C['skip_row_timeout'] += 1
        finally:
            signal.alarm(0)
    fo.close()
    json.dump(dict(C), open(f'{OUT}/map-{task:04d}.stats.json', 'w'))


def map_row(line, C, parents, fo):
    if True:
        try:
            r = json.loads(line)
        except ValueError:
            C['bad_json'] += 1; return
        C['lic_' + str(r.get('license'))] += 1
        fs = r.get('formal_statement') or ''
        m = re.search(r'(?m)^\s*(?:theorem|lemma)\s+(\S+)', fs)
        if not m:
            C['no_theorem'] += 1; return
        name = m.group(1); uid = r['uuid']
        if uid not in parents:
            ps = statement_of(fs, name) or ''
            ns = norm_statement(ps)
            # lean_header also carries the problem's defs and docstring, which the proof restates: keep only the preamble
            hdr = '\n'.join(l for l in (r.get('lean_header') or '').split('\n') if re.match(r'\s*(import|set_option|open)\b', l))
            defs = [ws(d) for d in DEF.findall(fs.split(m.group(0).strip())[0])] if m.group(0).strip() in fs else []
            placeholder = any(re.search(r':=\s*(True|False)\s*$', d) for d in defs)
            parents[uid] = dict(parent_id='nem:' + uid, theorem=name, statement=ps, norm=ns, norm_sha256=h(ns),
                                family_id='dm:' + h(digitmask(ns))[:16], source=r.get('source'), licence=r.get('license'),
                                n_local_defs=len(defs), placeholder_def=placeholder, fs_sha256=h(ws(fs)), _defs=defs, _hdr=hdr)
            fo.write(json.dumps(dict(kind='parent', uid=uid, P={k: v for k, v in parents[uid].items() if not k.startswith('_')}), ensure_ascii=False) + '\n')
        msgs = r.get('messages') or []
        asst = [x.get('content') or '' for x in msgs if x.get('role') == 'assistant']
        if not asst:
            C['no_proof'] += 1; return
        ab = BLOCK.findall(asst[-1])
        if not ab:
            C['no_block'] += 1; return
        proof = ab[-1]
        if re.search(r'\bsorry\b|\badmit\b', proof):
            C['skip_sorry'] += 1; return
        P = parents[uid]
        qs = statement_of(proof, name)
        if qs is None or ws(qs) != ws(P['statement']):
            C['skip_statement_mismatch'] += 1; return
        wp = ws(proof)
        if not all(d in wp for d in P['_defs']):
            C['skip_def_changed'] += 1; return
        code = proof if re.search(r'(?m)^\s*import\s', proof) else P['_hdr'] + '\n' + proof
        fo.write(json.dumps(dict(kind='proof', uid=uid, code=cap(code)), ensure_ascii=False) + '\n')
        C['proof_candidates'] += 1


def do_reduce(OUT, nt):
    C = collections.Counter(); parents = {}; best = collections.defaultdict(list); seen = collections.defaultdict(set)
    f2 = open(f'{OUT}/pass2_candidates.jsonl', 'w')     # Pass 2 (remaining variants) without re-reading 29.5 GB
    for t in range(nt):
        for k, v in json.load(open(f'{OUT}/map-{t:04d}.stats.json')).items():
            C[k] += v
        for line in open(f'{OUT}/map-{t:04d}.jsonl'):
            r = json.loads(line)
            if r['kind'] == 'parent':
                parents.setdefault(r['uid'], r['P']); continue
            code = r['code']; k = hash(ws(code))
            P = parents.get(r['uid'])
            # group by normalized statement; statements that depend on prompt-local defs are never merged
            # with local defs: the whole formal statement (defs + theorem, whitespace-normalized) is the problem identity
            g = (P['norm_sha256'] if not P.get('n_local_defs') else 'fs:' + P['fs_sha256']) if P and P.get('statement') else 'uid:' + r['uid']
            if k in seen[g]:
                C['dup_code'] += 1; continue
            seen[g].add(k); C['distinct_proofs'] += 1
            L = best[g]; L.append((code, r['uid']))
            L.sort(key=lambda c: ('native_decide' in c[0], len(c[0]), c[1]))
            if len(L) > 2:
                code2, uid2 = L.pop(); C['dropped_over_2'] += 1     # definitively outside the best 2: keep for Pass 2
                f2.write(json.dumps(dict(g=g, uid=uid2, code=code2), ensure_ascii=False) + '\n')
    f2.close()
    n = 0
    PDEF = re.compile(r'(?m)^\s*(?:noncomputable\s+)?(?:def|abbrev)\b[^\n]*?:=\s*(True|False)\s*$')
    with open(f'{OUT}/items.jsonl', 'w') as fo:
        for g, L in best.items():
            for j, (code, uid) in enumerate(L):
                P = parents[uid]
                code, anote = assemble_fix(code)
                C['assembly_fixed'] += bool(anote)
                fo.write(json.dumps(dict(id=f'nemotron:{n}', source='nemotron-math-proofs-v1', source_revision=REV,
                                         source_licence=(P['licence'] or 'cc-by-sa-4.0').lower(), theorem=P['theorem'], code=code,
                                         parent_id=P['parent_id'], family_id=P['family_id'], family_method='digitmask_normalized_statement',
                                         norm_statement_sha256=P['norm_sha256'], statement_match=True, subject=P['source'],
                                         selection_rank=j, placeholder_def=bool(P['placeholder_def'] or PDEF.search(code)), n_local_defs=P['n_local_defs'], assembly_note=anote),
                                    ensure_ascii=False) + '\n')
                n += 1
    C['items'] = n; C['statements_with_proof'] = len(best); C['parents'] = len(parents)
    C['distinct_formal_statements'] = len({('fs:' + P['fs_sha256']) if P.get('n_local_defs') else P['norm_sha256'] for P in parents.values()})
    with open(f'{OUT}/parents.jsonl', 'w') as f:
        for P in parents.values():
            f.write(json.dumps(P, ensure_ascii=False) + '\n')
    C['placeholder_parents'] = sum(P['placeholder_def'] for P in parents.values())
    C['parents_with_local_defs'] = sum(P['n_local_defs'] > 0 for P in parents.values())
    json.dump(dict(C), open(f'{OUT}/prep_stats.json', 'w'), indent=1)
    print(json.dumps(C, indent=1))


def do_pass2(OUT):
    """Pass 2 items from pass2_candidates.jsonl (variants outside the best 2 per statement). Two streaming passes:
    rank within statement by the Pass 1 order (native_decide last, then shorter, then uuid; rank 2, 3, ...), then emit
    items 'nemotron-p2:<line>' with the same fields as Pass 1."""
    C = collections.Counter(); keys = []
    with open(f'{OUT}/pass2_candidates.jsonl') as f:
        for i, line in enumerate(f):
            r = json.loads(line)
            keys.append((r['g'], 'native_decide' in r['code'], len(r['code']), r['uid'], i))
    keys.sort(); rank = [0] * len(keys); prev, j = None, 2
    for g, _, _, _, i in keys:
        j = j + 1 if g == prev else 2; prev = g; rank[i] = j
    del keys
    want = set()
    with open(f'{OUT}/pass2_candidates.jsonl') as f:
        for line in f:
            want.add(line[line.find('"uid": "') + 8:].split('"', 1)[0])
    parents = {}
    for line in open(f'{OUT}/parents.jsonl'):
        P = json.loads(line); uid = P['parent_id'][4:]
        if uid in want: parents[uid] = P
    del want
    PDEF = re.compile(r'(?m)^\s*(?:noncomputable\s+)?(?:def|abbrev)\b[^\n]*?:=\s*(True|False)\s*$')
    with open(f'{OUT}/pass2_candidates.jsonl') as f, open(f'{OUT}/items_p2.jsonl', 'w') as fo:
        for i, line in enumerate(f):
            r = json.loads(line); P = parents[r['uid']]
            code, anote = assemble_fix(r['code'])
            C['assembly_fixed'] += bool(anote); C['items'] += 1
            fo.write(json.dumps(dict(id=f'nemotron-p2:{i}', source='nemotron-math-proofs-v1', source_revision=REV,
                                     source_licence=(P['licence'] or 'cc-by-sa-4.0').lower(), theorem=P['theorem'], code=code,
                                     parent_id=P['parent_id'], family_id=P['family_id'], family_method='digitmask_normalized_statement',
                                     norm_statement_sha256=P['norm_sha256'], statement_match=True, subject=P['source'],
                                     selection_rank=rank[i], placeholder_def=bool(P['placeholder_def'] or PDEF.search(code)),
                                     n_local_defs=P['n_local_defs'], assembly_note=anote), ensure_ascii=False) + '\n')
    C['max_rank'] = max(rank) if rank else 0
    json.dump(dict(C), open(f'{OUT}/prep_stats_p2.json', 'w'), indent=1); print(json.dumps(C, indent=1))


if sys.argv[1] == 'map':
    os.makedirs(sys.argv[3], exist_ok=True)
    do_map(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))
elif sys.argv[1] == 'pass2':
    do_pass2(sys.argv[2])
else:
    do_reduce(sys.argv[2], int(sys.argv[3]))
