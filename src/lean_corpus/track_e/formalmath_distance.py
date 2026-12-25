"""Private stratification inside the audit worker, before the sample is frozen.

Compute the smallest gap to a protected similarity threshold. No selected
examples, reference signals or strata may leave custody. This is separate
from the primary decisions and the exhaustive post-draw comparison.
"""
from collections import Counter, defaultdict
from hashlib import sha256

from .formalmath_admission import digest, pin, require
from .formalmath_audit_compare import _reference, _seal
from .formalmath_reference_audit import CHANNELS, GROUPS, TYPES


def _bucket(channel, shared, left, right):
    """Exact integer thresholds with 1, 5 and 15 percentage point bands."""
    require(channel in ("surface", "type") and 0 < shared <= min(left, right), "intersection")
    union = left + right - shared
    checks = ((70, union), (90, min(left, right))) if channel == "surface" else (
        (75, left), (75, union))
    for gap in (0, 1, 5, 15):
        if any(100 * shared >= (threshold - gap) * denominator
               for threshold, denominator in checks):
            return gap
    return 100


def distances(candidates, expected, lines, *, channel, key, count, file_pin, guard):
    """Return each member's closest band, with 101 denoting no shared feature."""
    guard()
    require(channel in ("surface", "type") and candidates and candidates.keys() == expected.keys()
            and type(key) is bytes and len(key) == 32 and type(count) is int and count > 0
            and pin(file_pin), "distance scope")
    index = defaultdict(list)
    sizes, closest = {}, {}
    parts = "windows" if channel == "surface" else "subtrees"
    for i, (h, item) in enumerate(candidates.items()):
        if i % 128 == 0:
            guard()
        features = item[parts]
        require(pin(h) and type(features) is list and len(features) == len(set(features)),
                "distance candidate")
        sizes[h] = len(features)
        closest[h] = 101
        for term in features:
            index[_seal(key, term)].append(h)
    stream = sha256()
    seen = 0
    for raw in lines:
        if seen % 64 == 0:
            guard()
        require(seen < count and type(raw) is bytes and 0 < len(raw) <= 16 * 1024**2,
                "distance frame")
        stream.update(raw)
        _, _, features = _reference(raw, channel)
        seen += 1
        common = Counter()
        for term in features:
            common.update(index.get(term, ()))
        for h, shared in common.items():
            closest[h] = min(closest[h], _bucket(channel, shared, sizes[h], len(features)))
    require(seen == count and stream.hexdigest() == file_pin, "distance coverage")
    require(all((gap == 0) is expected[h][2] for h, gap in closest.items()),
            "distance threshold disagreement")
    guard()
    return closest


def complete_graph(plan, candidates, outcomes, reference, *, plan_pin, reference_pin, key,
                   open_stream, guard):
    """Add custody-only bands to a locally authenticated, complete producer roster."""
    guard()
    require(pin(plan_pin) and digest(plan) == plan_pin and digest(reference) == reference_pin
            and candidates.keys() == plan["members"].keys()
            and outcomes.keys() == reference.keys() == CHANNELS.keys(), "strata scope")
    members = plan["members"]
    held, controls, suspicious = set(plan["held"]), set(), set()
    bands = {h: set() for h in members}
    for name, count in {**GROUPS, **TYPES}.items():
        binding = reference[name]
        require(binding["rows"] == count, "distance population")
        with open_stream(name) as lines:
            gaps = distances(candidates, outcomes[name], lines, channel=CHANNELS[name], key=key,
                             count=count, file_pin=binding["sha256"], guard=guard)
        for h, gap in gaps.items():
            bands[h].add(digest(["similarity-gap-pp-v1", name, gap]))
    families, seen = {}, set()
    for g, item in plan["families"].items():
        handles = item["members"]
        require(g == digest(handles) and handles and handles == sorted(set(handles))
                and seen.isdisjoint(handles) and set(item["strata"]) ==
                {"source", "topic", "derivation", "length"}, "strata partition")
        seen.update(handles)
        for h in handles:
            member = members[h]
            require(member["family"] == g and member["ready"] is (g not in held),
                    "inconsistent hold")
            if member["control"]:
                controls.add(g)
            if member["suspicious"]:
                suspicious.add(g)
        labels = sorted({b for h in handles for b in bands[h]})
        families[g] = dict(members=handles, strata=dict(item["strata"], distance=labels))
    require(seen == members.keys() and held <= families.keys() and
            set(plan["boundary"]) | set(plan["inherited"]) <= controls <= held,
            "uncovered hold")
    guard()
    require(digest(plan) == plan_pin and digest(reference) == reference_pin, "strata drift")
    return dict(families=families, edges=plan["edges"], complete=True,
                controls=sorted(controls), suspicious=sorted(suspicious),
                statuses={h: m["status"] for h, m in members.items()},
                preconditions={h: m["ready"] for h, m in members.items()})
