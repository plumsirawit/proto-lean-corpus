"""Statement normalization and near-duplicate signatures for parents and protected panels.

norm_statement: strip comments, drop the `theorem|lemma|example <name>` head, drop `:= by sorry` / proof,
collapse whitespace, alpha-rename bound identifiers in binders `(x y : T)` / `∀ x,` / `∃ x,` / `fun x` to v0, v1, ...
in order of first binding. digitmask: additionally replace digit runs with '#'. minhash: char 5-gram MinHash (128).
"""
import re, hashlib, struct

COMMENT = re.compile(r'/-.*?-/|--[^\n]*', re.S)
HEAD = re.compile(r'^\s*(?:@\[[^\]]*\]\s*)?(?:private\s+|protected\s+|noncomputable\s+)*(theorem|lemma|example)\s*([^\s(:{\[⦃]*)', re.S)
BINDER = re.compile(r'[(\[{⦃]\s*((?:[^\s:()\[\]{}⦃⦄]+\s+)*[^\s:()\[\]{}⦃⦄]+)\s*:')
QUANT = re.compile(r'(∀|∃!?|fun|λ|∑|∏|⋃|⋂)\s+((?:[^\s,:=>↦()]+\s*)+?)\s*(?:[,:]|=>|↦)')
IDENT = re.compile(r"[A-Za-z_\u0370-\u03ff\u1d00-\u1dbf\u2070-\u209f][A-Za-z0-9_'\u0370-\u03ff\u2070-\u209f!?]*")


def statement_of(code, name=None):
    """The statement text of the theorem `name` (or the last theorem) in code, up to its `:=`."""
    s = COMMENT.sub(' ', code)
    starts = [m for m in re.finditer(r'(?m)^\s*(?:@\[[^\]]*\]\s*)?(?:theorem|lemma)\s+(\S+)', s)]
    if not starts:
        return None
    m = None
    if name:
        for x in starts:
            if x.group(1) == name:
                m = x
    if m is None:
        m = starts[-1]
    t = s[m.start():]
    # cut at depth-0 ':=' (first one)
    d = 0
    for i, c in enumerate(t):
        if c in '([{⟨⦃': d += 1
        elif c in ')]}⟩⦄': d -= 1
        elif d == 0 and t.startswith(':=', i):
            return t[:i]
    return t


def norm_statement(stmt):
    s = COMMENT.sub(' ', stmt)
    s = HEAD.sub('', s, count=1)
    s = re.sub(r':=\s*by\s+sorry\s*$', '', s.strip())
    s = re.sub(r'\s+', ' ', s).strip()
    names = []
    for m in BINDER.finditer(s):
        names += m.group(1).split()
    for m in QUANT.finditer(s):
        names += [x for x in m.group(2).split() if IDENT.fullmatch(x)]
    ren = {}
    for n in names:
        if n not in ren and n not in ('_',):
            ren[n] = f'v{len(ren)}'
    if ren:
        s = IDENT.sub(lambda m: ren.get(m.group(0), m.group(0)), s)
    s = re.sub(r'\s*([(),:\[\]{}])\s*', r'\1', s)
    return s


def digitmask(s):
    return re.sub(r'\d+', '#', s)


def h(s):
    return hashlib.sha256(s.encode()).hexdigest()


_P = (1 << 61) - 1
_A = [(hashlib.blake2b(b'a%d' % i, digest_size=8).digest(), hashlib.blake2b(b'b%d' % i, digest_size=8).digest()) for i in range(128)]
_A = [(int.from_bytes(a, 'little') % _P | 1, int.from_bytes(b, 'little') % _P) for a, b in _A]


def minhash(s, k=5):
    s = re.sub(r'\s+', '', s)
    grams = {s[i:i+k] for i in range(max(1, len(s) - k + 1))}
    hs = [int.from_bytes(hashlib.blake2b(g.encode(), digest_size=8).digest(), 'little') for g in grams]
    return [min(((a * x + b) % _P) for x in hs) for a, b in _A]


def jaccard_est(m1, m2):
    return sum(a == b for a, b in zip(m1, m2)) / len(m1)
