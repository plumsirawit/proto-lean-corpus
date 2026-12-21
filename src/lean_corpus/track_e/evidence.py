"""Reconcile already hash-verified offline crosswalks with the original offers.

No source execution, protected comparisons or authority to admit records.
"""

from ..common import digest, identity
from . import projection, sidecar
from .fixture import sha
from .logic import AXIOMS, require


def receipt_hash(item):
    ev, row = item["evidence"], item["row"]
    return digest(
        dict(
            example_id=item["example_id"],
            handle=ev["handle"],
            binding=digest(ev),
            row=digest(row),
            syntax=row["syntax"],
            source=item["source_id"],
            role=ev["role"],
            checks=row["local_receipt"]["evidence"],
            compiled=row["compiled_keys"],
            dependencies=ev["dependencies"],
            uses=[],
        )
    )


def reconcile(cohort, records, *, batch, staging, commitment):
    """Require exact membership, including every context-only disposition."""
    require(
        cohort["batch"] == batch
        and cohort["staging"] == staging
        and cohort["projection"] == commitment
        and cohort["uses"] == [],
        "wrong crosswalk",
    )
    remaining = {r["handle"]: r for r in records}
    require(remaining and len(remaining) == len(records), "duplicate or empty offer")
    for context in cohort["context_only"]:
        original = remaining.pop(context["handle"], None)
        require(
            original
            and context["role"] == projection.CONTEXT
            and all(original[k] == context[k] for k in ("binding", "family", "role")),
            "context mismatch",
        )
    examples = set()
    types = set()
    for item in cohort["strict"]:
        ev, row = item["evidence"], item["row"]
        original = remaining.pop(ev["handle"], None)
        require(
            original
            and row["role"] == "strict"
            and ev["role"] == projection.STRICT
            and ev["staging"] == staging
            and ev["parent"] == row["parent"]
            and ev["software"] == digest(cohort["software"]),
            "scope mismatch",
        )
        x, keys = row["local_receipt"], row["compiled_keys"]
        source = cohort["source_reviews"][row["parent"]]
        file = source["files"][x["path"]]
        grant = source["license"]
        require(
            x["revision"] == source["revision"]
            and ev["environment"] == x["environment"] == digest(source["environment"])
            and ev["context"] == x["prefix"]
            and sha(cohort["licenses"][grant]) == grant
            and ev["rights"]
            == digest([grant, file, source["permission"], source["teacher"]])
            and x["path"] in cohort["modules"]
            and item["source_id"]
            == identity(
                "source",
                dict(
                    origin=source["origin"],
                    revision=source["revision"],
                    module=x["path"],
                    grant=grant,
                    review=file,
                    modification=source["modification"],
                    teacher=source["teacher"],
                    permission=source["permission"],
                ),
            ),
            "source mismatch",
        )
        require(
            all(v["uses"] == [] for v in (x, keys, file, row, row["syntax"]))
            and x["stable"]
            and x["paired"]
            and x["compiled"]
            and set(x["axioms"]) <= set(AXIOMS)
            and x["key"] == keys["key"] == row["syntax"]["key"]
            and x["normalized"] == keys["local"]
            and digest(item["type"]) == keys["tagged"] == original["structural"]
            and item["example_id"] not in examples
            and receipt_hash(item) == item["receipt_sha256"],
            "receipt mismatch",
        )
        member = {k: ev[k] for k in ("handle", "family", "role", "type_key")}
        member["binding"] = digest(ev)
        feature = {
            k: original[k] for k in ("handle", "structural", "windows", "subtrees")
        }
        feature["statement"] = original["surface"]
        require(
            sidecar.digest_record(
                row, member, feature, dict(key=x["key"], evidence=ev), source
            )
            == original,
            "digest record mismatch",
        )
        types.add(keys["tagged"])
        examples.add(item["example_id"])
    require(not remaining, "missing evidence")
    return dict(
        strict=len(examples),
        types=len(types),
        context_only=len(cohort["context_only"]),
        uses=[],
    )
