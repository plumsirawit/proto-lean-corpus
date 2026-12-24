"""Project only verified whole outer actions from one committed single-goal chain.

The caller authenticates the outer parser selection and native replay first.
This module neither infers branch commitment nor decides screening.
"""
from .formalmath_admission import digest, pin, require, wire


def outer_chain(binding, keys, rows, decisions, verification):
    steps = binding["steps"]
    require(steps and [s["pair_id"] for s in steps] == keys and
            len(keys) == len(set(keys)) and pin(verification), "ordered chain")
    start, stop = binding["by_span"]
    require(binding["parent"][2] < start < stop == binding["parent"][3], "outer sequence")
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
        require(len(step["ids_before"]) == len(step["before"]) == 1
                and step["before"] == row["goals"], "ordered pre-state")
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
                           evidence=digest([verification, key, step, label, following]))
        previous = hi
    return result
