"""Type-only aggregate commitments inside an isolated reference worker.

Never persist raw rows here. The caller keeps the resulting digests private.
"""
from hashlib import sha256
import json

from .formalmath_admission import require
from .formalmath_reference import split_type_stream


def _hash(value):
    raw = json.dumps(value, sort_keys=True, allow_nan=False, ensure_ascii=False,
                     separators=(",", ":")).encode("utf-8")
    return sha256(raw).hexdigest()


def summarize(lines, *, expected_modules, guard):
    """Use each declaration exactly once, preserving any repeated names."""
    names, hashes = [], []
    for i, row in enumerate(split_type_stream(lines, expected_modules=expected_modules, guard=guard)):
        if i % 128 == 0:
            guard()
        names.append(row[0])
        hashes.append(_hash(row))
    result = dict(rows=len(names), distinct_names=len(set(names)),
                  sorted_names_sha256=_hash(sorted(names)),
                  sorted_row_digests_sha256=_hash(sorted(hashes)))
    guard()
    return result


def verify_stream(lines, *, expected_modules, expected, guard):
    """Compare a complete stream with a separately pinned type-only record."""
    result = summarize(lines, expected_modules=expected_modules, guard=guard)
    require(type(expected["type_records"]) is type(expected["distinct_names"]) is int
            and expected == dict(type_records=result["rows"],
                                 distinct_names=result["distinct_names"],
                                 sorted_names_sha256=result["sorted_names_sha256"],
                                 sorted_row_digests_sha256=result["sorted_row_digests_sha256"]),
            "type-only commitment mismatch")
    guard()
    return result["rows"]
