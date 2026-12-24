"""Invented five-row denominator and independent audit receipts."""
import unittest

from lean_corpus.track_e.formalmath_audit import pending_rows


class AuditDenominator(unittest.TestCase):
    def check(self, state, n, receipt):
        return pending_rows(dict(status=state, coverage=n, receipt=receipt), 5, "a"*64)

    def test_status_matches_count(self):
        for n, expected in ((0, "pending"), (1, "in_progress"), (5, "confirmed")):
            for status in ("pending", "in_progress", "confirmed", "discrepancies"):
                with self.subTest(n=n, status=status):
                    receipt = "b"*64 if n else None
                    if expected == status:
                        self.assertEqual(self.check(status, n, receipt), 5-n)
                    else:
                        with self.assertRaises(ValueError):
                            self.check(status, n, receipt)

    def test_counts_and_pins(self):
        for n in (False, True, -1, 6, 1.0):
            with self.assertRaises(ValueError):
                self.check("in_progress", n, "b"*64)
        for receipt in ("a"*64, None, "invalid"):
            with self.assertRaises(ValueError):
                self.check("confirmed", 5, receipt)
        with self.assertRaises(ValueError):
            self.check("pending", 0, "b"*64)
