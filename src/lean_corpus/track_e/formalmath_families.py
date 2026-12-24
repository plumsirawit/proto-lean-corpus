"""Cross-source family closure before screening adoption and split assignment."""
from collections import defaultdict

from .formalmath_admission import digest, pin, require


def closure(coverage, features, provenance, guard):
    """Inputs are authenticated by the caller. Keys are opaque request handles.

    The normalized statement is from the common target with binder names
    erased. Qualified names must already use the reviewed namespace map.
    Surface syntax alone can coincide under different section contexts.
    """
    guard()
    units = coverage["units"]
    require(units and set(units) == set(features), "family coverage")
    parent = {k: k for k in units}
    size = dict.fromkeys(units, 1)

    def find(key):
        while parent[key] != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    def join(x, y):
        a, b = find(x), find(y)
        if a == b:
            return
        if size[a] < size[b]:
            a, b = b, a
        parent[b] = a
        size[a] += size[b]

    first = {}
    actions = set()
    for h, u in units.items():
        require(pin(h) and u["ids"], "empty member")
        for k in u["ids"]:
            require(pin(k) and k not in actions, "repeated action")
            actions.add(k)
        for source, names in ((u, ("local_family", "screen_family")),
                              (features[h], ("normalized", "qualified", "structural"))):
            for name in names:
                require(isinstance(source, dict) and pin(source.get(name)), "missing family input")
                join(h, first.setdefault((name, source[name]), h))
    for x, y in provenance:
        require(x in units and y in units, "missing provenance member")
        join(x, y)
    grouped = defaultdict(list)
    for h in units:
        grouped[find(h)].append(h)
    result = {}
    for members in grouped.values():
        group = digest(sorted(members))
        for h in members:
            result[h] = group
    guard()
    return result


def verify_closed(coverage, components, ledger, guard):
    """Allow the custodian to merge components, never to split one."""
    guard()
    require(components.keys() == coverage["units"].keys() and
            ledger["snapshot"] == coverage["selection"], "wrong coverage")
    owners, seen = {}, set()
    for h, u in coverage["units"].items():
        group = components[h]
        require(pin(group) and u["ids"], "invalid component")
        for k in u["ids"]:
            require(k in ledger["decisions"] and k not in seen, "action coverage")
            seen.add(k)
            d = ledger["decisions"][k]
            closed = d["closed_family"]
            require(pin(closed) and d["checks"]["blind"]["family"] == closed and
                    owners.setdefault(group, closed) == closed, "split linked declarations")
    require(seen == ledger["decisions"].keys(), "incomplete ledger")
    guard()
    return len(set(owners.values()))


def ingest_closed(rows, ledger, coverage, *, review, review_pin, **custody):
    """Bind the reviewed family inputs to the frozen request and signed return.

    The caller authenticates the local review independently. Lack of a
    complete mapping or disagreement with the custodian blocks adoption.
    """
    from .formalmath_custody import ingest

    guard = custody["guard"]
    guard()
    require(digest(review) == review_pin and
            review["coverage"] == digest(coverage) == custody["coverage_pin"] and
            review["ledger"] == digest(ledger) == custody["ledger_pin"] and
            pin(review["evidence"]) and review["holds"] == [], "family review")
    components = closure(coverage, review["features"], review["provenance"], guard)
    out = ingest(rows, ledger, coverage, **custody)
    verify_closed(coverage, components, out, guard)
    out["recipe"] = digest([out["recipe"], review_pin, components])
    return out
