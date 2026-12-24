"""Custody-local screening of sealed features. Never export individual results.

Index candidate features once per channel and stream the entire reference.
The separate audit uses exhaustive comparisons on an independently drawn
sample. These flags alone cannot decide admission or grant custody.
"""
from collections import Counter, defaultdict
import hashlib
import json
import re

from .formalmath_admission import pin, require
from .formalmath_queue import digest
from .formalmath_reference_audit import CHANNELS, GROUPS, TYPES


def _parse(raw, surface):
    require(type(raw) is bytes and 0 < len(raw) <= 16 * 1024**2, "reference frame")
    row = json.loads(raw)
    require((json.dumps(row, separators=(",", ":")) + "\n").encode() == raw,
            "reference encoding")
    if surface:
        identity, ordinal, pair = row
        require(type(ordinal) is int and ordinal >= 0, "signature ordinal")
    else:
        identity, pair = row
    exact, fragments = pair
    require(type(fragments) is list and all(type(x) is str and re.fullmatch("[a-f0-9]{48}", x)
                                           for x in [identity, exact, *fragments])
            and fragments == sorted(set(fragments)), "reference features")
    return identity, exact, fragments


def channel_hits(candidates, lines, *, channel, key, count, file_pin, guard):
    guard()
    require(candidates and channel in ("type", "surface") and pin(file_pin)
            and type(key) is bytes and len(key) == 32 and type(count) is int
            and count > 0, "comparison input")
    surface = channel == "surface"
    exact, parts = ("surface", "windows") if surface else ("structural", "subtrees")

    def sealed(value):
        require(pin(value), "candidate digest")
        return hashlib.blake2b(bytes.fromhex(value), key=key, digest_size=24).hexdigest()

    names, values, postings = (defaultdict(list) for _ in range(3))
    lengths, result = {}, {}
    for i, (handle, item) in enumerate(candidates.items()):
        if i % 128 == 0:
            guard()
        terms = item[parts]
        require(pin(handle) and type(terms) is list and len(terms) == len(set(terms)),
                "candidate index")
        names[sealed(item["name_hash"])].append(handle)
        values[sealed(item[exact])].append(handle)
        for term in terms:
            postings[sealed(term)].append(handle)
        lengths[handle] = len(terms)
        result[handle] = [False, False, False]

    stream = hashlib.sha256()
    rows = 0
    for raw in lines:
        if rows % 64 == 0:
            guard()
        require(rows < count, "extra reference")
        identity, value, fragments = _parse(raw, surface)
        stream.update(raw)
        rows += 1
        for h in names.get(identity, ()):
            result[h][0] = True
        for h in values.get(value, ()):
            result[h][1] = True
        shared = Counter()
        for part in fragments:
            shared.update(postings.get(part, ()))
        for h, hits in shared.items():
            # All intersections are positive. For type overlap the candidate
            # denominator is always at most the union, so it dominates Jaccard.
            a, b = lengths[h], len(fragments)
            if surface:
                match = 17 * hits >= 7 * (a + b) or 10 * hits >= 9 * min(a, b)
            else:
                match = 4 * hits >= 3 * a
            result[h][2] |= match
    require(rows == count and stream.hexdigest() == file_pin, "reference integrity")
    guard()
    return result


def screen(candidates, reference, *, evidence_pin, reference_pin, key, open_stream, guard):
    """Inputs and sealing key are authenticated by the private launcher."""
    guard()
    counts = dict(GROUPS, **TYPES, math_surface=94072, math_types=268881)
    require(reference.keys() == CHANNELS.keys() == counts.keys()
            and digest(reference) == reference_pin and digest(candidates) == evidence_pin,
            "unbound comparison")
    outcomes = {}
    for name, channel in CHANNELS.items():
        binding = reference[name]
        require(set(binding) == {"rows", "sha256"} and binding["rows"] == counts[name],
                "channel population")
        with open_stream(name) as stream:
            outcomes[name] = channel_hits(candidates, stream, channel=channel, key=key,
                                          count=binding["rows"], file_pin=binding["sha256"],
                                          guard=guard)
    guard()
    require(digest(candidates) == evidence_pin and digest(reference) == reference_pin,
            "changed screening inputs")
    return outcomes
