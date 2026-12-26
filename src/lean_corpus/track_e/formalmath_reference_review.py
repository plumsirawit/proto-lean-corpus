"""Recompute lexical reference holds on one frozen, authenticated inventory.

The caller supplies complete family closure, live reviewed evidence and all
independent holds. Results are private review sets, never training grants.
No change to earlier readers, signed decisions or withdrawal enforcement.
"""
from collections import defaultdict, deque

from .formalmath_admission import digest, pin, require


def occurrence(provenance, path, rule, start, end):
    """Bind one scanner hit to a provenance_key, file, rule and byte interval.

    Compute provenance_key with the current revision, whole-file digest,
    notices, licence, policy and dependencies. Use original byte offsets.
    """
    require(pin(provenance) and isinstance(path, str) and path
            and isinstance(rule, str) and rule and type(start) is int
            and type(end) is int and 0 <= start < end, "bad occurrence")
    return digest(["reference-hit/1", provenance, path, rule, start, end])


def compare(groups, hits, edges, *, benign, independent, guard):
    """Return held members before, after each correction, and after both.

    groups maps member -> closed family. hits covers every member, including
    explicit empty sets. benign contains authenticated occurrence IDs only.
    edges are (parent, dependent, kind) in the same reviewed snapshot. Only
    'ordinary' means reviewed unrelated library use for this lexical check.
    Unknown links propagate. Copies must already share a family. Independent
    restrictions propagate even on ordinary links, conservatively, in all
    four comparisons. Never infer a benign decision from syntax or a label.
    """
    guard()
    require(groups and groups.keys() == hits.keys() and all(map(pin, groups.values())),
            "incomplete family coverage")
    independent, benign = set(independent), set(benign)
    require(independent <= groups.keys() and all(map(pin, benign)), "unknown hold")
    original, remaining = set(), set()
    for i, (member, signals) in enumerate(hits.items()):
        if i % 1024 == 0:
            guard()
        require(isinstance(signals, (set, frozenset)) and all(map(pin, signals)),
                "bad signal set")
        if signals:
            original.add(groups[member])
            if signals - benign:
                remaining.add(groups[member])

    all_links, material = defaultdict(set), defaultdict(set)
    for i, (parent, child, kind) in enumerate(edges):
        if i % 1024 == 0:
            guard()
        require(parent in groups and child in groups, "unknown member")
        source, target = groups[parent], groups[child]
        require(kind != "copy" or source == target, "unclosed copy")
        all_links[source].add(target)
        if kind != "ordinary":
            material[source].add(target)

    def propagate(seeds, graph):
        held = set(seeds)
        queue = deque(held)
        count = 0
        while queue:
            if count % 1024 == 0:
                guard()
            count += 1
            for child in graph.get(queue.popleft(), ()):
                if child not in held:
                    held.add(child)
                    queue.append(child)
        return held

    fixed = propagate({groups[m] for m in independent}, all_links)

    def members(seeds, graph):
        held = fixed | propagate(seeds, graph)
        return {m for m, family in groups.items() if family in held}

    result = dict(baseline=members(original, all_links),
                  source_only=members(remaining, all_links),
                  propagation_only=members(original, material),
                  combined=members(remaining, material))
    guard()
    return result
