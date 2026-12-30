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


V11_KINDS = {'then', 'else', 'Lean.Parser.Termination.decreasingBy', 'sorry', 'admit',
             'Lean.Parser.Tactic.tacticSorry', 'Lean.Parser.Tactic.tacticAdmit'}


def isstep_v1(k):
    return k not in WRAP and k not in ('Lean.cdotTk', 'by', 'null', 'ident') and (k.startswith(TACPFX) or k.startswith('«tactic'))


def v11_reason(k, t=None):
    """Verbatim from lp_views.py@e0631593: why ATOM v1.1 removes a v1 step kind (None: kept)."""
    if k.startswith('Lean.Parser.Term.'):
        return 'term_kind'
    if k in V11_KINDS:
        return 'keyword_termination_sorry'
    if not any(c.isalnum() for c in k):
        return 'bare_punctuation'
    if t is not None and t.strip() in ('sorry', 'admit'):
        return 'keyword_termination_sorry'
    return None


def isstep(k):
    """ATOM v1.1 step kind (lp_views.py@e0631593 with --v11)."""
    return isstep_v1(k) and v11_reason(k) is None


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
    """ATOM v1.1 = lp_views.py@e0631593 --v11, on one proof file's tracer nodes.
    Returns (rows, Counter); a row is (step, atom_class, emitted_tactic, pilot1_keep) where pilot1_keep marks rows that
    also satisfy the reference's 192-character model-view cap (kept here as a flag, the projection decides)."""
    C = collections.Counter()
    orig = []
    for st in sorted(steps, key=lambda s: s['ord']):
        C['nodes'] += 1
        if not st['original']:
            C['drop_synthetic'] += 1; continue
        orig.append(st)
    # step candidates for exact-span ties and child counts (reference: isstep and not sorry/admit text)
    cand = [i for i, s in enumerate(orig) if isstep(s['kind']) and (s['text'] or '').strip() not in ('sorry', 'admit')]
    best = {}
    for i in cand:
        sp = (orig[i]['start']['byte'], orig[i]['end']['byte'])
        if sp not in best:
            best[sp] = i                          # sorted by ordinal: first is lowest
    keep = set(best.values()); tie_dup = {i for i in cand if i not in keep}
    L = [(_key(orig[i]['start']), _key(orig[i]['end']), i) for i in cand if i in keep]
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
    for i, st in enumerate(orig):
        C['rows'] += 1
        g = '\n'.join(st['goals_before'] or []); raw = st['text'] or ''
        if not g.strip() or not raw.strip():
            C['drop_empty'] += 1; continue
        t = raw.strip(); k = st['kind']
        long_ = len(raw) > MAXLEN and not (isstep(k) and child[i] and '\n' in t and head_of(t) is not None)
        if isstep_v1(k) and (v11_reason(k, t) is not None or i in tie_dup):
            C['atom_drop_v11_' + ('tie_dup' if v11_reason(k, t) is None else v11_reason(k, t))] += 1; continue
        if not isstep(k):
            C['atom_drop_fragment_or_wrapper'] += 1; continue
        sfx = '_gt192' if long_ else ''
        if not child[i]:
            rows.append((st, 'leaf', t, not long_)); C['atom_leaf' + sfx] += 1; continue
        if k in ('Lean.cdot', 'Lean.Parser.Tactic.classical'):
            C['atom_drop_cdot_classical'] += 1; continue
        if 'calc' in k.lower():
            rows.append((st, 'calc', t, not long_)); C['atom_calc' + sfx] += 1; continue
        if '\n' not in t:
            rows.append((st, 'oneline', t, not long_)); C['atom_oneline_container' + sfx] += 1; continue
        h = head_of(t)
        if h is not None:
            ok = len(h) <= MAXLEN
            rows.append((st, 'head', h, ok)); C['atom_head' + ('' if ok else '_gt192')] += 1; continue
        C['atom_drop_multiline_container'] += 1
    return rows, C

PUNCT = set('()[]{}⟨⟩;,.:·<>|$')


def v11_ok(st, cls, tac):
    """Rows from atomize() already satisfy ATOM v1.1; kept for the atom_v11 column."""
    return True, ''
