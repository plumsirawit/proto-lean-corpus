"""Reconstruct candidate-only screening bytes from locally verified batches."""

from hashlib import sha256

from ..common import canonical, digest
from .formalmath_admission import pin, require
from .formalmath_custody import index_request

SCALARS = {"surface", "structural", "name_hash", "source_review", "environment"}
LISTS = {"windows", "subtrees", "dependencies", "origins"}


def project_batches(batches, *, selection, guard):
    """Each batch is (pinned stage, crosswalk, original uncompressed checksum).

    The caller verifies payload hashes, source evidence and complete family
    membership before projection. Neither the crosswalk nor the unit map is
    part of the outbound stream. Preserve the original per-member bindings.
    """
    guard()
    require(pin(selection), "selection")
    lines, units, stages, families, actions = {}, {}, set(), set(), set()
    for stage, cross, checksum in batches:
        guard()
        require(pin(stage) and stage not in stages and cross and pin(checksum), "batch")
        stages.add(stage)
        current = set()
        stream = sha256()
        for h, item in sorted(cross.items()):
            family = item["family"]
            require(pin(h) and item["handle"] == h and h not in units and
                    item["role"] == "proof_supervision" and item["staging"] == stage
                    and pin(family) and family not in families, "changed or split unit")
            current.add(family)
            x = item["candidate"]
            require(set(x) == SCALARS | LISTS and all(pin(x[k]) for k in SCALARS)
                    and x["environment"] == item["environment"]
                    and all(type(x[k]) is list and all(map(pin, x[k])) for k in LISTS)
                    and len(x["origins"]) == 2, "candidate projection")
            ids = item["ids"]
            require(type(ids) is list and ids and all(map(pin, ids))
                    and len(ids) == len(set(ids)) and actions.isdisjoint(ids), "action coverage")
            actions.update(ids)
            binding = digest(item)
            units[h] = dict(request=binding, screen_family=family, local_family=family, ids=ids[:])
            row = dict(handle=h, family=family, role=item["role"], binding=binding, **x)
            lines[h] = (canonical(row) + "\n").encode()
            stream.update(lines[h])
        require(stream.hexdigest() == checksum, "original request drift")
        families.update(current)
    require(units, "empty stream")
    stage = digest(["formalmath-screen-union-v1", selection, sorted(stages)])
    data = b"".join(lines[h] for h in sorted(lines))
    guard()
    return data, stage, units


def bind_local(units, stage, ledger, *, manifest_pin):
    """Bind local coverage after sealing the manifest. No custodian decision."""
    coverage = dict(request=manifest_pin, selection=ledger["snapshot"], staging=stage,
                    units=units, uses=[])
    index_request(coverage, ledger)
    return coverage
