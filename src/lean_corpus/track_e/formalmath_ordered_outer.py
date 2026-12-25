"""Project only verified whole outer actions from one committed ordered chain.

The caller authenticates the outer parser selection and native replay first.
This module neither infers branch commitment nor decides screening.
"""
from .formalmath_goal_projection import project
from .formalmath_admission import digest, pin, require, wire


def outer_chain(binding, keys, rows, decisions, verification):
    steps = binding["steps"]
    require(steps and [s["pair_id"] for s in steps] == keys and
            len(keys) == len(set(keys)) and pin(verification), "ordered chain")
    start, stop = binding["by_span"]
    require(binding["parent"][2] < start < stop == binding["parent"][3], "outer sequence")
    require(len(steps[0]['ids_before']) == 1, 'initial state')
    result = {}
    previous = start
    for i, step in enumerate(steps):
        key = keys[i]
        row, decision = rows[key], decisions[key]
        require(decision["row"] == digest(row) and wire(row)["pair_id"] == key, "pair drift")
        check = decision["checks"]["verification"]
        require(check["status"] == "passed" and check["evidence"] == verification,
                "unverified action")
        lo, hi = step["span"]
        require(previous <= lo < hi <= stop and step["span"] == row["span"]
                and row["declaration"] == binding["declaration"]
                and row["source"] == binding["source_sha256"]
                and row["declaration_span"] == binding["parent"][:2]
                and row["step"] == i and step["address"] and step["kind"], "source step")
        ids, goals = step["ids_before"], step["before"]
        require(type(ids) is list and type(goals) is list and ids
                and len(ids) == len(goals) and goals == row["goals"]
                and len(step["ids_after"]) == len(step["after"]), "ordered pre-state")
        require(not project(goals).removed and all("\n\n" not in g for g in goals),
                "lossy goal surface")
        if i + 1 < len(steps):
            successor = steps[i+1]
            require(step["ids_after"] == successor["ids_before"]
                    and step["after"] == successor["before"], "broken continuation")
            label, following = "C", keys[i+1]
        else:
            require(hi == stop and step["after"] == [] and step["ids_after"] == [],
                    "open or incomplete chain")
            label, following = "A", None
        result[key] = dict(label=label, following=following,
                           evidence=digest(["ordered-outer-v1", verification, key, step,
                                            label, following]))
        previous = hi
    return result
