"""Validate the historical signed-to-global family map on an entire frozen cohort."""


def global_view(graph, reader, evidence, *, guard):
    """Translate family labels for comparison only. Preserve the original reader."""
    guard()
    signed = graph["signedfamily"]
    groups, frames, cohort = (graph[k] for k in ("groups", "frames", "cohort"))
    if (not signed or groups.keys() != frames.keys() or groups.keys() != cohort.keys()
            or signed.keys() != {h for h, c in cohort.items() if c == "historical"}):
        raise ValueError("incomplete historical inventory")
    forward, inverse, members = {}, {}, {}
    for i, (handle, family) in enumerate(signed.items()):
        if i % 256 == 0:
            guard()
        global_id = groups[handle]
        if (forward.setdefault(family, global_id) != global_id
                or inverse.setdefault(global_id, family) != family):
            raise ValueError("family map is not bijective")
        if not frames[handle]:
            raise ValueError("empty historical frame")
        for key in frames[handle]:
            if key in members:
                raise ValueError("duplicate historical identity")
            members[key] = family
    for handle in groups.keys() - signed.keys():
        if groups[handle] in inverse or not members.keys().isdisjoint(frames[handle]):
            raise ValueError("overlapping cohort")
    allowed = reader["families"]
    if (not allowed or not allowed.keys() <= forward.keys()
            or any(v != "continue" for v in allowed.values())):
        raise ValueError("unknown or held family")
    expected = sorted(k for k, f in members.items() if f in allowed)
    if not reader["loaded"] or reader["rows"] != expected or reader["count"] != len(expected):
        raise ValueError("partial family or changed order")
    mapped = []
    for key, item in zip(expected, evidence, strict=True):
        if item["pair_id"] != key or item["family"] != members[key]:
            raise ValueError("identity or family mismatch")
        mapped.append(dict(item, family=forward[item["family"]]))
    guard()
    return dict(reader, families={forward[f]: v for f, v in allowed.items()}), mapped
