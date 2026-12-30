"""Pilot 1 ATOM rule (learned-variable-recurrence scripts/lp_views.py @ 6b92524b), applied to FormalMath-02
tracer output. Constants and decision order are copied verbatim from the reference; only the input adapter differs.

Input: one tracer item (dict with 'steps': list of TacticInfo nodes with kind/start/end/original/text/goals_*).
Output: list of (step, atom_class, emitted_tactic, pilot1_keep) plus a Counter of decisions.

Differences from the reference, all deliberate and reported:
  * one row per distinct (start, end) span: the first occurrence in elaboration order is kept, later repeats of the
    same span (e.g. under `<;>` or `all_goals`) are counted as `dup_span` (Plum, 30 Dec: deduplicate on spans);
  * `_scan` is copied verbatim from scripts/st_cut.py @ 6b92524b.
"""
import re, collections

WRAP = {'Lean.Parser.Tactic.tacticSeq', 'Lean.Parser.Tactic.tacticSeq1Indented', 'Lean.Parser.Term.byTactic',
        'Lean.Parser.Tactic.tacticSeqBracketed', 'Lean.Parser.Tactic.Conv.convSeq',
        'Lean.Parser.Tactic.Conv.convSeq1Indented', 'Lean.Parser.Tactic.Conv.convSeqBracketed'}
TACPFX = ('Lean.Parser.Tactic.', 'Mathlib.Tactic.', 'Lean.Elab.Tactic.', 'Batteries.Tactic.', 'Aesop.', 'Lean.cdot',
          'Std.Tactic.', 'Lean.Parser.Term.', 'Mathlib.', 'Lean.calc', 'Lean.Parser.Command.', 'Lean.')
HEAD_KW = ('have', 'haveI', 'suffices', 'obtain', 'replace')
MAXLEN = 192


def isstep(k):
    return k not in WRAP and k not in ('Lean.cdotTk', 'by', 'null', 'ident') and (k.startswith(TACPFX) or k.startswith('«tactic'))


OPEN, CLOSE = "([{⟨⦃⟦", ")]}⟩⦄⟧"


# verbatim copy of st_cut._scan @ 6b92524b
def _scan(s):
    """Per character: bracket depth before it and whether it is code (not in a string or comment)."""
    depth, code, d, i, n = [0] * len(s), [False] * len(s), 0, 0, len(s)
    in_str, block = False, 0
    while i < n:
        c = s[i]
        if in_str:
            depth[i] = d
            if c == "\\" and i + 1 < n:
                depth[i + 1] = d; i += 2; continue
            if c == '"':
                in_str = False
            i += 1; continue
        if block:
            depth[i] = d
            if s.startswith("/-", i):
                block += 1; depth[i + 1] = d; i += 2; continue
            if s.startswith("-/", i):
                block -= 1; depth[i + 1] = d; i += 2; continue
            i += 1; continue
        if c == '"':
            depth[i] = d; in_str = True; i += 1; continue
        if s.startswith("/-", i):
            depth[i] = d; block = 1; i += 1; continue
        if s.startswith("--", i):
            j = s.find("\n", i)
            j = n if j < 0 else j
            for k in range(i, j):
                depth[k] = d
            i = j; continue
        depth[i], code[i] = d, True
        if c in OPEN:
            d += 1
        elif c in CLOSE:
            d = max(0, d - 1)
        i += 1
    return depth, code


def head_of(t):
    first = re.split(r'\s', t, 1)[0]
    if first not in HEAD_KW:
        return None
    depth, code = _scan(t)
    colon = None
    for i, ch in enumerate(t):
        if not code[i] or depth[i] != 0:
            continue
        if t.startswith(':=', i) or (t.startswith('by', i) and (i == 0 or not (t[i-1].isalnum() or t[i-1] in "_'.")) and
                                     (i + 2 == len(t) or not (t[i+2].isalnum() or t[i+2] in "_'"))):
            if colon is None:
                return None
            h = t[:i].rstrip()
            return h if len(h) > len(first) else None
        if ch == ':' and not t.startswith(':=', i) and colon is None:
            colon = i
    return None


def _key(p):
    return (p['line'], p['column'])


def atomize(steps):
    """steps: tracer step dicts of one item (one file). Returns (rows, Counter)."""
    C = collections.Counter()
    # the reference keeps only original-syntax rows (raw `original`)
    # one row per exact span among *eligible* nodes (ATOM v1.1: lowest eligible ordinal per span). Wrappers such as
    # tacticSeq share their span with the single tactic they wrap, so deduplicating before the step filter would drop
    # the tactic; non-step original nodes are kept here and rejected below exactly as in the reference.
    seen, uniq = set(), []
    for st in sorted(steps, key=lambda s: s['ord']):
        C['nodes'] += 1
        if not st['original']:
            C['drop_synthetic'] += 1; continue
        if isstep(st['kind']):
            sp = (st['start']['byte'], st['end']['byte'])
            if sp in seen:
                C['dup_span'] += 1; continue
            seen.add(sp)
        uniq.append(st)
    # child counts: strictly larger enclosing step spans
    L = [(_key(s['start']), _key(s['end']), i) for i, s in enumerate(uniq) if isstep(s['kind'])]
    L.sort(key=lambda x: (x[0], (-x[1][0], -x[1][1])))
    child = collections.Counter(); stck = []
    for s, e, i in L:
        while stck and not (stck[-1][0] <= s and e <= stck[-1][1]):
            stck.pop()
        for a in stck:
            if (a[0], a[1]) != (s, e):
                child[a[2]] += 1
        stck.append((s, e, i))
    rows = []
    for i, st in enumerate(uniq):
        C['rows'] += 1
        g = '\n'.join(st['goals_before'] or []); raw = st['text'] or ''
        if not g.strip() or not raw.strip():
            C['drop_empty'] += 1; continue
        t = raw.strip(); k = st['kind']
        # Pilot 1 drops tactics over 192 raw characters (its model-view cap). Clipping is a projection decision for
        # v0.6, so such rows are emitted with pilot1=False; pilot1=True marks exactly the reference's kept rows.
        long_ = len(raw) > MAXLEN and not (isstep(k) and child[i] and '\n' in t and head_of(t) is not None)
        if not isstep(k):
            C['atom_drop_fragment_or_wrapper'] += 1; continue
        if not child[i]:
            rows.append((st, 'leaf', t, not long_)); C['atom_leaf' + ('_gt192' if long_ else '')] += 1; continue
        if k in ('Lean.cdot', 'Lean.Parser.Tactic.classical'):
            C['atom_drop_cdot_classical'] += 1; continue
        if 'calc' in k.lower():
            rows.append((st, 'calc', t, not long_)); C['atom_calc' + ('_gt192' if long_ else '')] += 1; continue
        if '\n' not in t:
            rows.append((st, 'oneline', t, not long_)); C['atom_oneline_container' + ('_gt192' if long_ else '')] += 1; continue
        h = head_of(t)
        if h is not None:
            ok = len(h) <= MAXLEN
            rows.append((st, 'head', h, ok)); C['atom_head' + ('' if ok else '_gt192')] += 1; continue
        C['atom_drop_multiline_container'] += 1
    return rows, C


PUNCT = set('()[]{}⟨⟩;,.:·<>|$')


def v11_ok(st, cls, tac):
    """ATOM v1.1 extra exclusions (FormalMath STATUS c8cb7c6): Lean.Parser.Term.*, stray then/else, decreasingBy,
    bare punctuation, sorry/admit. Applied on top of the Pilot 1 decision; reported as a flag, never a silent drop."""
    k = st['kind']; t = tac.strip()
    if k.startswith('Lean.Parser.Term.'):
        return False, 'term_kind'
    if t in ('then', 'else') or t.startswith(('then ', 'else ')) and '\n' not in t and len(t.split()) == 1:
        return False, 'stray_then_else'
    if 'decreasingBy' in k or t.startswith('decreasing_by'):
        return False, 'decreasing_by'
    if t and all(c in PUNCT or c.isspace() for c in t):
        return False, 'punctuation'
    if t in ('sorry', 'admit') or k in ('Lean.Parser.Tactic.tacticSorry', 'Lean.Parser.Tactic.tacticAdmit'):
        return False, 'sorry_admit'
    return True, ''
