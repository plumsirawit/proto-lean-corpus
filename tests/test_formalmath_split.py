"""Synthetic private split and restart tests using disposable screening signatures."""

from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from lean_corpus.track_e import formalmath_split as split
from lean_corpus.track_e.formalmath_admission import digest, reconcile


class Split(TestCase):
    def setUp(self):
        from test_formalmath_withdrawals import WithdrawalReview
        f = WithdrawalReview()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.rows, self.joined = f.t.rows, f.join()
        self.joined["reader_contract"] = "0.2-draft"
        self.review = dict(scope="private-train-only", ledger=digest(self.joined),
                           epoch=self.joined["withdrawal_epoch"], evidence=digest("synthetic"),
                           material_findings=0, held_families=[])
        self.d = next(iter(self.joined["decisions"].values()))

    def inputs(self):
        return self.rows, self.joined, self.review, digest(self.review)

    def count(self):
        self.review["ledger"] = digest(self.joined)
        successor = split.assign(*self.inputs(), lambda: None, now=30)
        return len(reconcile(self.rows, successor, digest(successor), lambda: None)[2])

    def test_family_holds(self):
        original = deepcopy(self.joined)
        self.assertEqual(self.count(), 2)
        self.assertEqual(self.joined, original)
        self.review["held_families"] = [self.d["closed_family"]]
        self.assertEqual(self.count(), 0)
        self.review["held_families"] = []
        self.d["checks"]["withdrawal"]["status"] = "awaiting_evidence"
        self.assertEqual(self.count(), 0)

    def test_dev_label(self):
        for entry in self.d["chronology"] + self.d["origins"]:
            entry["target_family_match"] = "dev"
        self.assertEqual(self.count(), 0)

    def test_individual_hold(self):
        self.d["checks"]["formal_surface"]["status"] = "awaiting_evidence"
        self.assertEqual(self.count(), 1)

    def test_bad_review_or_expired(self):
        for change in (dict(material_findings=-1), dict(material_findings=False),
                       dict(material_findings=1), dict(ledger=digest("stale")),
                       dict(held_families=[digest("unknown")])):
            bad = self.review | change
            with self.assertRaises(ValueError):
                split.assign(self.rows, self.joined, bad, digest(bad), lambda: None, now=30)
        with self.assertRaises(ValueError):
            split.assign(*self.inputs(), lambda: None, now=40)

    def test_changed_while_reloading(self):
        with TemporaryDirectory() as tmp:
            def change(*args):
                self.review["held_families"] = [self.d["closed_family"]]
                return dict(admitted=2, receipt=digest("synthetic"))
            with patch.object(split, "production", side_effect=change):
                with self.assertRaisesRegex(ValueError, "review changed"):
                    split.export_current(self.inputs, tmp, None, lambda: None, clock=lambda: 30)
            self.assertFalse((Path(tmp) / "accepted.json").exists())
