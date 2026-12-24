"""Reconcile two private exports after current producer and reader checks.

Compare immutable pair and origin bytes without replaying proofs. Expected
changes come from a separate reviewed decision ledger, never the exports.
A removal still requires quarantine of affected descendants by the caller.
"""
from hashlib import sha256
from itertools import zip_longest
import json

from .formalmath_admission import frame, pin, require


def _keyed(files, pins, guard):
    names = {"pairs.jsonl", "evidence.jsonl", "manifest.json", "receipt.json"}
    require(files.keys() == pins.keys() == names, "snapshot inventory")
    for name, raw in files.items():
        require(pin(pins[name]) and sha256(raw).hexdigest() == pins[name], "file drift")
    pairs, evidence = (files[name].splitlines(keepends=True)
                       for name in ("pairs.jsonl", "evidence.jsonl"))
    previous = ""
    for i, (row, origin) in enumerate(zip_longest(pairs, evidence)):
        if i % 512 == 0:
            guard()
        require(row and origin, "stream coverage")
        pair, entry = json.loads(row), json.loads(origin)
        key = pair["pair_id"]
        require(pin(key) and previous < key == entry["pair_id"]
                and frame(pair) == row and frame(entry) == origin, "row alignment")
        previous = key
        yield key, row, origin
    require(previous, "empty snapshot")


def reconcile_exports(previous, current, *, old_pins, new_pins, old_ids, new_ids, guard):
    """Check an exact version transition. Return only aggregate counts."""
    guard()
    before, after = set(old_ids), set(new_ids)
    prior = _keyed(previous, old_pins, guard)
    successor = _keyed(current, new_pins, guard)
    left, right = next(prior), next(successor)
    added = removed = retained = 0
    while left or right:
        if not right or (left and left[0] < right[0]):
            require(left[0] in before and left[0] not in after, "unexpected removal")
            removed += 1
            left = next(prior, None)
        elif not left or right[0] < left[0]:
            require(right[0] in after and right[0] not in before, "unexpected addition")
            added += 1
            right = next(successor, None)
        else:
            require(left == right and left[0] in before and left[0] in after,
                    "changed retained evidence")
            retained += 1
            left, right = next(prior, None), next(successor, None)
    require(removed + retained == len(before) and added + retained == len(after),
            "missing expected rows")
    guard()
    return dict(added=added, removed=removed, retained=retained)
