"""Screening only. Group incidence examples by template as well as exact type."""

from ..common import digest
from . import fixture, incidence, internal, projection
from .logic import require


def view(original, named, obs, handle, stage, review, environment):
    """Bind the original type observation to a checked, graph-specific Lean name."""
    role = original["role"]
    require(role in ("routing", "budgets"), "unknown generator")
    key = digest(original["graph"])
    name = "incidence_" + key[:18]
    h, p = getattr(incidence, role)(tuple(original["graph"]))
    raw = (h + " := " + p).encode()
    header = h.replace("theorem incidence ", f"theorem {name} ", 1)
    renamed = header + " := " + p
    a, b = original["receipt"], named["receipt"]
    before, after = a["original"], b["original"]
    require(
        original["ok"]
        and original["admission"] is False
        and named["uses"] == []
        and (h, p) == (original["header"], original["proof"])
        and (key, role, name, header, p)
        == (named["key"], named["role"], named["name"], named["header"], named["proof"])
        and before["source"] == fixture.sha(raw.decode())
        and after["source"] == fixture.sha(renamed)
        and before["qualified"] == "incidence"
        and after["qualified"] == name
        and internal.paired(before, after)
        and internal.paired(after, b["fresh"])
        and before["proof_refs"] == after["proof_refs"] == b["fresh"]["proof_refs"],
        "incorrect replay binding",
    )
    delta = len(renamed.encode()) - len(raw)
    require(
        a["offsets"][0] == 0
        and b["offsets"] == [0, *[x + delta for x in a["offsets"][1:]]],
        "offset shift",
    )
    start, assign, end, _, stop = a["offsets"]
    local = dict(
        name="incidence",
        key=key,
        offsets=[start, stop],
        declaration=before["source"],
        body=fixture.sha(raw[end:].decode()),
        prefix=fixture.sha(""),
    )
    row = dict(
        local_receipt=local,
        syntax=dict(
            statement=[start, assign],
            proof=[end, stop],
            assignment=[assign, end],
            key=key,
        ),
    )
    typed = digest(obs["type"])
    features = projection.features(raw, row, obs, typed)
    template = digest(["incidence-v1", role])
    item = dict(
        handle=handle,
        family=digest(["exact-class", stage, typed]),
        role=projection.STRICT,
        surface=features["statement"],
        structural=typed,
        windows=features["windows"],
        subtrees=features["subtrees"],
        name_hash=digest(name),
        dependencies=sorted(
            {digest(v) for v in after["type_refs"] + after["proof_refs"]}
        ),
        origins=[template, digest([template, key])],
        source_review=review,
        environment=environment,
    )
    item["binding"] = digest(
        [stage, item, digest(original), digest(named), digest(obs)]
    )
    return item
