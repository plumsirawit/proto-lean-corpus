"""Custody-only historical comparison. No signing, authorization or grants.

Recompute the original per-request family decisions before the separate
cross-request ancestry and descendant quarantine. Compare canonical family
records and eligible subset against independently authenticated commitments.
"""
from collections import defaultdict

from .formalmath_admission import digest, pin, require
from .formalmath_reference_audit import CHANNELS
from .formalmath_withdrawals import RANK


def compare(bindings, statuses, outcomes, *, expected, subset, guard):
    guard()
    require(bindings and bindings.keys() == statuses.keys() and pin(expected) and pin(subset)
            and outcomes.keys() == CHANNELS.keys(), "replay coverage")
    holds = set()
    for name, stream in outcomes.items():
        guard()
        require(stream.keys() == bindings.keys(), "member coverage")
        for handle, triple in stream.items():
            require(type(triple) is list and len(triple) == 3
                    and all(type(bit) is bool for bit in triple), "comparison flags")
            if name not in ("math_surface", "math_types") and any(triple):
                holds.add(handle)
    groups = defaultdict(list)
    for handle, pair in sorted(bindings.items()):
        require(pin(handle) and type(pair) is list and len(pair) == 2
                and all(map(pin, pair)) and statuses[handle] in RANK, "request member")
        groups[pair[1]].append(dict(handle=handle, binding=pair[0], family=pair[1]))
    records, accepted = [], []
    for i, (group, members) in enumerate(sorted(groups.items())):
        if i % 128 == 0:
            guard()
        keys = [m["handle"] for m in members]
        status = max((statuses[k] for k in keys), key=RANK.get)
        passes = status == "active" and holds.isdisjoint(keys)
        if passes:
            accepted.extend(keys)
        records.append(dict(family=group, members=members, withdrawal=status,
                            disposition="continue" if passes else "pending"))
    guard()
    return dict(families=len(records), members=len(bindings),
                decisions_match=digest(records) == expected,
                subset_match=digest(sorted(accepted)) == subset)
