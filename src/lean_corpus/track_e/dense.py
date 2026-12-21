"""Objective-specific original declaration view, subject to the consumer subset."""

from ..common import digest, identity
from . import fixture, library
from .logic import require

USE = "source_lm"
RENDER = "original-outer-declaration-v1"


def project(examples, audits, receipts):
    """Keep variants for the private subset join. Dedupe after the join on zahedi."""
    by_id = {x["example_id"]: x for x in audits}
    evidence = {x["example_id"]: x for x in receipts}
    require(
        len(examples) == len(by_id) == len(audits) == len(evidence) == len(receipts)
        and set(by_id) == set(evidence) == {x["example_id"] for x in examples},
        "parent bijection",
    )
    rows = []
    checks = []
    mapping = []
    for parent in examples:
        old = parent["example_id"]
        audit = by_id[old]
        proof = evidence[old]
        require(
            parent["kind"] == "proof"
            and parent["target_lean"]
            and audit["result"] == "valid"
            and audit["teacher"] == "none"
            and audit["receipt_sha256"] == digest(proof),
            "unverified parent",
        )
        declaration = parent["input_lean"] + parent["target_lean"]
        require(
            fixture.sha(declaration) == audit["original_sha256"]
            and not library.UNSAFE.search(declaration),
            "unsafe or changed declaration",
        )
        view = {
            k: parent[k]
            for k in ("family_id", "environment_id", "problem_id", "proof_id")
        }
        view.update(kind="source", input_lean=declaration, target_lean=None)
        eid = identity(
            "example",
            dict(
                **view, context_sha256=audit["context_sha256"], render_policy_id=RENDER
            ),
        )
        record = dict(
            example_id=eid,
            original=old,
            original_receipt=digest(proof),
            handle=proof["handle"],
            declaration=fixture.sha(declaration),
            uses=[],
        )
        mapping.append(record)
        rows.append(dict(example_id=eid, **view))
        checks.append(
            dict(
                audit,
                example_id=eid,
                permitted_use=USE,
                rendered_sha256=digest([declaration, None]),
                receipt_sha256=digest(record),
            )
        )
    return rows, checks, mapping
