"""Check both v2 reader shapes with synthetic records only."""
from types import SimpleNamespace
import unittest

from lean_corpus.track_e.formalmath_audit import CheckedReader


class AuditReadback(unittest.TestCase):
    def setUp(self):
        self.audit = dict(status="pending", coverage=0, receipt=None)
        self.report = self.audit.copy()
        self.reader = CheckedReader(SimpleNamespace(
            SCHEMA_V2="v2",
            verify_receipt=lambda *_: dict(schema="v2", audit=self.audit, rows=dict(count=1),
                                           production_evidence=dict(evidence_digest="a"*64)),
            load_batch=lambda *_: dict(loaded=True, count=1, rows=["one"],
                                       audit_coverage=self.report)))

    def test_pending_is_derived(self):
        for report in [self.audit.copy(), dict(self.audit, pending_rows=1)]:
            self.report = report
            result = self.reader.load_batch({}, b"", "")
            self.assertEqual(result["audit_coverage"], self.audit)
            self.assertEqual(result["pending_audit"], 1)
            self.assertEqual(self.report, report)

    def test_wrong_pending_or_invalid_metadata(self):
        for extra in (dict(pending_rows=0), dict(pending_rows=True), dict(pending_rows=None),
                      dict(coverage=False), dict(other=1), dict(status="confirmed")):
            self.report = dict(self.audit, **extra)
            with self.assertRaises(ValueError):
                self.reader.load_batch({}, b"", "")
