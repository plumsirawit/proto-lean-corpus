"""Regression tests for the final consumer boundary, using only invented data."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

from test_formalmath_admission import Parser, a, fixture
from lean_corpus.track_e.formalmath_v2_reload import production


class ProductionBoundary(unittest.TestCase):
    def setUp(self):
        root = TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = Path(root.name)
        self.rows, self.ledger = fixture()
        self.epoch = a.digest("current")
        self.ledger.update(withdrawal_epoch=self.epoch, material_findings=0,
                           reader_contract="0.2-draft")
        self.decision = next(iter(self.ledger["decisions"].values()))
        for d in self.ledger["decisions"].values():
            d["checks"]["withdrawal"]["epoch"] = self.epoch
            d["checks"]["blind"].update(family=d["closed_family"], disposition="continue")

    def run_export(self):
        peer = SimpleNamespace(R=Parser, CONTRACT_VERSION_V2="0.2-draft")
        return production(self.rows, self.ledger, a.digest(self.ledger), self.epoch,
                          self.root, peer, lambda: None)

    def test_no_blind_evidence_no_receipt(self):
        self.decision["checks"]["blind"]["status"] = "awaiting_evidence"
        self.assertEqual(self.run_export()["admitted"], 0)
        self.assertFalse((self.root / "receipt.json").exists())

    def test_stale_withdrawal(self):
        self.decision["checks"]["withdrawal"]["epoch"] = a.digest("expired")
        with self.assertRaisesRegex(ValueError, "screening coverage"):
            self.run_export()
        self.assertFalse((self.root / "receipt.json").exists())

    def test_bound_to_family(self):
        self.decision["checks"]["blind"]["family"] = a.digest("stale family")
        with self.assertRaisesRegex(ValueError, "screening coverage"):
            self.run_export()

    def test_pending_not_overridden_by_generic_pass(self):
        self.decision["checks"]["blind"]["disposition"] = "pending"
        with self.assertRaisesRegex(ValueError, "screening coverage"):
            self.run_export()

    def test_material_stop(self):
        for invalid in (-1, 1, False, None):
            with self.subTest(value=invalid):
                self.ledger["material_findings"] = invalid
                with self.assertRaisesRegex(ValueError, "material"):
                    self.run_export()
                self.assertFalse((self.root / "complete.json").exists())
