"""Check an ordered replay against the source, the flat oracle and all four arms.

The caller verifies immutable inputs and runs Lean in isolation. Outputs here
are local observations only. No screening or admission decision is issued.
"""
from hashlib import sha256
from json import dumps

from formalmath_pairtrial import ORDER, require


def identity(value):
    return sha256(dumps(value, sort_keys=True, separators=(",", ":"),
                        ensure_ascii=True, allow_nan=False).encode()).hexdigest()


def matched_sequence(source, oracle, arms):
    """Return ordered and legacy pair hashes for one complete matched proof."""
    require(isinstance(source, bytes) and tuple(arms) == ORDER, "source or arm order")
    source.decode("utf-8")
    ordered = arms[ORDER[0]]
    require(isinstance(ordered, list) and ordered and isinstance(oracle, list)
            and len(ordered) == len(oracle), "incomplete replay")
    require(all(identity(arm) == identity(ordered) for arm in arms.values()), "arm drift")
    previous = None
    cursor = 0
    pairs = []
    for row, flat in zip(ordered, oracle):
        require(isinstance(row, list) and len(row) == 6, "step shape")
        lo, hi, before, after, goals, end = row
        require(type(lo) is int and type(hi) is int and cursor <= lo < hi <= len(source),
                "invalid span")
        for ids, views in ((before, goals), (after, end)):
            require(isinstance(ids, list) and isinstance(views, list)
                    and len(ids) == len(views)
                    and all(isinstance(x, str) and x and "\x00" not in x for x in ids + views)
                    and len(set(ids)) == len(ids), "malformed goal frame")
        require(before and (len(before) == 1 if previous is None else previous == (before, goals)),
                "discontinuous goals")
        state = "\n\n".join(goals)
        require(identity(flat) == identity([lo, hi, before, after, state, "\n\n".join(end)]),
                "reference drift")
        tactic = source[lo:hi].decode("utf-8")
        require(tactic.strip() and "\x00" not in tactic, "invalid tactic")
        pairs.append((identity([goals, tactic]), identity([state, tactic])))
        previous = after, end
        cursor = hi
    require(previous == ([], []), "open proof")
    return pairs
