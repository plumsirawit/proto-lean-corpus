"""Bind a verified transport to a pinned reference worker request.

Used only in private custody. Revalidate every staged byte with receive()
before calling. The caller separately pins the approved transport manifest,
predecessor, corrected historical counts, local seal and worker revision.
This module neither chooses an authority nor reads reference rows.
"""
from hashlib import sha256

from .formalmath_admission import pin, require
from .formalmath_reference_ingress import GROUPS, NAMES, TYPES, _line
from .formalmath_reference_normalize import _digest, _encode
from .formalmath_reference_stage import CAPS, _binding
from .formalmath_queue import digest


def envelope(plan_bytes, inventory_bytes, *, files, manifest, previous, receipt,
             expected, corrected, corrected_pin, seal_pin, synthetic, guard):
    guard()
    require(receipt == dict(binding=expected, members=len(files), activated=False)
            and digest(_binding(files, manifest, previous)) == expected, "stage mismatch")
    require(pin(seal_pin) and type(synthetic) is bool, "worker mode")
    require(corrected.keys() == TYPES.keys() and _digest(corrected) == corrected_pin,
            "historical commitment")
    for name, raw in (("plan.json", plan_bytes), ("inventory.json", inventory_bytes)):
        require(len(raw) <= CAPS[name] and files[name] == dict(bytes=len(raw),
                sha256=sha256(raw).hexdigest()), "unbound metadata")
    plan, inventory = _line(plan_bytes), _line(inventory_bytes)
    require(plan.keys() == {"schema", "streams"} and plan["schema"] == "reference-intake/1"
            and plan["streams"].keys() == inventory.keys() == set(NAMES), "stream scope")
    for name in NAMES:
        entry = plan["streams"][name]
        meta = files[name + ".jsonl"]
        output = inventory[name]
        if name in TYPES:
            require(entry.keys() == {"bytes", "sha256", "modules"}
                    and type(entry["modules"]) is int and entry["modules"] > 0,
                    "module binding")
            require(_encode(output) == _encode(corrected[name])
                    and output.keys() == {"type_records", "distinct_names",
                                          "sorted_names_sha256", "sorted_row_digests_sha256"}
                    and type(output["type_records"]) is type(output["distinct_names"]) is int
                    and output["type_records"] == output["distinct_names"] == TYPES[name]
                    and pin(output["sorted_names_sha256"])
                    and pin(output["sorted_row_digests_sha256"]), "historical type mismatch")
        else:
            require(entry.keys() == {"bytes", "sha256"}, "surface binding")
            require(output.keys() == {"groups", "ordered_groups_sha256", "diagnostic_files",
                                      "unresolved_files", "signatures"}
                    and pin(output["ordered_groups_sha256"])
                    and all(type(output[k]) is int for k in ("groups", "diagnostic_files",
                                                             "unresolved_files", "signatures"))
                    and output["groups"] == output["signatures"] == GROUPS[name]
                    and output["unresolved_files"] == 0
                    and 0 <= output["diagnostic_files"] <= output["groups"], "surface inventory")
        require(type(entry["bytes"]) is int and entry["bytes"] == meta["bytes"]
                and entry["sha256"] == meta["sha256"], "manifest and plan disagree")
    guard()
    # The plan is re-encoded for the worker. Its source bytes remain bound above.
    request = dict(synthetic=synthetic, sources=files["sources.json"]["sha256"],
                   sealing=seal_pin, plan=plan, plan_pin=sha256(_encode(plan) + b"\n").hexdigest(),
                   inventory=inventory, inventory_pin=_digest(inventory))
    data = _encode(request) + b"\n"
    require(len(data) <= 32768, "worker envelope size")
    return data
