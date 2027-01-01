"""Mechanical rescue v3 pilot (Cobra GO, 31 Dec): measure conversion of (a) dead-tactic deletion and (b) v3 renames plus the
existing v2 transform, on a deterministic 20k sample of still-failing Goedel-V2 proofs and never-repaired Nemotron Pass 2 proofs.

Rules (no proof search, no new proof text):
  r0  latest code of the proof (V2: its v2-migrated code if any, else the original) + the existing transform
      (`∑ x in s` -> `∑ x ∈ s`) + whole-identifier renames from the verified v1+v3 table.
  rK  (K >= 1) for each still-failing proof, for each reported error (tracer reports up to 5, with line/column) whose message
      is a dead-tactic error located strictly after the theorem statement's depth-0 `:=`:
        'closed'  ("Goal was closed before the tactic could be applied", "No goals to be solved", "no goals"): delete the tactic
                  and every later tactic of the same block (lines indented at least as far, until the block ends);
        'noprog'  ("... made no progress"): delete only that tactic and its continuation lines.
        'loc'     ("Goal was closed before the tactic could be applied at X": an earlier `at` location already closed the goal):
                  remove X from that tactic's `at` clause (skipped when X is the only location);
      A `<;> tac` continuation line is deleted whole. A tactic starting mid-line is handled only after `;` or `<;>` (the tail of the line is cut). A deletion that would empty
      a `by` block or bullet is skipped. Lean then re-checks the whole file (statement, proof, axioms).
Statement fidelity: deletions never touch the statement; renames may, and the migrated statement must equal transform(original
statement) (self-equivalence, as in the v2 receipts). Vacuity flags (prep_lanes.vac) are compared before/after.

usage: pilot_v3.py sample OUTDIR RENAMES.json          -> OUTDIR/r0/items.jsonl, OUTDIR/sample.jsonl (strata)
       pilot_v3.py round OUTDIR K                      -> OUTDIR/rK/items.jsonl from OUTDIR/r(K-1)/{items.jsonl,trace}
       pilot_v3.py report OUTDIR KMAX RENAMES.json     -> OUTDIR/report.json"""
import sys, os, re, json, glob, hashlib, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import statement_of, COMMENT
R = os.environ['R']; W = R + '/work'
ID = r"[A-Za-z_\u0370-\u03ff\u2080-\u209c][A-Za-z0-9_'!?.\u0370-\u03ff\u2080-\u209c]*"
BIG = re.compile(r'([∑∏])\s+([^,∈\n]*?)\s+in\s+')
ws = lambda s: re.sub(r'\s+', ' ', s or '').strip()
def transform(code, REN):
    n = BIG.sub(lambda m: f'{m.group(1)} {m.group(2)} ∈ ', code); used = set()
    def sub(m):
        t = m.group(0)
        if t in REN: used.add(t); return REN[t]
        return t
    return re.sub(ID, sub, n), n != code, used
DEL = re.compile(r"Goal was closed before the tactic could be applied|No goals to be solved|^no goals|made no progress")
REN_RX = [re.compile(r"[Uu]nknown (?:identifier|constant) [`']([^`']+)[`']"), re.compile(r"[Ii]nvalid field [`']([^`']+)[`']"),
          re.compile(r"[Uu]nknown namespace [`']([^`']+)[`']")]
def classes(r):
    errs = r.get('errors') or []
    if not errs: return {'stall_or_exception'}
    S = set()
    for e in errs:
        if DEL.search(e): S.add('deletable')
        elif any(x.search(e) for x in REN_RX): S.add('rename')
        else: S.add('other')
    return S
def trace(dirs):
    T = {}
    for d in dirs:
        for f in glob.glob(d + '/items-*.jsonl'):
            for l in open(f):
                r = json.loads(l); T[r['id']] = r
    return T
hk = lambda s: hashlib.sha256(s.encode()).hexdigest()

def stmt_end_line(code, name):
    """1-based line of the theorem statement's depth-0 `:=` (comments blanked in place, offsets kept)."""
    s = COMMENT.sub(lambda m: re.sub(r'[^\n]', ' ', m.group(0)), code)
    starts = list(re.finditer(r'(?m)^\s*(?:@\[[^\]]*\]\s*)?(?:theorem|lemma)\s+(\S+)', s))
    if not starts: return None
    m = next((x for x in starts if x.group(1) == name), starts[-1]); d = 0
    for i in range(m.start(), len(s)):
        c = s[i]
        if c in '([{⟨⦃': d += 1
        elif c in ')]}⟩⦄': d -= 1
        elif d == 0 and s.startswith(':=', i): return s.count('\n', 0, i) + 1
    return None
ind = lambda l: len(l) - len(l.lstrip(' '))
def opener(l):
    t = l.rstrip()
    return t.endswith('by') or t.endswith('=>') or t.endswith('·') or t.endswith('then') or t.endswith('else') or t.endswith('do')
def delete(lines, L, col, kind):
    """Return new lines or None. L 1-based; col 0-based codepoint column (None: the line's first non-blank)."""
    if L is None or L < 1 or L > len(lines): return None
    line = lines[L - 1]
    if col is None: col = ind(line)
    pre = line[:col]
    if pre.strip() == '':
        k = col; j = L
        while j < len(lines) and (lines[j].strip() == '' or ind(lines[j]) > k): j += 1
        if kind == 'closed':
            while j < len(lines) and (lines[j].strip() == '' or ind(lines[j]) >= k): j += 1
        # skip if the deletion empties the enclosing block
        p = L - 2
        while p >= 0 and lines[p].strip() == '': p -= 1
        nxt = j
        while nxt < len(lines) and lines[nxt].strip() == '': nxt += 1
        if p >= 0 and opener(lines[p]) and ind(lines[p]) < k and (nxt >= len(lines) or ind(lines[nxt]) < k): return None
        return lines[:L - 1] + lines[j:]
    p = pre.rstrip()
    if p.strip() == '<;>':   # a `<;> tac` continuation line: drop the whole combinator line
        j = L
        while j < len(lines) and (lines[j].strip() == '' or ind(lines[j]) > ind(line)): j += 1
        return lines[:L - 1] + lines[j:]
    if p.endswith('<;>'): cut = len(p) - 3
    elif p.endswith(';'): cut = len(p) - 1
    else: return None
    head = line[:cut].rstrip()
    if not head.strip() or head.rstrip().endswith(('by', '·', '=>')): return None
    j = L
    while j < len(lines) and (lines[j].strip() == '' or ind(lines[j]) > ind(line)): j += 1
    return lines[:L - 1] + [head] + lines[j:]

LOC = re.compile(r"Goal was closed before the tactic could be applied at (?:`([^`]+)`|(⊢))")
def drop_location(lines, L, col, X):
    """Remove location X from the `at` clause of the tactic at (L, col): an earlier location already closed the goal.
    Skipped when X is the clause's only location."""
    if L is None or L < 1 or L > len(lines): return None
    line = lines[L - 1]; c = col or 0
    ats = list(re.finditer(r"(?<![\w.'])at(?![\w.'])", line))
    before = [m for m in ats if m.start() < c]; after = [m for m in ats if m.start() >= c]
    if before and line[c:c + len(X)] == X: m = before[-1]
    elif after: m = after[0]
    elif before: m = before[-1]
    else: return None
    s = m.end(); e = len(line)
    for stop in ('<;>', ';', ')', '}', ']'):
        k = line.find(stop, s)
        if k >= 0: e = min(e, k)
    toks = line[s:e].split()
    if X not in toks or len(toks) < 2: return None
    toks.remove(X)
    return lines[:L - 1] + [line[:s] + ' ' + ' '.join(toks) + (' ' if e < len(line) else '') + line[e:].lstrip(' ')] + lines[L:]

def vac(st):
    f = []; body = re.sub(r'^\s*(?:theorem|lemma)\s+\S+', '', st or ''); d, last = 0, -1
    for i, c in enumerate(body):
        if c in '([{⟨⦃': d += 1
        elif c in ')]}⟩⦄': d -= 1
        elif c == ':' and d == 0 and not body.startswith(':=', i): last = i
    if last >= 0 and ws(body[last + 1:]) == 'True': f.append('concl_true')
    if re.search(r'\(\s*[^():]+:\s*False\s*\)', body): f.append('hyp_false')
    if re.search(r'\([^()]*:[^()]*:=\s*by\b', body): f.append('binder_default_by')
    return f

def sample(OUT, RENP):
    REN = json.load(open(RENP)); os.makedirs(OUT + '/r0', exist_ok=True)
    G = W + '/goedel-v2'; N = W + '/nemotron'; rows = []
    def pool(name, items, tdir, mig):
        T0 = trace([tdir]); MT = {}; MI = {}
        for mi, md in mig:
            MT.update(trace([md]))
            for l in open(mi):
                it = json.loads(l); MI[it['id'].split('~')[0]] = it
        P = []
        for l in open(items):
            i = l.find('"id": "'); oid = l[i + 7:l.find('"', i + 7)]
            r0 = T0.get(oid)
            if r0 is None or r0.get('ok'): continue
            mit = MI.get(oid); rm = MT.get(mit['id']) if mit else None
            if rm and rm.get('ok'): continue
            last = rm if rm is not None else r0
            S = classes(last); P.append((hk('v3pilot:' + oid), oid, S, mit, l))
        P.sort(key=lambda x: x[0]); print(name, 'failing', len(P), flush=True)
        return P
    plan = {'goedel_v2': [('random', None, 3000), ('deletable_only', {'deletable'}, 4000), ('deletable_rename', {'deletable', 'rename'}, 1000),
                          ('rename_only', {'rename'}, 2000)],
            'nemotron_p2': [('random', None, 3000), ('deletable_only', {'deletable'}, 1500), ('deletable_rename', {'deletable', 'rename'}, 1500),
                            ('rename_only', {'rename'}, 3000), ('other_transform_changed', 'T', 1000)]}
    srcs = {'goedel_v2': (G + '/items.jsonl', G + '/trace-v3', [(G + '/items_m1_b1.jsonl', G + '/trace-v3-m1-b1'), (G + '/items_m1_b2.jsonl', G + '/trace-v3-m1-b2')]),
            'nemotron_p2': (N + '/items_p2.jsonl', N + '/trace-p2', [])}
    C = collections.Counter()
    with open(OUT + '/r0/items.jsonl', 'w') as fo, open(OUT + '/sample.jsonl', 'w') as fs:
        for src, (it, td, mg) in srcs.items():
            P = pool(src, it, td, mg); taken = set()
            C[src + '_population_failing'] = len(P)
            for S in ({'deletable'}, {'deletable', 'rename'}, {'rename'}):
                C[src + '_population_' + '_'.join(sorted(S))] = sum(1 for p in P if p[2] == S)
            for stratum, want, n in plan[src]:
                k = 0
                for h_, oid, S, mit, l in P:
                    if k >= n: break
                    if oid in taken: continue
                    base = mit if mit else json.loads(l)
                    if want == 'T':
                        if 'other' not in S: continue
                        new, _, _ = transform(base['code'], REN)
                        if new == base['code']: continue
                    elif want is not None and S != want: continue
                    orig = json.loads(l)
                    new, big, used = transform(base['code'], REN)
                    taken.add(oid); k += 1
                    m = dict(base, id=oid + '~v3', code=new, migrated=True,
                             migration_note='v3pilot:r0' + (';bigop' if big else '') + ''.join(f';rename:{u}' for u in sorted(used)) + ';orig_sha256=' + hk(orig['code']))
                    fo.write(json.dumps(m, ensure_ascii=False) + '\n')
                    fs.write(json.dumps(dict(id=m['id'], src=src, stratum=stratum, classes=sorted(S), v2_migrated=bool(mit), r0_changed=new != base['code'],
                                             orig_statement=statement_of(orig['code'], orig['theorem']) or '', theorem=orig['theorem']), ensure_ascii=False) + '\n')
                C[src + '_' + stratum] = k
    json.dump(dict(C), open(OUT + '/sample_stats.json', 'w'), indent=1); print(json.dumps(C, indent=1))

def full(OUT, RENP):
    """Full v3 rescue r0: every still-failing proof whose text the r0 transform changes, or whose latest attempt reports a
    dead-tactic error (deletion needs the r0 error positions). Proofs with neither would replay unchanged and are skipped."""
    REN = json.load(open(RENP)); os.makedirs(OUT + '/r0', exist_ok=True)
    G = W + '/goedel-v2'; N = W + '/nemotron'; C = collections.Counter()
    srcs = {'goedel_v2': (G + '/items.jsonl', G + '/trace-v3', [(G + '/items_m1_b1.jsonl', G + '/trace-v3-m1-b1'), (G + '/items_m1_b2.jsonl', G + '/trace-v3-m1-b2')]),
            'nemotron_p2': (N + '/items_p2.jsonl', N + '/trace-p2', []),
            # Numina (Cobra GO 1 Jan): heartbeat-capped items (numina-cap) = the v0.6 base; latest result = trace-cap over
            # trace-v11 for the 185 capped-changed proofs; v2-migrated m1 proofs as for Goedel-V2
            'numina': (W + '/numina-cap/items.jsonl', [W + '/numina/trace-v11', W + '/numina/trace-cap'],
                       [(W + '/numina/items_m1.jsonl', W + '/numina/trace-m1')])}
    want = os.environ.get('V3SRCS', 'goedel_v2:nemotron_p2').split(':')     # ':'-separated (sbatch --export splits commas)
    srcs = {k: v for k, v in srcs.items() if k in want}
    with open(OUT + '/r0/items.jsonl', 'w') as fo, open(OUT + '/sample.jsonl', 'w') as fs:
        for src, (items, tdir, mig) in srcs.items():
            T0 = trace(tdir if isinstance(tdir, list) else [tdir]); MT = {}; MI = {}
            for mi, md in mig:
                MT.update(trace([md]))
                for l in open(mi):
                    it = json.loads(l); MI[it['id'].split('~')[0]] = it
            for l in open(items):
                i = l.find('"id": "'); oid = l[i + 7:l.find('"', i + 7)]
                r0 = T0.get(oid)
                if r0 is None or r0.get('ok'): continue
                mit = MI.get(oid); rm = MT.get(mit['id']) if mit else None
                if rm and rm.get('ok'): continue
                C[src + '_failing'] += 1
                S = classes(rm if rm is not None else r0); orig = json.loads(l); base = mit if mit else orig
                new, big, used = transform(base['code'], REN)
                if new == base['code'] and 'deletable' not in S: C[src + '_skip_unchanged_no_deletable'] += 1; continue
                C[src + '_selected'] += 1; C[src + '_selected_changed'] += new != base['code']
                m = dict(base, id=oid + '~v3', code=new, migrated=True,
                         migration_note='v3:r0' + (';bigop' if big else '') + ''.join(f';rename:{u}' for u in sorted(used)) + ';orig_sha256=' + hk(orig['code']))
                fo.write(json.dumps(m, ensure_ascii=False) + '\n')
                fs.write(json.dumps(dict(id=m['id'], src=src, stratum='full', classes=sorted(S), v2_migrated=bool(mit), r0_changed=new != base['code'],
                                         orig_statement=statement_of(orig['code'], orig['theorem']) or '', theorem=orig['theorem']), ensure_ascii=False) + '\n')
            del T0, MT, MI
    json.dump(dict(C), open(OUT + '/sample_stats.json', 'w'), indent=1); print(json.dumps(C, indent=1))

def rnd(OUT, K):
    prev = f'{OUT}/r{K - 1}'; T = trace([prev + '/trace']); os.makedirs(f'{OUT}/r{K}', exist_ok=True); C = collections.Counter()
    with open(f'{OUT}/r{K}/items.jsonl', 'w') as fo:
        for l in open(prev + '/items.jsonl'):
            it = json.loads(l); r = T.get(it['id']); C['prev_items'] += 1
            if r is None: C['untraced'] += 1; continue
            if r.get('ok'): C['prev_ok'] += 1; continue
            ep = r.get('errors_pos') or []
            se = stmt_end_line(it['code'], it['theorem'])
            lines = it['code'].split('\n'); done = 0
            for line, col, msg in sorted({tuple(e) for e in ep}, key=lambda e: (-(e[0] or 0), -(e[1] or 0))):
                if not DEL.search(msg or ''): continue
                if se is None or line is None or line <= se: C['skip_in_statement'] += 1; continue
                lm = LOC.search(msg)
                if lm:
                    kind = 'loc'; new = drop_location(lines, line, col, lm.group(1) or lm.group(2))
                else:
                    kind = 'noprog' if 'made no progress' in msg else 'closed'
                    new = delete(lines, line, col, kind)
                if new is None: C['skip_unsupported_' + kind] += 1; continue
                lines = new; done += 1; C['del_' + kind] += 1
            if not done: C['no_deletion'] += 1; continue
            code = '\n'.join(lines)
            if ws(statement_of(code, it['theorem'])) != ws(statement_of(it['code'], it['theorem'])): C['abort_statement_changed'] += 1; continue
            fo.write(json.dumps(dict(it, code=code, migration_note=it['migration_note'] + f';r{K}:del{done}'), ensure_ascii=False) + '\n'); C['emitted'] += 1
    json.dump(dict(C), open(f'{OUT}/r{K}/round_stats.json', 'w'), indent=1); print(json.dumps(C, indent=1))

def report(OUT, KMAX, RENP):
    REN = json.load(open(RENP)); S = {}
    for l in open(OUT + '/sample.jsonl'):
        s = json.loads(l); S[s['id']] = s
    ok = {}; code = {}; last = {}
    for k in range(KMAX + 1):
        T = trace([f'{OUT}/r{k}/trace'])
        for l in open(f'{OUT}/r{k}/items.jsonl'):
            it = json.loads(l); r = T.get(it['id'])
            if r is None: continue
            last[it['id']] = r
            if r.get('ok') and it['id'] not in ok: ok[it['id']] = k; code[it['id']] = it['code']
    sup = {}
    for k in range(KMAX + 1):
        for f in glob.glob(f'{OUT}/r{k}/trace/rows-*.parquet'):
            import pyarrow.parquet as pq
            t = pq.read_table(f, columns=['proof_id', 'tactic'])
            for p, c in zip(t.column('proof_id').to_pylist(), t.column('tactic').to_pylist()):
                if ok.get(p) == k: sup[p] = sup.get(p, 0) + len(c or '') + 1
    C = collections.defaultdict(collections.Counter)
    for pid, s in S.items():
        key = s['src'] + ':' + s['stratum']; C[key]['n'] += 1
        if pid in ok:
            C[key]['ok'] += 1; C[key][f'ok_r{ok[pid]}'] += 1; C[key]['sup_chars'] += sup.get(pid, 0)
            st = statement_of(code[pid], s['theorem']) or ''
            if ws(st) != ws(s['orig_statement']):
                C[key]['ok_statement_changed'] += 1
                C[key]['ok_statement_self_equivalent'] += ws(transform(s['orig_statement'], REN)[0]) == ws(st)
            C[key]['ok_vacuity_regression'] += bool(set(vac(st)) - set(vac(s['orig_statement'])))
        else:
            r = last.get(pid) or {}; C[key]['fail_final_' + '_'.join(sorted(classes(r)))] += 1
    out = {}
    for key, c in sorted(C.items()):
        c = dict(c); c['conversion'] = round(c.get('ok', 0) / c['n'], 4); c['sup_per_rescued'] = round(c.get('sup_chars', 0) / max(1, c.get('ok', 0)))
        out[key] = c
    json.dump(out, open(OUT + '/report.json', 'w'), indent=1); print(json.dumps(out, indent=1))

if __name__ == '__main__':
    if sys.argv[1] == 'sample': sample(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'full': full(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'round': rnd(sys.argv[2], int(sys.argv[3]))
    else: report(sys.argv[2], int(sys.argv[3]), sys.argv[4])
