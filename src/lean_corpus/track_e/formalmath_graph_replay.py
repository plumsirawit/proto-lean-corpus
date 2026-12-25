"""Diagnostic replay of a frozen inventory. No intermediate state is usable."""

from collections import defaultdict
from time import monotonic, process_time

from .formalmath_hold_index import HoldIndex
from .formalmath_partitions import independent_members


def replay(cohort, links, unavailable, order, shard, *, guard):
    """Reveal each link only after both families arrive.

    A prefix simulates premature publication. Compare incremental propagation
    with a fresh partition at each boundary and return the exposed losses.
    Scientific assignments and unavailable families stay fixed across runs.
    """
    guard()
    rank = {label: i for i, label in enumerate(order)}
    if (len(rank) != len(order) or set(rank) != set(cohort.values())
            or None in rank or not unavailable <= cohort.keys()
            or type(shard) is not int or shard <= 0):
        raise ValueError("invalid replay")
    batches, events = defaultdict(set), defaultdict(list)
    for family, label in cohort.items():
        batches[label].add(family)
        if family in unavailable:
            events[label].append(("hold", family, None))
    seen = set()
    for parent, child in links:
        if (parent not in cohort or child not in cohort or parent == child
                or (parent, child) in seen):
            raise ValueError("invalid link")
        seen.add((parent, child))
        a, b = cohort[parent], cohort[child]
        arrival = max((a, b), key=rank.get)
        events[arrival].append(("edge", parent, child))
        if a != b:
            events[arrival].append(("hold", child, None))

    index = HoldIndex(cohort)
    visible, previous, revoked = set(), set(), set()
    history, edges = [], []
    for label in order:
        guard()
        visible.update(batches[label])
        batch = events[label]
        edges.extend((p, q) for kind, p, q in batch if kind == "edge")
        wall, cpu = monotonic(), process_time()
        for start in range(0, len(batch), shard):
            index.extend(batch[start:start + shard], guard=guard)
        incremental = monotonic() - wall, process_time() - cpu
        wall, cpu = monotonic(), process_time()
        owners = {key: batches[key] - unavailable for key in order[:rank[label] + 1]}
        oracle = independent_members({f: f for f in visible}, edges, owners, guard=guard)
        free = set().union(*oracle.values())
        rebuild = monotonic() - wall, process_time() - cpu
        if index.held != visible - free or revoked & free:
            raise ValueError("inconsistent prefix")
        lost = previous - free
        revoked.update(lost)
        history.append((label, lost, incremental, rebuild))
        previous = free
    guard()
    return index, history
