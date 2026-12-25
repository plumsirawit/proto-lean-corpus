"""Verify v2 reader reports against independently authenticated commitments."""

import json

from .formalmath_admission import digest, frame, pin
from .formalmath_reduction import require


def check_completion(raw, report_pin, *, epoch, receipt, manifest, count):
    """Verify the exact disk frame and the canonical object commitment."""
    require(type(raw) is bytes and 0 < len(raw) <= 65536, "report size")
    require(all(map(pin, (report_pin, epoch, receipt, manifest))), "missing commitment")
    require(type(count) is int and count > 0, "invalid expected count")
    report = json.loads(raw)
    require(type(report) is dict and frame(report) == raw, "noncanonical report frame")
    require(digest(report) == report_pin, "report commitment")
    require(report.get("withdrawal_epoch") == epoch and report.get("receipt") == receipt
            and report.get("exported_manifest") == manifest, "stale report")
    require(type(report.get("admitted")) is int and report["admitted"] == count,
            "admitted count")
    return report
