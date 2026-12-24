from copy import deepcopy
from types import SimpleNamespace
import unittest

from test_formalmath_admission import fixture
from lean_corpus.track_e.formalmath_admission import digest, PENDING, reconcile
from lean_corpus.track_e.formalmath_pending import prepare


class PendingRequest(unittest.TestCase):
    def setUp(self):
        self.rows, self.ledger = fixture()
        for d in self.ledger["decisions"].values():
            d.pop("split")
            d["origins"][0]["target_family_match"] = "unresolved"
            d["chronology"][0]["target_family_match"] = "unresolved"
            for role in ("blind", "withdrawal", "split"):
                d["checks"][role]["status"] = "awaiting_computation" if role == "split" else PENDING
        unit = dict(local_family=d["closed_family"], screen_family=digest("family"),
                    request=digest("binding"), ids=sorted(self.rows))
        self.draft = dict(profile="zahedi-screen/2", members=1, pairs=2, families=1,
                          snapshot=self.ledger["snapshot"], stage=digest("stage"), uses=[])
        self.coverage = dict(units={digest("handle"): unit}, selection=self.ledger["snapshot"],
                             staging=self.draft["stage"], request=digest(["draft only", self.draft]), uses=[])
        self.kw = dict(ledger_pin=digest(self.ledger), reader_pin=digest("reader"),
                       reader=SimpleNamespace(CONTRACT_VERSION_V2="0.2-draft"),
                       manifest_pin=digest("manifest"), guard=lambda: None)

    def bind(self):
        return prepare(self.rows, self.ledger, self.draft, self.coverage, **self.kw)

    def test_successor(self):
        original = deepcopy((self.ledger, self.coverage))
        ledger, bound = self.bind()
        self.assertEqual(original, (self.ledger, self.coverage))
        self.assertEqual(bound["request"], self.kw["manifest_pin"])
        self.assertEqual(ledger["reader_contract"], "0.2-draft")
        self.assertFalse(reconcile(self.rows, ledger, digest(ledger), lambda: None)[2])
        self.kw["reader_pin"] = digest("other reader")
        self.assertNotEqual(ledger["recipe"], self.bind()[0]["recipe"])

    def test_reject_placeholder_drift_or_unexpected_reader(self):
        self.kw["manifest_pin"] = self.coverage["request"]
        with self.assertRaises(ValueError):
            self.bind()
        self.kw["manifest_pin"] = digest("manifest")
        self.kw["reader"].CONTRACT_VERSION_V2 = "unknown"
        with self.assertRaises(ValueError):
            self.bind()
        self.kw["reader"].CONTRACT_VERSION_V2 = "0.2-draft"
        self.draft["members"] = 2
        self.coverage["request"] = digest(["draft only", self.draft])
        with self.assertRaises(ValueError):
            self.bind()

    def test_prior_decision_or_missing_evidence(self):
        d = next(iter(self.ledger["decisions"].values()))
        for role, status in (("blind", "passed"), ("source", PENDING)):
            before = deepcopy(d["checks"])
            d["checks"][role]["status"] = status
            self.kw["ledger_pin"] = digest(self.ledger)
            with self.assertRaises(ValueError):
                self.bind()
            d["checks"] = before
