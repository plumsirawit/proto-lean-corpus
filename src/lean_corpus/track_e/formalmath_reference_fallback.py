"""Custody-local verification of the two fallback renderer elisions.

The producer omitted a keyword next to each non-source placeholder during
transport. Reconstruct only the documented pair, never a tactic body. The
transport remains immutable. Require a separate original-byte commitment.
"""
from hashlib import sha256
from unicodedata import normalize

from .formalmath_admission import require, pin
from .formalmath_reference_ingress import _line, _surface
from .formalmath_reference_normalize import _digest, _encode, _pair, _sealed

MARKER = "\x01elided-tactic-body\x01"


def historical(raw, *, transport_pin, original_pin, length, key, primary, guard):
    """Return only sealed features to the isolated worker after both checks."""
    guard()
    require(type(raw) is bytes and 0 < len(raw) <= 16 * 1024**2
            and pin(transport_pin) and sha256(raw).hexdigest() == transport_pin
            and type(key) is bytes and len(key) == 32
            and pin(original_pin) and type(length) is int and length > 0, "fallback input")
    lines = raw.split(b"\n")
    require(len(lines) == 3 and not lines[2], "fallback population")
    restored = []
    for line in lines[:2]:
        guard()
        row = _line(line + b"\n")
        group = _surface(row)
        require(_encode(row) == line and row[1] == 0 and len(row[2]) == 1,
                "fallback framing")
        tokens = row[2][0]
        require(tokens.count(MARKER) == 1
                and all(t == MARKER or "\x01" not in t for t in tokens), "fallback marker")
        location = tokens.index(MARKER)
        original = tokens[:location] + ["by"] + tokens[location:]
        restored.append([group, 0, [original]])
    require(restored[0][0] != restored[1][0], "repeated group")
    before = b"".join(_encode(row) + b"\n" for row in restored)
    require(len(before) == length and sha256(before).hexdigest() == original_pin,
            "historical fallback commitment")
    result = []
    for group, _, rows in restored:
        guard()
        terms = [normalize("NFC", t) for t in rows[0]]
        exact = _digest(terms)
        windows = {_digest(terms[i-5:i]) for i in range(5, len(terms) + 1)}
        pair = _pair(key, [exact, sorted(windows or {exact})])
        require(primary(key, rows[0]) == pair, "fallback disagreement")
        result.append([_sealed(key, group), 0, pair])
    guard()
    return b"".join(_encode(row) + b"\n" for row in result)
