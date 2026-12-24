"""Compare a procedure handoff to local producer bindings without executing it.

Caller verifies transport, authenticates signed manifests separately and refreshes
the local withdrawal documents before use. Matching metadata grants no authority.
"""
from hashlib import sha256
import json

from .formalmath_admission import canon, pin, require


def _unique(items):
    result = dict(items)
    require(len(result) == len(items), "duplicate JSON key")
    return result


def inventory(files, *, expected, manifest_pin, batch, returns, guard):
    """Validate the complete private package against an external file allowlist."""
    guard()
    names = set(expected)
    require(names and names.isdisjoint({"manifest.json", "inventory.json"})
            and set(files) == names | {"manifest.json", "inventory.json"}, "package membership")
    raw = files["manifest.json"]
    require(sha256(raw).hexdigest() == manifest_pin, "package pin")
    m = json.loads(raw, object_pairs_hook=_unique)
    raw = files["inventory.json"]
    require(m["schema"] == "zahedi-screen-handoff-v1" and m["authority"] == "zahedi"
            and m["scope"] == "custody-handoff-procedure-only" and m["batch"] == batch
            and m["returns_bound"] == list(returns) and m["file_count"] == len(names)
            and m["inventory_sha256"] == sha256(raw).hexdigest()
            and m["inventory_bytes"] == len(raw), "package binding")
    index = json.loads(raw, object_pairs_hook=_unique)
    require(index["schema"] == "zahedi-screen-handoff-inventory-v1"
            and index["batch"] == batch and index["issued_unix"] == m["issued_unix"],
            "inventory binding")
    for entry in index["files"]:
        name = entry["path"]
        require(name in names, "unexpected or repeated member")
        names.remove(name)
        require(len(files[name]) == entry["bytes"] > 0
                and sha256(files[name]).hexdigest() == entry["sha256"], "member drift")
    require(not names, "incomplete inventory")
    guard()
    return m["commitment_sha256"]


def match_commitment(raw, *, commitment_pin, revision, status, signed, now):
    """Compare one private handoff record to its exact status and signed return."""
    require(sha256(raw).hexdigest() == commitment_pin, "commitment pin")
    doc = json.loads(status, object_pairs_hook=_unique)
    actual = json.loads(raw, object_pairs_hook=_unique)
    common = ("request", "staging", "epoch", "policy")
    require(all(pin(doc[k]) and doc[k] == signed[k] for k in common)
            and type(now) is int and doc["issued"] <= signed["issued"] <= now
            < signed["expires"] <= doc["expires"], "return scope or lifetime")
    expected = {k: doc[k] for k in (*common, "issued", "expires", "generation")}
    expected.update(rev=revision, withdrawals_sha256=sha256(status).hexdigest())
    require(canon(expected) == canon(actual), "producer binding mismatch")
