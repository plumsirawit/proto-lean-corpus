"""Synthetic renewal controls. No signing or live data."""
import unittest
import test_formalmath_withdrawals as fixtures
from lean_corpus.track_e.formalmath_admission import digest
from lean_corpus.track_e.formalmath_renewal_review import check_source, check_draft


class RenewalReview(unittest.TestCase):
    def setUp(self):
        f = fixtures.WithdrawalReview()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.f = f
        self.old = f.issue()
        self.review = dict(withdrawn=[], holds=[], objections=[])
        self.signed = dict(self.old, authority="zahedi", scope="candidate-screening-only",
                           audit="complete", coverage="complete", issued=15, expires=45)
        self.reg, self.doc = f.renewal(now=30, current_policy=f.r["policy"], reviewed=self.review)
        self.kw = dict(review_pin=digest("current review"), deadline=70, now=32, guard=lambda: None)

    def source(self, **changes):
        f = self.f
        return check_source(f.r, f.t.coverage, f.t.ledger, self.old, self.signed,
                            **(dict(authority="zahedi", registry_pin=digest(f.r),
                                    policy=f.r["policy"], review=self.review, now=32,
                                    guard=lambda: None) | changes))

    def test_separate_authorities(self):
        self.assertEqual(set(self.source().values()), {"active"})
        with self.assertRaises(ValueError):
            self.source(authority="euler-formalmath")
        self.signed.update(authority="euler-formalmath", generation=2)
        self.source(authority="euler-formalmath")
        self.signed["generation"] = 3
        with self.assertRaises(ValueError):
            self.source(authority="euler-formalmath")

    def test_expiry_and_changed_review(self):
        for kw in [dict(now=45), dict(now=14), dict(review=dict(self.review, holds=[self.f.root]))]:
            with self.assertRaises(ValueError):
                self.source(**kw)
        self.signed["epoch"] = self.doc["epoch"]
        with self.assertRaises(ValueError):
            self.source()

    def test_no_activation(self):
        result = check_draft(self.f.r, self.old, self.reg, self.doc, **self.kw)
        self.assertEqual(result["uses"], [])
        self.assertFalse(result["activated"])
        self.assertTrue(result["requires_current_screening"])

    def test_mutations(self):
        for r, d, kw in [(dict(self.reg, holds=[self.f.root]), self.doc, {}),
                         (self.reg, dict(self.doc, statuses={}), {}),
                         (self.reg, self.doc, dict(deadline=71)),
                         (self.reg, self.doc, dict(now=50)),
                         (self.reg, self.doc, dict(review_pin=digest("other")))]:
            with self.assertRaises(ValueError):
                check_draft(self.f.r, self.old, r, d, **(self.kw | kw))
