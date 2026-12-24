"""Run all frozen comparison channels within private custodian storage.

The caller independently validates provenance, holds, normalization, delivery
and authority, then pins the complete proposal before reserving a seed. No
claim about family disposition, semantic leakage or signing is made here.
"""
from pathlib import Path

from .formalmath_admission import pin, require
from .formalmath_audit_compare import check_channel
from .formalmath_audit_draw import draw, freeze
from .formalmath_queue import digest, seal
from .formalmath_reference_ingress import GROUPS, TYPES

CHANNELS = {**dict.fromkeys((*GROUPS, "math_surface"), "surface"),
            **dict.fromkeys((*TYPES, "math_types"), "type")}


def proposal(inputs, families, candidates, outcomes, reference, *, controls, suspicious,
             guard):
    """Bind the whole submitted population, including non-passing controls."""
    guard()
    require(reference.keys() == outcomes.keys() == CHANNELS.keys(), "channel coverage")
    for name in CHANNELS:
        entry = reference[name]
        require(set(entry) == {"rows", "sha256"} and pin(entry["sha256"])
                and type(entry["rows"]) is int and entry["rows"] > 0, "stream binding")
        if name in TYPES:
            require(entry["rows"] == TYPES[name], "structural population")
        if name in ("math_surface", "math_types"):
            require(entry["rows"] == (94072 if name == "math_surface" else 268881),
                    "math population")
        require(outcomes[name].keys() == candidates.keys(), "incomplete primary screening")
        for triple in outcomes[name].values():
            require(type(triple) is list and len(triple) == 3
                    and all(type(x) is bool for x in triple), "primary flags")
        guard()
    require(inputs["reference"] == digest(reference)
            and inputs["evidence"] == digest(candidates)
            and inputs["decisions"] == digest(outcomes), "unbound screening results")
    return freeze(inputs, families, set(candidates), controls=controls,
                  suspicious=suspicious, guard=guard)


def audit(directory, inputs, families, candidates, outcomes, reference, *, controls,
          suspicious, expected, key, open_stream, guard):
    """Recheck frozen inputs and all selected members, including overflow.

    open_stream must yield a context manager over read-only, sealed JSONL.
    This function resumes the same sample and rechecks every byte on reuse.
    Seed, individual outcomes and membership remain inside the custodian.
    """
    frozen = proposal(inputs, families, candidates, outcomes, reference,
                      controls=controls, suspicious=suspicious, guard=guard)
    selection = draw(directory, frozen, expected=expected, guard=guard)
    handles = [h for members in selection["members"].values() for h in members]
    subset = {h: candidates[h] for h in handles}
    results = {}
    for name, kind in CHANNELS.items():
        guard()
        with open_stream(name) as stream:
            results[name] = check_channel(
                selection, subset, {h: outcomes[name][h] for h in handles}, stream,
                key=key, channel=kind, file_pin=reference[name]["sha256"],
                count=reference[name]["rows"], guard=guard)
    guard()
    require(digest(proposal(inputs, families, candidates, outcomes, reference,
                            controls=controls, suspicious=suspicious, guard=guard))
            == expected, "proposal drift")
    aggregate = dict(channels=len(results), uniform=len(selection["uniform"]),
                     families=len(selection["members"]), members=len(handles),
                     comparisons=sum(item["comparisons"] for item in results.values()))
    guard()
    seal(Path(directory) / "comparisons.json",
         dict(freeze=expected, sample=digest(selection), results=results, counts=aggregate))
    guard()
    return aggregate
