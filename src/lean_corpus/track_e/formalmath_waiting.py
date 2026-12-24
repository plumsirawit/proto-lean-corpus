"""Reopen a sealed local queue without assigning custody or counting it again."""

from .formalmath_admission import pin, require
from .formalmath_families import closure


def extend(units, features, provenance, pending, evidence, *, guard):
    """Compare historical and waiting components before appending another batch.

    Inputs, including the waiting coverage, are authenticated locally by the
    caller. Evidence is a stream of (handle, crosswalk, source features) tuples.
    Recompute the request binding for every occurrence. A cross-queue link
    requires a joint review before any screening promotion.
    """
    from ..common import digest as binding

    guard()
    queue = pending["units"]
    require(not pending["uses"] and units.keys().isdisjoint(queue), "queue overlap")
    prior = closure({"units": units}, features, provenance, guard)
    waiting = {}
    for handle, record, observed in evidence:
        if len(waiting) % 128 == 0:
            guard()
        require(handle in queue and handle not in waiting, "unexpected waiting handle")
        expected = queue[handle]
        require(record["handle"] == handle and record["role"] == "proof_supervision"
                and binding(record) == expected["request"]
                and record["ids"] == expected["ids"]
                and record["family"] == expected["local_family"] == expected["screen_family"],
                "waiting binding")
        candidate = record["candidate"]
        require(observed["structural"] == candidate["structural"]
                and observed["qualified"] == candidate["name_hash"]
                and observed["surface"] == candidate["surface"], "waiting features")
        waiting[handle] = observed

    separate = closure(pending, waiting, [], guard)
    combined = units | queue
    all_features = features | waiting
    joint = closure({"units": combined}, all_features, provenance, guard)
    require(joint == prior | separate, "cross-queue family link")
    guard()
    return combined, all_features, joint


def check_sequence(block, rows):
    """Check flags against the pinned parser selection in exact execution order."""
    ids, flags = block["identities"], block["flags"]
    require(ids and len(ids) == len(flags) and len(set(ids)) == len(ids), "action sequence")
    for i, (key, flag) in enumerate(zip(ids, flags, strict=True)):
        require(pin(key) and type(flag) is bool and key in rows, "action flag")
        row = rows[key]
        require(row["pair_id"] == key and row["declaration"] == block["decl"]
                and type(row["step"]) is int and row["step"] == i
                and row["flagged"] is flag, "action lineage")
