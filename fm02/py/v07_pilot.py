"""v0.7 trajectory-clean pilot (schema v1.0, lvr-v07/trajectory-schema-lock-review.md): linearizer + cold-replay comparator.

usage:
  v07_pilot.py envinv  ENV_ROOT LEANPATH_FILE LEAN_BIN OUT.json          environment_inventory / replay_environment digests
  v07_pilot.py prep    GOEDEL_SOURCES LTS_SOURCES LTS_DECLS GOEDEL_DECLS LTS_ELIGIBLE N_GOEDEL OUT_ITEMS.jsonl
  v07_pilot.py linearize ITEMS.jsonl TRACE_DIR OUT_DIR                  -> flat_items.jsonl, expected.jsonl.zst, lin_stats.json
  v07_pilot.py compare  OUT_DIR REPLAY_DIR ENV.json                      -> steps/proofs/replay parquet, driver_v2 jsonl, metrics.json

Linearization (Boulder proposal 7e57586 §2b, locked review §5-6):
  * walk each `:= by` declaration's top tactic sequence in source order;
  * `· seq` (Lean.cdot) is flattened (action_kind focus, not emitted) when its body has no goal-list-sensitive tactic;
  * `have/obtain/replace <pat> : T := by seq` (multi-line) emits the head `have … : T` (action_kind head, projection
    rewritten) and flattens seq, under the same condition;
  * everything else is one atomic action with its exact source text (atomic / compound_line / compound_block / calc / conv);
    descendants are observations with in_trajectory = false;
  * full state = local goals ++ continuation; continuation and focus are validated with native MVarIds of the same trace;
    an unbound transition or an unavailable (pp-failed) state starts a new segment.
Cold replay: the flattened script of every linearized declaration, in a fresh fm02trace process on the pinned env;
serialized ordered states (serializer fm02-goals-v1) are compared at the initial state and after every action, plus
terminal outcome and closure.
"""
import sys, os, re, json, hashlib, collections, random, glob, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SER = 'fm02-goals-v1'   # ppGoal per goal (pp.unicode.fun true, Lean defaults otherwise); leading `case <tag>` line removed; rstrip
DRIVER_IFACE = 'lvr_trajectory_driver_v2_input_v1'
WRAP = {'Lean.Parser.Tactic.tacticSeq', 'Lean.Parser.Tactic.tacticSeq1Indented', 'Lean.Parser.Term.byTactic',
        'Lean.Parser.Tactic.tacticSeqBracketed', 'null', 'Lean.cdotTk', 'by', 'ident'}
SEQ = {'Lean.Parser.Tactic.tacticSeq'}
GOAL_LIST_SENSITIVE = re.compile(r'(?<![\w.])(all_goals|any_goals|swap|rotate_left|rotate_right|pick_goal|on_goal|case|case\'|next|'
                                 r'focus|iterate|repeat\'|done|exacts|constructorm|fail_if_no_progress|sorry|admit)(?![\w\'])')
HEADS = ('have', 'obtain', 'replace')
ALLOWED_AX = {'propext', 'Classical.choice', 'Quot.sound'}


def by_decl(table, short, lines=None):
    """table: full name -> decl record. Commands give the declId (short) name: exact match, else a unique suffix
    match, else (ambiguous) the candidate whose recorded source line lies inside the command's line range."""
    if short in table:
        return table[short]
    c = [v for k, v in table.items() if k.endswith('.' + short)]
    if len(c) == 1:
        return c[0]
    if lines and c:
        c = [v for v in c if v.get('line') is not None and lines[0] <= v['line'] <= lines[1]]
        if len(c) == 1:
            return c[0]
    return None


def cmd_lines(cm):
    sp = (cm or {}).get('decl_span')
    return (sp[0]['line'], sp[1]['line']) if sp else None


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()


def ser_goal(g):
    lines = g.rstrip().split('\n')
    if lines and lines[0].startswith('case '):
        lines = lines[1:]
    return '\n'.join(l.rstrip() for l in lines)


def ser_state(gs):
    """None if unavailable or any goal failed to print; [] for a closed (empty) snapshot."""
    if gs is None:
        return None
    if any(g.startswith('<pp-error') for g in gs):
        return None
    return [ser_goal(g) for g in gs]


def pp_failed(gs):
    return gs is not None and any(g.startswith('<pp-error') for g in gs)


def strip_imports_body(code):
    """Exactly fm02trace.stripImports: import lines blanked (content removed, newline kept).
    FM02_TRACE_MODE=file (Wave B library modules, `fm02trace file`): the tracer keeps the header, so positions are whole-file."""
    if os.environ.get('FM02_TRACE_MODE') == 'file':
        return code
    return '\n'.join('' if l.lstrip().startswith('import ') else l for l in code.split('\n'))


def read_jsonl_zst(path):
    p = subprocess.Popen(['zstd', '-dc', path], stdout=subprocess.PIPE)
    for l in p.stdout:
        yield l
    p.wait()


# ---------------------------------------------------------------- envinv
def envinv(root, lpfile, lean_bin, out):
    lp = open(lpfile).read().strip().split(':')
    mods = {}
    for d in lp:                     # first match on the ordered search path wins (Lean resolution order)
        base = os.path.join(root, d)
        for dp, _, fs in os.walk(base):
            for f in fs:
                if f.endswith('.olean'):
                    m = os.path.relpath(os.path.join(dp, f), base)[:-6].replace(os.sep, '.')
                    if m not in mods:
                        mods[m] = os.path.join(dp, f)
    pairs = []
    for m in sorted(mods, key=lambda s: s.encode()):
        h = hashlib.sha256()
        with open(mods[m], 'rb') as fh:
            for blk in iter(lambda: fh.read(1 << 22), b''):
                h.update(blk)
        pairs.append([m, h.hexdigest()])
    inv = json.dumps(pairs, separators=(',', ':'), ensure_ascii=False).encode()
    lean_sha = sha(open(lean_bin, 'rb').read())
    renv = dict(toolchain='leanprover/lean4:v4.37.0-rc2', lean_binary_sha256=lean_sha, search_path=lp, companions=[],
                native_plugins=[], options=dict(maxHeartbeats=400000, maxRecDepth=2048, **{'pp.unicode.fun': True}),
                environment_inventory_sha256=sha(inv))
    res = dict(environment_inventory_sha256=sha(inv), n_modules=len(pairs), replay_environment=renv,
               replay_environment_sha256=sha(json.dumps(renv, separators=(',', ':'), sort_keys=True)))
    json.dump(res, open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != 'replay_environment'}))


# ---------------------------------------------------------------- prep
def prep(g_src, l_src, l_decls, g_decls, l_elig, n_goedel, out):
    import pyarrow.parquet as pq
    def mains(p):
        t = pq.read_table(p, columns=['proof_id', 'decl_name', 'is_main']).to_pylist()
        return {r['proof_id']: r['decl_name'] for r in t if r['is_main']}
    E = pq.read_table(l_elig)
    col = 'proof_id' if 'proof_id' in E.column_names else ('id' if 'id' in E.column_names else None)
    elig = set(E.column(col).to_pylist()) if col else set()
    print('lts eligible ids', len(elig), 'col', col)
    items = []
    for src, lic, mainmap, pick in ((g_src, 'Apache-2.0', mains(g_decls), 'goedel'), (l_src, 'Apache-2.0', mains(l_decls), 'lts')):
        t = pq.read_table(src, columns=['proof_id', 'code', 'sha256', 'source', 'source_revision']).to_pylist()
        t = [r for r in t if 'native_decide' not in r['code']]
        if pick == 'goedel':
            random.Random(437).shuffle(t); t = sorted(t[:n_goedel], key=lambda r: r['proof_id'])
        else:
            t = [r for r in t if r['proof_id'] in elig]
        for r in t:
            items.append(dict(id=r['proof_id'], code=r['code'], source_file_sha256=r['sha256'], source=r['source'],
                              source_revision=r['source_revision'], source_licence=lic, theorem=mainmap.get(r['proof_id']),
                              parent_id='pilot', family_id='pilot', family_method='pilot', pilot_set=pick))
    with open(out, 'w') as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + '\n')
    print(json.dumps(collections.Counter(i['pilot_set'] for i in items)))


# ---------------------------------------------------------------- linearize
def node_span(s):
    return (s['start']['byte'], s['end']['byte'])


class Proof:
    """Tactic nodes of one traced file, indexed for span queries."""
    def __init__(self, steps):
        self.steps = [s for s in steps if s.get('original')]
        self.by_start = collections.defaultdict(list)
        for s in self.steps:
            self.by_start[s['start']['byte']].append(s)

    def children(self, lo, hi):
        """Maximal non-wrapper tactic nodes inside [lo, hi), source order; equal spans: first in elaboration order."""
        cand = [s for s in self.steps if s['kind'] not in WRAP and lo <= s['start']['byte'] and s['end']['byte'] <= hi
                and not s['kind'].startswith('Lean.Parser.Term.') and any(ch.isalnum() for ch in s['kind'])]   # no bare `;`
        best = {}
        for s in sorted(cand, key=lambda s: s['ord']):
            best.setdefault(node_span(s), s)
        sp = sorted(best.values(), key=lambda s: (s['start']['byte'], -s['end']['byte']))
        out, cur_end = [], -1
        for s in sp:
            if s['start']['byte'] >= cur_end:
                out.append(s); cur_end = s['end']['byte']
        return out

    def seq_at(self, lo, hi):
        """Outermost tacticSeq node starting at/after lo and ending by hi."""
        c = [s for s in self.steps if s['kind'] in SEQ and lo <= s['start']['byte'] and s['end']['byte'] <= hi]
        if not c:
            return None
        return min(c, key=lambda s: (s['start']['byte'], -s['end']['byte'], s['ord']))


def head_split(text):
    """(head, rest_after_by) for `have/obtain/replace pat : T := by …` multi-line; else None."""
    from atom import head_of
    first = re.split(r'\s', text, 1)[0]
    if first not in HEADS or '\n' not in text:
        return None
    h = head_of(text)
    if h is None:
        return None
    rest = text[len(h):]
    m = re.match(r'\s*:=\s*by(?![\w\'])', rest)
    if not m:
        return None
    return h, len(h.encode()) + len(rest[:m.end()].encode())


def kind_of_atomic(s, txt, proof):
    """Syntax-derived flags. is_compound: the action contains a tactic node that is not inside a term-level `by`
    (tactic combinators, `;`/paren sequences, `·`/case blocks, alternatives). has_nested_by: a `by` nested in a term."""
    lo, hi = node_span(s)
    inner = [c for c in proof.steps if c is not s and c['kind'] not in WRAP and lo <= c['start']['byte']
             and c['end']['byte'] <= hi and node_span(c) != node_span(s)]
    bys = [b for b in proof.steps if b['kind'] == 'Lean.Parser.Term.byTactic' and lo <= b['start']['byte']
           and b['end']['byte'] <= hi and node_span(b) != node_span(s)]
    nested_by = bool(bys) or (bool(re.search(r'(?<![\w.])by(?![\w\'])', txt)) and not txt.lstrip().startswith('by'))
    tac_inner = [c for c in inner if any(ch.isalnum() for ch in c['kind']) and not c['kind'].startswith('Lean.Parser.Term.')]
    if bys:
        is_comp = any(not any(b['start']['byte'] <= c['start']['byte'] and c['end']['byte'] <= b['end']['byte'] for b in bys)
                      for c in tac_inner)
    else:
        is_comp = bool(tac_inner) and not (nested_by and all(_inside_term_by(c, s, txt) for c in tac_inner))
    k = s['kind'].lower()
    if 'calc' in k:
        ak = 'calc'
    elif 'conv' in k:
        ak = 'conv'
    elif is_comp:
        ak = 'compound_block' if '\n' in txt.strip() else 'compound_line'
    else:
        ak = 'atomic'
    return ak, is_comp, nested_by, inner


def _inside_term_by(c, s, txt):
    """True if node c lies inside a `by` that is nested in a term of s (not a tactic-combinator child)."""
    off = c['start']['byte'] - s['start']['byte']
    pre = txt.encode()[:off].decode('utf-8', 'replace')
    return bool(re.search(r'(?<![\w.])by(?![\w\'])', pre)) and pre.count('(') + pre.count('⟨') > pre.count(')') + pre.count('⟩')


def linearize_decl(proof, body_b, val_lo, val_hi):
    """Returns (actions, observations, status). actions: list of dicts with full states; status: None or exclusion reason."""
    val_txt = body_b[val_lo:val_hi].decode('utf-8', 'replace')
    m = re.match(r'\s*:=\s*by(?![\w\'])', val_txt)
    if not m:
        return None, None, 'term_mode_or_eqns'
    if re.search(r'(?<![\w.])(termination_by|decreasing_by|where)(?![\w\'])', val_txt):
        return None, None, 'termination_or_where'
    top_lo = val_lo + len(val_txt[:m.end()].encode())
    if not proof.children(top_lo, val_hi):
        return None, None, 'no_top_seq'
    actions, obs = [], []

    def txt_of(s):
        return body_b[s['start']['byte']:s['end']['byte']].decode('utf-8', 'replace')

    def emit(s, text, kind, proj, is_comp, nested_by, before, after, before_ids, after_ids, K, Kids, bound, note=''):
        actions.append(dict(node=s, text=text, action_kind=kind, projection_status=proj, is_compound=is_comp,
                            has_nested_by=nested_by, is_shortened_head=(kind == 'head'),
                            full_before=None if before is None or K is None else before + K,
                            full_after=None if after is None or K is None else after + K,
                            ids_before=None if before_ids is None or Kids is None else before_ids + Kids,
                            ids_after=None if after_ids is None or Kids is None else after_ids + Kids,
                            bound=bound, note=note))

    def walk(lo, hi, K, Kids):
        """Children of the tactic block occupying bytes [lo, hi) (region after `by` / `·`), in source order."""
        for s in proof.children(lo, hi):
            t = txt_of(s)
            flat_ok = not GOAL_LIST_SENSITIVE.search(t)
            gb, ga = s.get('goals_before'), s.get('goals_after')
            ib, ia = s.get('goals_before_ids'), s.get('goals_after_ids')
            if s['kind'] == 'Lean.cdot' and flat_ok:
                ilo = s['start']['byte'] + len(t.split(None, 1)[0].encode()) if t.strip() else s['start']['byte'] + 1
                kids = proof.children(ilo, s['end']['byte'])
                ok = bool(kids) and ib and ia is not None and ib[1:] == ia and (kids[0].get('goals_before_ids') or [None])[:1] == ib[:1]
                if ok:
                    obs.append((s, 'focus'))
                    walk(ilo, s['end']['byte'], (ga or []) + K if K is not None and ga is not None else None,
                         ia + Kids if Kids is not None else None)
                    continue
            hs = head_split(t) if flat_ok else None
            if hs is not None:
                h, off = hs
                ilo = s['start']['byte'] + off
                kids = proof.children(ilo, s['end']['byte'])
                if kids and ib and ia and ib[1:] == ia[1:]:
                    sb, sib = kids[0].get('goals_before'), kids[0].get('goals_before_ids')
                    after = None if sb is None or ga is None else sb + ga
                    emit(s, h, 'head', 'rewritten', False, False, gb, after, ib, (sib or []) + ia, K, Kids,
                         bound=(sb is not None and len(sb) == 1))
                    walk(ilo, s['end']['byte'], (ga + K) if (K is not None and ga is not None) else None,
                         (ia + Kids) if Kids is not None else None)
                    continue
            ak, is_comp, nested_by, inner_nodes = kind_of_atomic(s, t, proof)
            if s['kind'] == 'Lean.cdot':
                ak = 'focus'
            emit(s, t, ak, 'original_span', is_comp, nested_by, gb, ga, ib, ia, K, Kids, bound=True)
            for c in inner_nodes:
                obs.append((c, 'inside_action'))

    walk(top_lo, val_hi, [], [])
    return actions, obs, None


def segments(actions):
    """Split into segments at unbound transitions or unavailable states; returns list of lists of action indices.
    A segment ends at the action that closes the proof (ordered state []); actions after closure (trailing
    `try`/`all_goals` on no goals) are marked after_closure and never enter a trajectory (Apex preflight, 2 Jan)."""
    segs, cur = [], []
    for i, a in enumerate(actions):
        sb, sa = ser_state(a['full_before']), ser_state(a['full_after'])
        if sb == []:
            if cur:
                segs.append(cur); cur = []
            a['after_closure'] = True
            continue
        brk = (sb is None or sa is None or not a['bound'] or a['ids_before'] is None or a['ids_after'] is None)
        if cur:
            p = actions[cur[-1]]
            cont = p['ids_after'] is not None and a['ids_before'] is not None and p['ids_after'] == a['ids_before'] \
                and ser_state(p['full_after']) == sb
            if not cont:
                segs.append(cur); cur = []
        if brk:
            if cur:
                segs.append(cur); cur = []
            a['unbound'] = True
            continue
        cur.append(i)
        if sa == []:
            segs.append(cur); cur = []
    if cur:
        segs.append(cur)
    return segs


def reindent(text, col, ind):
    """Move a multi-line action from column `col` to column `ind`, keeping continuation lines strictly right of `ind`.
    2 Jan: when the action starts mid-line (`:= by calc ...`, `· exact ...`), continuation lines can sit at or left of
    `col`; they are then placed relative to their own minimum indentation at `ind + 2` (previously clipped, which made
    them parse as new tactics). Unchanged when every continuation line is right of `col`."""
    lines = text.split('\n')
    out = [lines[0]]
    cont = [len(l) - len(l.lstrip(' ')) for l in lines[1:] if l.strip()]
    low = bool(cont) and min(cont) <= col
    for l in lines[1:]:
        n = len(l) - len(l.lstrip(' '))
        k = n - min(cont) + ind + 2 if low else n - col + ind
        out.append(' ' * max(0, k) + l.lstrip(' ') if l.strip() else '')
    return '\n'.join(out)


def linearize(items_path, trace_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    items = {}
    for l in open(items_path):
        it = json.loads(l); items[it['id']] = it
    C = collections.Counter()
    flat_f = open(f'{out_dir}/flat_items.jsonl', 'w')
    zp = subprocess.Popen(['zstd', '-q', '-6', '-c'], stdin=subprocess.PIPE, stdout=open(f'{out_dir}/expected.jsonl.zst', 'wb'))
    for path in sorted(glob.glob(f'{trace_dir}/raw-*.jsonl.zst')):
        for line in read_jsonl_zst(path):
            try:
                r = json.loads(line)
            except ValueError:
                C['partial_line'] += 1; continue
            it = items.get(r.get('id'))
            if it is None:
                continue
            C['traced'] += 1
            if not r.get('ok'):
                C['trace_failed'] += 1; continue
            C['trace_ok'] += 1
            code = it['code']; body = strip_imports_body(code); body_b = body.encode(); code_b = code.encode()
            shift = len(code_b) - len(body_b)
            proof = Proof(r['steps'])
            dtab = {d['name']: d for d in r.get('decls') or []}
            # per declaration (commands in order)
            edits, decl_recs = [], []
            for cm in r.get('cmds') or []:
                if not cm or not cm.get('decl_name') or not cm.get('val_span'):
                    continue
                # 2 Jan: Mathlib `lemma` and `<cmd> in <decl>` wrappers added (same value syntax; lemma was ~29% of LTS decls)
                if cm.get('decl_kind') not in ('Lean.Parser.Command.theorem', 'Lean.Parser.Command.definition',
                                               'Lean.Parser.Command.instance', 'Lean.Parser.Command.abbrev',
                                               'lemma', 'Lean.Parser.Command.in'):
                    continue
                vlo, vhi = cm['val_span'][0]['byte'], cm['val_span'][1]['byte']
                acts, obs, why = linearize_decl(proof, body_b, vlo, vhi)
                rec = dict(decl=cm['decl_name'], cmd=cm['cmd'], decl_kind=cm['decl_kind'], decl_span=cm['decl_span'],
                           sig_span=cm.get('sig_span'), val_span=cm['val_span'], is_main=(cm['decl_name'] == it.get('theorem')),
                           axioms=(by_decl(dtab, cm['decl_name'], cmd_lines(cm)) or {}).get('axioms'), exclusion=why)
                C['decls'] += 1
                if why:
                    C['decl_excluded_' + why] += 1; decl_recs.append(rec); continue
                segs = segments(acts)
                C['decls_linearized'] += 1
                C['actions'] += len(acts)
                C['actions_unbound_excluded'] += sum(1 for a in acts if a.get('unbound'))
                C['heads'] += sum(a['action_kind'] == 'head' for a in acts)
                C['heads_unbound'] += sum(a['action_kind'] == 'head' and a.get('unbound', False) for a in acts)
                C['compound_actions'] += sum(a['is_compound'] for a in acts)
                C['actions_after_closure'] += sum(1 for a in acts if a.get('after_closure'))
                # flat replacement text: `:= by` + one action per line at indent 2 (all actions, incl. unbound ones,
                # so the replayed prefix is the executed sequence)
                lines_out, offs = [], []
                m = re.match(r'\s*:=\s*by(?![\w\'])', body_b[vlo:vhi].decode('utf-8', 'replace'))
                opener = ':= by'
                for a in acts:
                    col = a['node']['start']['column']
                    lines_out.append('  ' + reindent(a['text'], col, 2))
                rec.update(actions=[dict(text=a['text'], action_kind=a['action_kind'], projection_status=a['projection_status'],
                                         is_compound=a['is_compound'], has_nested_by=a['has_nested_by'],
                                         is_shortened_head=a['is_shortened_head'], unbound=a.get('unbound', False),
                                         after_closure=a.get('after_closure', False),
                                         src_span=[a['node']['start']['byte'] + shift, a['node']['end']['byte'] + shift],
                                         command_index=cm['cmd'], event_index=a['node']['ord'],
                                         full_before=a['full_before'], full_after=a['full_after'],
                                         ids_before=a['ids_before'], ids_after=a['ids_after'],
                                         pp_failed_before=pp_failed(a['full_before']), pp_failed_after=pp_failed(a['full_after']))
                                    for a in acts],
                           segments=segs,
                           observations=[dict(kind=o['kind'], role=role, event_index=o['ord'], command_index=cm['cmd'],
                                              src_span=[o['start']['byte'] + shift, o['end']['byte'] + shift],
                                              text=body_b[o['start']['byte']:o['end']['byte']].decode('utf-8', 'replace'),
                                              goals_before=o.get('goals_before'), goals_after=o.get('goals_after'))
                                         for o, role in obs])
                edits.append((vlo + shift, vhi + shift, opener, lines_out, rec))
                decl_recs.append(rec)
            if not edits:
                C['files_no_linearized_decl'] += 1
            # build flat constructed file from the ORIGINAL code bytes (imports kept)
            flat = bytearray(); pos = 0
            hdr_add = None
            if edits and os.environ.get('FM02_TRACE_MODE') == 'file':
                # library modules: a flattened `have h : T` head needs Mathlib.Tactic.Have, which the module may not import.
                # Insert it after the last header import line (before any command); offsets shift by construction.
                he = 0
                for mm in re.finditer(rb'^[ \t]*(?:public[ \t]+)?(?:meta[ \t]+)?import[ \t]+[^\n]*\n', code_b, re.M):
                    he = mm.end()
                assert he <= min(e[0] for e in edits)
                is_mod = re.match(rb'(?:\s|/-.*?-/|--[^\n]*\n)*module\b', code_b, re.S) is not None
                pre = 'public import ' if is_mod else 'import '
                hdr_add = pre + 'Mathlib.Tactic.Have\n' + pre + 'Mathlib.Tactic.Replace\n'   # value-less `have`/`replace` heads
                flat += code_b[:he] + hdr_add.encode(); pos = he
            for lo, hi, opener, lines_out, rec in sorted(edits, key=lambda e: e[0]):
                flat += code_b[pos:lo]
                flat += opener.encode()
                offs, ends = [], []
                for L in lines_out:
                    flat += b'\n'
                    offs.append(len(flat) + 2)          # action starts after the two-space indent
                    flat += L.encode()
                    ends.append(len(flat))
                rec['flat_action_offsets'] = offs       # in constructed-file bytes
                rec['flat_action_ends'] = ends
                rec['flat_val_span'] = [lo, None]
                pos = hi
            flat += code_b[pos:]
            flat_s = flat.decode('utf-8')
            fshift = len(flat) - len(strip_imports_body(flat_s).encode())
            for rec in decl_recs:
                if 'flat_action_offsets' in rec:
                    rec['flat_action_offsets_tracer'] = [o - fshift for o in rec['flat_action_offsets']]
            recipe = dict(recipe='fm02-v07-flatten-v1', linearizer_sha256=sha(open(__file__, 'rb').read()))
            if hdr_add:
                recipe['header_added'] = hdr_add.strip().split('\n')
            source_ref = dict(upstream=dict(source=it['source'], source_revision=it['source_revision'],
                                            source_file_sha256=sha(code_b)), recipe=recipe, constructed_file_sha256=sha(bytes(flat)))
            if it.get('migration'):                      # Wave B backport receipt: upstream bytes, patch, migrated bytes
                source_ref['migration'] = it['migration']
            ex = dict(id=it['id'], pilot_set=it['pilot_set'], source=it['source'], source_revision=it['source_revision'],
                      source_licence=it.get('source_licence'), parent_id=it.get('parent_id'), family_id=it.get('family_id'),
                      norm_statement_sha256=it.get('norm_statement_sha256'),
                      source_file_sha256=sha(code_b), source_ref=source_ref, source_ref_sha256=sha(json.dumps(source_ref, sort_keys=True,
                      separators=(',', ':'))), flat_sha256=sha(bytes(flat)), theorem=it.get('theorem'), decls=decl_recs, ms=r.get('ms'),
                      migrated=it.get('migrated'), is_module=it.get('is_module'), module_name=it.get('module_name'),
                      wb_name=it.get('wb_name'), wb_names=it.get('wb_names'))
            zp.stdin.write((json.dumps(ex, ensure_ascii=False) + '\n').encode())
            if edits:
                flat_f.write(json.dumps(dict(id=it['id'] + '#flat', code=flat_s, source=it['source'], source_revision=it['source_revision'],
                                             source_licence=it['source_licence'], theorem=it.get('theorem'), parent_id='pilot',
                                             family_id='pilot', family_method='pilot'), ensure_ascii=False) + '\n')
                C['flat_items'] += 1
    zp.stdin.close(); zp.wait(); flat_f.close()
    json.dump(dict(C), open(f'{out_dir}/lin_stats.json', 'w'), indent=1)
    print(json.dumps(dict(C)))


# ---------------------------------------------------------------- compare
def compare(out_dir, replay_dir, env_json):
    import pyarrow as pa, pyarrow.parquet as pq
    env = json.load(open(env_json))
    drv_sha = os.environ.get('FM02_TRACER_SHA256', '')
    adapter_sha = sha(open(__file__, 'rb').read())
    run_id = os.environ.get('FM02_RUN_ID', 'run-0')
    obsd = {}
    for path in sorted(glob.glob(f'{replay_dir}/raw-*.jsonl.zst')):
        for line in read_jsonl_zst(path):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            obsd[r['id'][:-5] if r['id'].endswith('#flat') else r['id']] = r
    C = collections.Counter(); strata = collections.defaultdict(collections.Counter)
    proofs_t, steps_t, replay_t = [], [], []
    for line in read_jsonl_zst(f'{out_dir}/expected.jsonl.zst'):
        ex = json.loads(line)
        r = obsd.get(ex['id'])
        flat_code = None
        by_start = collections.defaultdict(list)
        err_lines = []
        if r is not None:
            for s in r.get('steps') or []:
                if s.get('original') and s['kind'] not in WRAP:
                    by_start[s['start']['byte']].append(s)
            err_lines = [e.get('line') for e in r.get('errors') or []]
        rax = {d['name']: d for d in (r or {}).get('decls') or []}
        for d in ex['decls']:
            pid = f"{ex['id']}::{d['decl']}"
            ax = d.get('axioms')
            closure = 'verified' if ax is not None and set(ax) <= ALLOWED_AX else ('rejected' if ax is not None else 'unavailable')
            vs = d['val_span']
            proofs_t.append(dict(proof_id=pid, file_proof_id=ex['id'], pilot_set=ex['pilot_set'], source=ex['source'],
                                 source_ref=json.dumps(ex['source_ref'], sort_keys=True), source_ref_sha256=ex['source_ref_sha256'],
                                 source_revision=ex['source_revision'], source_file_sha256=ex['source_file_sha256'],
                                 decl_name=d['decl'], decl_kind=d['decl_kind'], is_main=d['is_main'],
                                 decl_span=[d['decl_span'][0]['byte'], d['decl_span'][1]['byte']] if d.get('decl_span') else None,
                                 signature_span=[d['sig_span'][0]['byte'], d['sig_span'][1]['byte']] if d.get('sig_span') else None,
                                 proof_span=[vs[0]['byte'], vs[1]['byte']],
                                 source_lean_commit='v4.37.0-rc2', mathlib_commit='0c200c9b54fe785fbaeea52be8f47c60245788bc',
                                 environment_inventory_sha256=env['environment_inventory_sha256'],
                                 transitive_axioms=sorted(ax) if ax else [], closure_status=closure,
                                 linearization=d.get('exclusion') or 'linearized'))
            if d.get('exclusion'):
                continue
            acts, segs = d['actions'], d['segments']
            offs = d.get('flat_action_offsets_tracer') or []
            # observed top-level node per action (outermost node starting at the action's offset in the replayed file)
            observed = []
            for k, a in enumerate(acts):
                cand = by_start.get(offs[k]) if k < len(offs) else None
                observed.append(min(cand, key=lambda s: (-(s['end']['byte'] - s['start']['byte']), s['ord'])) if cand else None)
            rcm = ((r or {}).get('cmds') or [None] * (d['cmd'] + 1))
            rcm = rcm[d['cmd']] if d['cmd'] < len(rcm) else None
            rd = by_decl(rax, d['decl'], cmd_lines(rcm))
            # per-declaration closure: an elaboration error leaves sorryAx in the transitive axioms, so a decl is closed iff
            # it was added and its axioms are all allowed (file-level errors in other decls do not count against it)
            rclosure = rd is not None and not rd.get('bad_axioms') and r is not None
            seg_of = {}
            for si, seg in enumerate(segs):
                tid = f"{pid}::seg{si}"
                for j, ai in enumerate(seg):
                    seg_of[ai] = (tid, j)
                n = len(seg)
                first = acts[seg[0]]
                last_closed = ser_state(acts[seg[-1]]['full_after']) == []
                expected_terminal = 'closed' if (last_closed and seg[-1] == len(acts) - 1) else 'open_segment'
                # compare
                status, fm, fclass, matched = 'passed', None, None, 0
                if r is None:
                    status, fclass = 'missing', 'transport'
                elif r.get('exception') and 'stall' in str(r.get('exception')):
                    status, fclass = 'timeout', 'elaboration'
                else:
                    o0 = observed[seg[0]]
                    if o0 is None or ser_state(o0.get('goals_before')) != ser_state(first['full_before']):
                        status, fclass, fm = 'failed', ('header' if o0 is None else 'state'), 0
                    else:
                        for j, ai in enumerate(seg):
                            o = observed[ai]
                            if o is None:
                                status, fclass, fm = 'failed', 'step', j; break
                            if ser_state(o.get('goals_after')) != ser_state(acts[ai]['full_after']):
                                status, fclass, fm = 'failed', 'state', j; break
                            matched += 1
                        if status == 'passed' and expected_terminal == 'closed' and not rclosure:
                            status, fclass = 'failed', 'closure'
                Lb = '1-3' if n <= 3 else ('4-7' if n <= 7 else '8+')
                strata[(ex['pilot_set'], Lb)][status] += 1
                C[f'seg_{Lb}_{status}'] += 1
                act_seq = json.dumps([acts[ai]['text'] for ai in seg], ensure_ascii=False)
                # prefix: constructed file up to this segment's first action (imports, context, opener, preceding actions)
                flat_offs_file = d.get('flat_action_offsets') or []
                replay_t.append(dict(trajectory_id=tid, proof_id=pid, pilot_set=ex['pilot_set'], run_id=run_id, attempt=0,
                                     driver_name='fm02trace', driver_sha256=drv_sha, adapter_sha256=adapter_sha,
                                     state_serializer_version=SER,
                                     replay_environment_sha256=env['replay_environment_sha256'],
                                     environment_inventory_sha256=env['environment_inventory_sha256'],
                                     constructed_file_sha256=ex['flat_sha256'],
                                     prefix_end_byte=flat_offs_file[seg[0]] if seg[0] < len(flat_offs_file) else None,
                                     action_sequence_sha256=sha(act_seq),
                                     expected_terminal=expected_terminal, status=status, tested_steps=n, matched_steps=matched,
                                     first_mismatch_step=fm, failure_class=fclass, length_stratum=Lb,
                                     elapsed_ms=int((r or {}).get('ms') or 0)))
            for k, a in enumerate(acts):
                tid, j = seg_of.get(k, (None, None))
                steps_t.append(dict(proof_id=pid, command_index=a['command_index'], event_index=a['event_index'], in_trajectory=tid is not None,
                                    trajectory_id=tid, step_index=j, previous_step_index=(j - 1 if j else None) if tid else None,
                                    source_action_span=a['src_span'], source_action_sha256=sha(a['text']),
                                    action_utf8=a['text'], action_kind=a['action_kind'], is_compound=a['is_compound'],
                                    is_shortened_head=a['is_shortened_head'], has_nested_by=a['has_nested_by'],
                                    projection_status=a['projection_status'] if not a['unbound'] else 'unbound',
                                    goals_before=ser_state(a['full_before']), goals_after=ser_state(a['full_after']),
                                    goals_before_ids=a['ids_before'], goals_after_ids=a['ids_after'],
                                    focused_before_id=(a['ids_before'] or [None])[0] if a['ids_before'] else None,
                                    focused_after_id=(a['ids_after'] or [None])[0] if a['ids_after'] else None,
                                    goal_count_before=len(a['full_before']) if a['full_before'] is not None else None,
                                    goal_count_after=len(a['full_after']) if a['full_after'] is not None else None,
                                    goals_before_pp_failed=a['pp_failed_before'], goals_after_pp_failed=a['pp_failed_after'],
                                    focus_evidence='native_ids' if a['ids_before'] is not None else 'unknown'))
                if tid is None:
                    C['steps_outside_trajectory'] += 1
                else:
                    C['steps_in_trajectory'] += 1
                    if a['action_kind'] == 'head' and a['unbound']:
                        C['CHECK_unbound_head_in_trajectory'] += 1
                if a['is_compound'] and a['action_kind'] not in ('compound_line', 'compound_block', 'calc', 'conv', 'focus'):
                    C['CHECK_compound_kind_mismatch'] += 1
            for o in d.get('observations') or []:
                steps_t.append(dict(proof_id=pid, command_index=o['command_index'], event_index=o['event_index'], in_trajectory=False,
                                    trajectory_id=None, step_index=None, previous_step_index=None, source_action_span=o['src_span'],
                                    source_action_sha256=None, action_utf8=None, action_kind='focus' if o['role'] == 'focus' else None,
                                    is_compound=None, is_shortened_head=None, has_nested_by=None, projection_status=None,
                                    goals_before=None, goals_after=None, goals_before_ids=None, goals_after_ids=None,
                                    focused_before_id=None, focused_after_id=None, goal_count_before=None, goal_count_after=None,
                                    goals_before_pp_failed=False, goals_after_pp_failed=False, focus_evidence='unknown'))
    pq.write_table(pa.Table.from_pylist(proofs_t), f'{out_dir}/proofs.parquet', compression='zstd')
    pq.write_table(pa.Table.from_pylist(steps_t), f'{out_dir}/steps.parquet', compression='zstd')
    pq.write_table(pa.Table.from_pylist(replay_t), f'{out_dir}/replay.parquet', compression='zstd')
    M = dict(counters=dict(C), strata={f'{a}|{b}': dict(v) for (a, b), v in sorted(strata.items())})
    for s in ('goedel', 'lts', 'all'):
        c = collections.Counter()
        for (a, b), v in strata.items():
            if b == '8+' and (s == 'all' or a == s):
                c.update(v)
        tot = sum(c.values())
        M[f'cold_replay_8plus_{s}'] = dict(total=tot, rate=round(c['passed'] / tot, 4) if tot else None, by_status=dict(c))
    json.dump(M, open(f'{out_dir}/metrics.json', 'w'), indent=1)
    print(json.dumps(M, indent=1))


def export_driver(out_dir, env_json):
    """lvr_trajectory_driver_v2_input_v1 JSONL, one record per segment (needs the flat files: re-read flat_items.jsonl)."""
    env = json.load(open(env_json))
    flats = {}
    for l in open(f'{out_dir}/flat_items.jsonl'):
        it = json.loads(l); flats[it['id'][:-5]] = it['code'].encode()
    n = 0
    with open(f'{out_dir}/driver_v2_input.jsonl', 'w') as f:
        for line in read_jsonl_zst(f'{out_dir}/expected.jsonl.zst'):
            ex = json.loads(line)
            fb = flats.get(ex['id'])
            if fb is None:
                continue
            for d in ex['decls']:
                if d.get('exclusion'):
                    continue
                acts, offs = d['actions'], d['flat_action_offsets']
                for si, seg in enumerate(d['segments']):
                    pre = fb[:offs[seg[0]]]
                    tid = f"{ex['id']}::{d['decl']}::seg{si}"
                    last_closed = ser_state(acts[seg[-1]]['full_after']) == [] and seg[-1] == len(acts) - 1
                    rec = dict(schema=DRIVER_IFACE, trajectory_id=tid,
                               environment_inventory_sha256=env['environment_inventory_sha256'],
                               replay_environment_sha256=env['replay_environment_sha256'],
                               source_ref=ex['source_ref'], source_ref_sha256=ex['source_ref_sha256'],
                               source_file_sha256=ex['flat_sha256'],
                               prefix_utf8=pre.decode('utf-8'), prefix_source_sha256=sha(pre),
                               expected_initial_goals=ser_state(acts[seg[0]]['full_before']),
                               actions=[dict(step_index=j, action_utf8=fb[offs[ai]:d['flat_action_ends'][ai]].decode('utf-8'),
                                             action_sha256=None, expected_goals_after=ser_state(acts[ai]['full_after']))
                                        for j, ai in enumerate(seg)],
                               state_serializer_version=SER, expected_terminal='closed' if last_closed else 'open_segment')
                    for a in rec['actions']:
                        a['action_sha256'] = sha(a['action_utf8'])
                    f.write(json.dumps(rec, ensure_ascii=False) + '\n'); n += 1
    print('driver_v2 records', n)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'envinv':
        envinv(*sys.argv[2:6])
    elif cmd == 'prep':
        a = sys.argv[2:]
        prep(a[0], a[1], a[2], a[3], a[4], int(a[5]), a[6])
    elif cmd == 'linearize':
        linearize(*sys.argv[2:5])
    elif cmd == 'compare':
        compare(*sys.argv[2:5])
    elif cmd == 'export':
        export_driver(*sys.argv[2:4])


def kinds(out_dir):
    """Diagnostic: node kinds found inside atomic actions (what makes an action compound)."""
    C = collections.Counter(); A = collections.Counter()
    for line in read_jsonl_zst(f'{out_dir}/expected.jsonl.zst'):
        ex = json.loads(line)
        for d in ex['decls']:
            for o in d.get('observations') or []:
                if o['role'] == 'inside_action':
                    C[o['kind']] += 1
            for a in d.get('actions') or []:
                A[(a['action_kind'], a['is_compound'], a['has_nested_by'])] += 1
    print(json.dumps(dict(C.most_common(40)), indent=0))
    print(json.dumps({str(k): v for k, v in A.most_common()}, indent=0))


if __name__ == '__main__' and sys.argv[1] == 'kinds':
    kinds(sys.argv[2])


def diag(out_dir, replay_dir, n_ex=4):
    """Diagnostic (private, stdout to scratch log): replay failure classes and a few expected-vs-observed examples."""
    import pyarrow.parquet as pq
    R = pq.read_table(f'{out_dir}/replay.parquet').to_pylist()
    print('by class', collections.Counter((r['status'], r['failure_class'], r['first_mismatch_step']) for r in R).most_common(15))
    st = collections.Counter()
    for f in glob.glob(f'{replay_dir}/stats-*.json'):
        d = json.load(open(f)); st.update({k: v for k, v in d.items() if isinstance(v, int) and (k in ('items', 'pass', 'fail') or k.startswith('fail_'))})
    print('replay trace', dict(st))
    bad = [r for r in R if r['status'] == 'failed' and r['tested_steps'] <= 3][:200]
    want = {r['proof_id'].split('::')[0] for r in bad[:n_ex]}
    obsd = {}
    for path in sorted(glob.glob(f'{replay_dir}/raw-*.jsonl.zst')):
        for line in read_jsonl_zst(path):
            r = json.loads(line)
            if r['id'][:-5] in want:
                obsd[r['id'][:-5]] = r
    flats = {}
    for l in open(f'{out_dir}/flat_items.jsonl'):
        it = json.loads(l)
        if it['id'][:-5] in want:
            flats[it['id'][:-5]] = it['code']
    for line in read_jsonl_zst(f'{out_dir}/expected.jsonl.zst'):
        ex = json.loads(line)
        if ex['id'] not in want:
            continue
        r = obsd.get(ex['id'], {})
        print('=' * 30, ex['id'], 'replay ok', r.get('ok'), 'errors', [e.get('msg', '')[:200] for e in (r.get('errors') or [])][:3])
        fb = flats[ex['id']].encode()
        for d in ex['decls']:
            if d.get('exclusion'):
                continue
            offs = d['flat_action_offsets_tracer']; acts = d['actions']
            print('-- decl', d['decl'], 'n_actions', len(acts), 'offs', offs[:5])
            obs = [s for s in r.get('steps') or [] if s.get('original') and s['kind'] not in WRAP]
            print('   observed starts (first 12):', sorted({s['start']['byte'] for s in obs})[:12])
            for k, a in enumerate(acts[:3]):
                print(f'   action {k} kind={a["action_kind"]} text={a["text"][:100]!r}')
                print('     exp before:', [g[:160] for g in (ser_state(a['full_before']) or [])][:2])
                cand = [s for s in obs if s['start']['byte'] == offs[k]]
                if cand:
                    o = max(cand, key=lambda s: s['end']['byte'] - s['start']['byte'])
                    print('     obs before:', [g[:160] for g in (ser_state(o['goals_before']) or [])][:2], o['kind'])
                    print('     exp after :', [g[:160] for g in (ser_state(a['full_after']) or [])][:2])
                    print('     obs after :', [g[:160] for g in (ser_state(o['goals_after']) or [])][:2])
                else:
                    print('     no observed node at offset; flat bytes there:', fb[offs[k]:offs[k] + 60])
            break


if __name__ == '__main__' and sys.argv[1] == 'diag':
    diag(sys.argv[2], sys.argv[3])


def diag_closure(out_dir, replay_dir, n_ex=12):
    import pyarrow.parquet as pq
    R = [r for r in pq.read_table(f'{out_dir}/replay.parquet').to_pylist() if r['failure_class'] == 'closure']
    print('closure fails by set', collections.Counter(r['pilot_set'] for r in R))
    want = collections.OrderedDict()
    for r in R:
        fid, decl = r['proof_id'].split('::')[0], r['proof_id'].split('::')[1]
        want.setdefault(fid, set()).add(decl)
    sample = dict(list(want.items())[:n_ex])
    C = collections.Counter()
    for path in sorted(glob.glob(f'{replay_dir}/raw-*.jsonl.zst')):
        for line in read_jsonl_zst(path):
            r = json.loads(line)
            fid = r['id'][:-5]
            if fid not in want:
                continue
            names = {d['name']: d for d in r.get('decls') or []}
            for decl in want[fid]:
                rd = by_decl(names, decl)
                if rd is None:
                    c = [k for k in names if k == decl or k.endswith('.' + decl)]
                    C['lookup_' + ('none' if not c else 'ambiguous')] += 1
                    if fid in sample:
                        print('LOOKUP', fid, decl, c[:4], 'n_decls', len(names), 'errors', r.get('n_errors'))
                else:
                    C['bad_axioms:' + ','.join(rd.get('bad_axioms') or [])[:60]] += 1
                    if fid in sample:
                        print('AXIOMS', fid, decl, rd.get('bad_axioms'), 'errors', [e.get('msg', '')[:150] for e in r.get('errors') or []][:2])
    print(json.dumps(C.most_common(20), indent=0))


if __name__ == '__main__' and sys.argv[1] == 'diag_closure':
    diag_closure(sys.argv[2], sys.argv[3])
