"""Validate the v2 audit denominator in addition to the pinned peer checks."""
from .formalmath_admission import pin, require


def pending_rows(audit, count, production_pin):
    """A partial audit is progress. Only a complete audit confirms the snapshot."""
    require(type(count) is int and count > 0 and pin(production_pin), "audit denominator")
    require(isinstance(audit, dict) and set(audit) == {"coverage", "status", "receipt"},
            "audit fields")
    n = audit["coverage"]
    require(type(n) is int and 0 <= n <= count, "distinct audit coverage")
    expected = "confirmed" if n == count else "in_progress" if n else "pending"
    require(audit["status"] == expected, "inconsistent audit status")
    receipt = audit["receipt"]
    require((pin(receipt) and receipt != production_pin) if n else receipt is None,
            "independent audit receipt")
    return count - n


class CheckedReader:
    """Wrap an independently pinned reader without modifying its implementation."""

    def __init__(self, peer):
        self.peer = peer

    def __getattr__(self, name):
        return getattr(self.peer, name)

    def load_batch(self, files, raw, receipt_pin):
        receipt = self.peer.verify_receipt(raw, receipt_pin)
        require(receipt["schema"] == self.peer.SCHEMA_V2, "expected v2")
        pending = pending_rows(receipt["audit"], receipt["rows"]["count"],
                               receipt["production_evidence"]["evidence_digest"])
        result = self.peer.load_batch(files, raw, receipt_pin)
        require(result.get("audit_coverage") == receipt["audit"], "audit readback")
        if result.get("loaded") is True:
            require(result["count"] == len(result["rows"]) == len(set(result["rows"]))
                    == receipt["rows"]["count"], "distinct reload denominator")
        return dict(result, pending_audit=pending)
