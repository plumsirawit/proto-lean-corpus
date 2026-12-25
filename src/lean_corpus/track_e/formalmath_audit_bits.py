"""Exhaustive private audit with one bit per member, independent of primary.

The caller authenticates the complete population, reference and primary result.
No row selection, retrieval cutoff or early acceptance. Only counts may leave
the worker. This check grants neither admission nor signing authority.
"""
from functools import lru_cache
from hashlib import sha256

from .formalmath_admission import pin, require
from .formalmath_audit_compare import _reference, _seal


def _minimum(channel, a, b):
    # Solve each inequality for the smallest positive integer intersection.
    if channel == "surface":
        return max(1, min((7 * (a + b) + 16) // 17, (9 * min(a, b) + 9) // 10))
    return max(1, min((3 * a + 3) // 4, (3 * (a + b) + 6) // 7))


def _compare(planes, threshold, universe):
    """Unsigned per-member comparison, most significant bit first."""
    tied, above = universe, 0
    for total, need in zip(reversed(planes), reversed(threshold), strict=True):
        above |= tied & total & ~need
        tied &= ~(total ^ need)
    return tied | above


def check_channel(selection, candidates, expected, lines, *, key, channel, file_pin, count, guard):
    guard()
    require(channel in ("surface", "type") and type(key) is bytes and len(key) == 32
            and pin(file_pin) and type(count) is int and count > 0, "channel binding")
    groups = selection["members"]
    handles = [h for group in groups.values() for h in group]
    require(groups and all(groups.values()) and all(map(pin, groups))
            and all(map(pin, handles)) and len(handles) == len(set(handles))
            and set(handles) == candidates.keys() == expected.keys(), "audit member coverage")
    exact, parts = ("surface", "windows") if channel == "surface" else ("structural", "subtrees")
    names, values, terms, lengths = {}, {}, {}, {}
    wanted = [0, 0, 0]
    for i, h in enumerate(handles):
        if i % 128 == 0:
            guard()
        bit = 1 << i
        flags = expected[h]
        require(type(flags) is list and len(flags) == 3
                and all(type(x) is bool for x in flags), "primary result")
        for j, flag in enumerate(flags):
            if flag:
                wanted[j] |= bit
        item = candidates[h]
        tokens = item[parts]
        require(type(tokens) is list and len(tokens) == len(set(tokens)), "candidate features")
        size = len(tokens)
        lengths[size] = lengths.get(size, 0) | bit
        for mapping, field in ((names, "name_hash"), (values, exact)):
            tag = _seal(key, item[field])
            mapping[tag] = mapping.get(tag, 0) | bit
        for token in tokens:
            tag = _seal(key, token)
            mask = terms.get(tag, 0)
            require(not mask & bit, "duplicate sealed feature")
            terms[tag] = mask | bit

    universe = (1 << len(handles)) - 1
    width = max(1, max(lengths).bit_length())

    @lru_cache(maxsize=256)
    def threshold(b):
        out = [0] * width
        for a, members in lengths.items():
            minimum = _minimum(channel, a, b)
            require(minimum.bit_length() <= width, "threshold overflow")
            for i in range(minimum.bit_length()):
                if minimum & (1 << i):
                    out[i] |= members
        return tuple(out)

    stream = sha256()
    hits = [0, 0, 0]
    covered = 0
    for line in lines:
        if covered % 64 == 0:
            guard()
        require(covered < count and type(line) is bytes and 0 < len(line) <= 16 * 1024**2,
                "reference frame")
        stream.update(line)
        identity, value, features = _reference(line, channel)
        hits[0] |= names.get(identity, 0)
        hits[1] |= values.get(value, 0)
        planes = [0] * width
        for token in features:
            carry = terms.get(token, 0)
            i = 0
            while carry:
                require(i < width, "intersection overflow")
                planes[i], carry = planes[i] ^ carry, planes[i] & carry
                i += 1
        hits[2] |= _compare(planes, threshold(len(features)), universe)
        covered += 1
    require(covered == count and stream.hexdigest() == file_pin, "audit reference coverage")
    require(hits == wanted, "independent channel disagreement")
    guard()
    return dict(families=len(groups), members=len(handles), rows=covered,
                comparisons=covered * len(handles))
