"""Offline Euler graph extension. Retains the frozen native driver pins."""

import batch_v1 as baseline


def projection_graph(obj):
    root, rows = obj
    # Map projection to the unary metadata shape for DAG traversal only.
    # Domain-separate every metadata value to avoid cross-tag aliasing.
    converted = []
    for row in rows:
        if row[0] == "proj":
            baseline.need(len(row) == 4 and type(row[2]) is int and row[2] >= 0, "projection")
            name = row[1]
            baseline.need(bool(name), "anonymous")
            while name:
                baseline.need(type(name) is list and len(name) == 2, "name")
                name, part = name
                baseline.need(type(part) is str or (type(part) is int and part >= 0), "component")
            baseline.need(name == [], "name root")
            converted.append(["mdata", ["projection", row[1], row[2]], row[3]])
        elif row[0] == "mdata":
            baseline.need(len(row) == 3, "metadata")
            converted.append(["mdata", ["metadata", row[1]], row[2]])
        else:
            converted.append(row)
    return baseline.graph([root, converted])


def audit_graphs(original, replay):
    return projection_graph(original) == projection_graph(replay)
