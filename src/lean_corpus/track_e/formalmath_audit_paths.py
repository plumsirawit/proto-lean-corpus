"""Reconstruct directed holds from authenticated, candidate-only features.

The caller checks external ancestry and supplies the independent family
partition from a separate reconstruction. No raw proof or goal is needed.
Nothing here can issue a decision or authorize a candidate.
"""
from collections import defaultdict

from .formalmath_admission import digest, pin, require


def trace(features, partition, seeds, *, guard):
    """Follow name dependencies in rounds, preserving the first affected depth."""
    guard()
    require(features and features.keys() == partition.keys()
            and set(seeds) <= features.keys(), "incomplete path universe")
    members, mentions, declarations = defaultdict(list), defaultdict(set), {}
    for i, (h, row) in enumerate(features.items()):
        if i % 128 == 0:
            guard()
        family = partition[h]
        name, refs = row["name_hash"], row["dependencies"]
        require(pin(h) and pin(family) and pin(name) and type(refs) is list
                and all(map(pin, refs)) and len(set(refs)) == len(refs), "dependency data")
        require(declarations.setdefault(name, family) == family, "split name")
        members[family].append(h)
        for ref in refs:
            mentions[ref].add(family)
    require(all(g == digest(sorted(group)) for g, group in members.items()), "family partition")
    # Preserve every alias. An external name has no local edge and remains
    # the responsibility of the independently validated ancestry registry.
    links = set()
    for i, (name, origin) in enumerate(declarations.items()):
        if i % 256 == 0:
            guard()
        links.update((origin, child) for child in mentions.get(name, ()) if child != origin)
    frontier = {partition[h] for h in seeds}
    distances = {}
    depth = 0
    while frontier:
        guard()
        next_layer = set()
        for i, group in enumerate(frontier):
            if i % 256 == 0:
                guard()
            distances[group] = depth
            for h in members[group]:
                next_layer.update(mentions.get(features[h]["name_hash"], ()))
        frontier = next_layer.difference(distances)
        depth += 1
    guard()
    return links, {h: distances[g] for h, g in partition.items() if g in distances}
