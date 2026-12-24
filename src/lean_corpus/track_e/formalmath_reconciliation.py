"""Independent reconciliation of sealed proof manifests and closed families."""

from collections import defaultdict

from .formalmath_completion import inventory


def reconcile(units, graph_holds, manifests, batches, *, pending_count, pending=None):
    """Bind identities from authenticated inputs before checking queue counts.

    The caller pins the full producer inventory and the exact manifest and
    batch rosters. Each batch contains (families, actions). When a controller
    reports only a count, derive pending membership from the receipt gaps.
    """
    plan = inventory(units, graph_holds)
    observed = set()
    for manifest in manifests:
        for proof in manifest:
            if proof in observed or proof not in units:
                raise ValueError("duplicate or unknown proof")
            observed.add(proof)
    missing = units.keys() - observed
    if missing != graph_holds:
        raise ValueError("receipt gaps differ from producer holds")
    waiting = frozenset(units[name][0] for name in missing)
    if pending is not None:
        reported = list(pending)
        if len(reported) != len(waiting) or set(reported) != waiting:
            raise ValueError("incorrect pending family identities")
    by_family = defaultdict(set)
    for family, ids in units.values():
        by_family[family].update(ids)
    released = set()
    for families, actions in batches:
        expected = set()
        for family in families:
            if family not in by_family or family in released:
                raise ValueError("duplicate or unknown family")
            released.add(family)
            expected.update(by_family[family])
        actions = list(actions)
        if not expected or len(actions) != len(expected) or set(actions) != expected:
            raise ValueError("inconsistent batch membership")
    if type(pending_count) is not int or not plan.complete(observed, pending_count, released):
        raise ValueError("inconsistent queue count")
    return waiting
