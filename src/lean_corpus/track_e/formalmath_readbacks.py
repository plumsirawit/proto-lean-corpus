"""Cross-check independently authenticated private reloads on one frozen graph.

The caller supplies the graph pins, current signed-reader results, exact
modules and STOP guards. No signing, modification or eligibility decision.
"""
from collections import Counter

from .formalmath_admission import digest, pin, require


def check_readbacks(graphs, expected, reloads, *, guard):
    """Reject cross-cohort dependencies, partial families and reused occurrences."""
    guard()
    require(len(graphs) >= 2 and graphs.keys() == expected.keys() == reloads.keys(),
            "incomplete cohort coverage")
    base = next(iter(graphs.values()))
    groups, edges = base["groups"], base["links"]
    universe = set(groups.values())
    require(all(map(pin, groups)) and all(map(pin, universe))
            and all(x in universe and y in universe and x != y for x, y in edges),
            "invalid graph")
    rows, origins, families, possible = set(), set(), set(), set()
    classes = Counter()
    for key, graph in graphs.items():
        guard()
        require(pin(expected[key]) and digest(graph) == expected[key]
                and graph["groups"] == groups and graph["links"] == edges
                and graph["depth"].keys() <= groups.keys(), "graph drift")
        eligible = {groups[h] for h in groups.keys() - graph["depth"].keys()}
        require(possible.isdisjoint(eligible)
                and all(groups[h] not in eligible for h in graph["depth"])
                and all(y not in eligible or x in eligible for x, y in edges),
                "unsafe partition")
        possible.update(eligible)
        reader, evidence = reloads[key]
        accepted = set(reader["families"])
        require(reader["loaded"] is True and accepted and accepted <= eligible
                and all(v == "continue" for v in reader["families"].values())
                and all(y not in accepted or x in accepted for x, y in edges),
                "restricted family")
        require(len(reader["rows"]) == len(evidence) == reader["count"] > 0, "row count")
        found, local, occurrences = set(), Counter(), 0
        for i, (row, item) in enumerate(zip(reader["rows"], evidence, strict=True)):
            if i % 256 == 0:
                guard()
            require(pin(row) and row == item["pair_id"] and row not in rows, "row identity")
            rows.add(row)
            found.add(item["family"])
            local[item["class"]] += 1
            require(item["origins"], "missing origins")
            for origin in item["origins"]:
                ident = origin["occurrence"]
                require(pin(ident) and ident not in origins, "occurrence identity")
                origins.add(ident)
                occurrences += 1
        require(found == accepted and local == Counter(reader["classes"])
                and occurrences == reader["occurrences"], "readback totals")
        families.update(found)
        classes.update(local)
    guard()
    require(all(digest(graphs[k]) == v for k, v in expected.items()), "changed graph")
    return dict(rows=len(rows), occurrences=len(origins), families=len(families),
                classes=dict(classes))
