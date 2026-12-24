"""Private exhaustive screening comparisons, independent of posting lists.

Run inside the isolated worker on normalized inputs. Each invocation covers
one precommitted population, environment and channel. The caller must also
validate normalization, supplementary populations, family and ancestry holds.
Agreement here alone cannot authorize a signature or release.
"""
import hashlib
import json
import re

from .formalmath_admission import pin, require


def _intersection(left, right):
    i = j = count = 0
    while i < len(left) and j < len(right):
        if left[i] < right[j]:
            i += 1
        elif left[i] > right[j]:
            j += 1
        else:
            count += 1
            i += 1
            j += 1
    return count


def triggered(channel, left, right):
    """Exact integer comparisons on sorted distinct sealed feature lists."""
    require(channel in ("surface", "type"), "audit channel")
    n = _intersection(left, right)
    if n == 0:
        return False
    union = len(left) + len(right) - n
    if channel == "surface":
        return 10 * n >= 7 * union or 10 * n >= 9 * min(len(left), len(right))
    return 4 * n >= 3 * len(left) or 4 * n >= 3 * union


def _feature(value):
    require(type(value) is str and re.fullmatch("[0-9a-f]{48}", value), "sealed feature")
    return value


def _seal(key, value):
    require(pin(value), "candidate feature")
    return hashlib.blake2b(bytes.fromhex(value), digest_size=24, key=key).hexdigest()


def _reference(line, channel):
    row = json.loads(line)
    require((json.dumps(row, separators=(",", ":")) + "\n").encode() == line, "audit frame")
    if channel == "surface":
        identity, ordinal, pair = row
        require(type(ordinal) is int and ordinal >= 0, "surface ordinal")
    else:
        identity, pair = row
    exact, parts = pair
    require(type(parts) is list and parts == sorted(set(parts)), "reference order")
    return _feature(identity), _feature(exact), [_feature(x) for x in parts]


def check_channel(selection, candidates, expected, lines, *, key, channel, file_pin, count, guard):
    """Compare every selected member with every row, including overflow rows.

    Expected is a private per-member triple of booleans for identity,
    exact feature and approximate overlap in this one channel. Reject
    unexplained disagreement in either direction, including planted misses.
    """
    guard()
    require(channel in ("surface", "type") and type(key) is bytes and len(key) == 32
            and pin(file_pin) and type(count) is int and count > 0, "channel binding")
    groups = selection["members"]
    handles = [h for group in groups.values() for h in group]
    require(groups and all(groups.values()) and all(map(pin, groups))
            and all(map(pin, handles)) and len(handles) == len(set(handles))
            and set(handles) == candidates.keys() == expected.keys(), "audit member coverage")
    exact, parts = ("surface", "windows") if channel == "surface" else ("structural", "subtrees")
    queries, hits = {}, {}
    for handle in handles:
        candidate = candidates[handle]
        values = candidate[parts]
        require(type(values) is list and len(values) == len(set(values)), "candidate features")
        require(type(expected[handle]) is list and len(expected[handle]) == 3
                and all(type(x) is bool for x in expected[handle]), "primary result")
        queries[handle] = (_seal(key, candidate["name_hash"]), _seal(key, candidate[exact]),
                           sorted(_seal(key, value) for value in values))
        hits[handle] = [False, False, False]
    stream = hashlib.sha256()
    covered = 0
    for line in lines:
        if covered % 64 == 0:
            guard()
        require(covered < count, "extra reference row")
        stream.update(line)
        identity, value, features = _reference(line, channel)
        for handle, (name, content, tokens) in queries.items():
            result = hits[handle]
            result[0] |= name == identity
            result[1] |= content == value
            result[2] |= triggered(channel, tokens, features)
        covered += 1
    require(covered == count and stream.hexdigest() == file_pin, "audit reference coverage")
    require(hits == expected, "independent channel disagreement")
    guard()
    return dict(families=len(groups), members=len(handles), rows=covered,
                comparisons=covered * len(handles))
