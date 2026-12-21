"""Synthetic contract tests for future whole-batch exclusion receipts.

No protected input, matcher, authority, key or production admission path.
"""

from datetime import datetime, timezone
import re

from ..common import digest

SCHEMA = "track-e/synthetic-exclusion-v1"
CHANNELS = ("direct", "variants", "dependencies", "descendants", "rendered")
POPULATIONS = (
    "mathlib-4680",
    "minif2f-test",
    "track-c-501",
    "track-d-516",
    "putnambench",
    "other-closed",
)
FIELDS = (
    "source",
    "environment",
    "prefix",
    "declaration",
    "proofs",
    "dependencies",
    "renderer",
    "rights",
)
HASH = re.compile("[0-9a-f]{64}")


def check(ok):
    if not ok:
        raise ValueError("unresolved synthetic clearance")


def commitment(families, *, policy, split, use):
    """Commit to whole immutable family groups, including all derivations."""
    check(
        families
        and all(type(x) is str and HASH.fullmatch(x) for x in (policy, split, use))
    )
    seen = set()
    committed = []
    for family, records in sorted(families.items()):
        check(HASH.fullmatch(family) and records)
        for node in records:
            check(
                set(node) == set(FIELDS)
                and all(HASH.fullmatch(v) for v in node.values())
            )
            check(node["declaration"] not in seen)
            seen.add(node["declaration"])
        committed.append((family, sorted(map(digest, records))))
    return digest(
        dict(schema=SCHEMA, families=committed, policy=policy, split=split, use=use)
    )


def verify_fixture(receipt, *, request, pinned_receipt, authority, withdrawals, now):
    """Pins must come from outside a batch. This only validates a test fixture."""
    check(
        set(receipt)
        == {
            "schema",
            "scope",
            "request",
            "authority",
            "decision",
            "channels",
            "populations",
            "valid_from",
            "valid_until",
        }
    )
    check(receipt["schema"] == SCHEMA and receipt["scope"] == "fixture_only")
    check(
        digest(receipt) == pinned_receipt
        and receipt["request"] == request
        and receipt["authority"] == authority
        and receipt["decision"] == "pass"
    )
    check(
        receipt["channels"] == list(CHANNELS)
        and receipt["populations"] == list(POPULATIONS)
    )
    check(
        type(withdrawals) is set
        and all(
            HASH.fullmatch(h) and h not in withdrawals
            for h in [authority, pinned_receipt, request]
        )
    )
    start, end = (
        datetime.fromisoformat(receipt[k]) for k in ("valid_from", "valid_until")
    )
    check(
        all(t.tzinfo == timezone.utc for t in [start, end, now]) and start <= now < end
    )
    return {"status": "fixture_only", "uses": []}
