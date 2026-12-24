"""Synthetic cross-request replay with disposable local keys."""
import unittest

import test_formalmath_comparison as fixture
from lean_corpus.track_e.formalmath_historical_replay import replay

a = fixture.a


class HistoricalReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture.Comparison.setUpClass()
        cls.addClassCleanup(fixture.Comparison.doClassCleanups)

    def case(self, index):
        t = fixture.Comparison()
        t.setUp()
        f = t.f
        request = a.digest(["request", index])
        f.manifest["request"] = f.coverage["request"] = request
        for member in f.group["members"]:
            handle = member["handle"]
            new = member["handle"] = a.digest([handle, index])
            unit = f.coverage["units"][new] = f.coverage["units"].pop(handle)
            old, = unit["ids"]
            row = f.rows.pop(old)
            row["goals"].append(str(index))
            key = row["pair_id"] = a.literal_id(row["goals"], row["tactic"])
            unit["ids"] = [key]
            f.rows[key] = row
            decisions = f.ledger["decisions"]
            decisions[key] = dict(decisions.pop(old), row=a.digest(row))
        f.ledger["inventory"] = a.digest(f.rows)
        t.ref = f.assemble()
        t.challenge.update(request=request, reference=t.ref["manifest_pin"],
                           coverage=a.digest(f.coverage), nonce=a.digest(index))
        t.pin = a.digest(t.challenge)
        packet = t.packet()
        del packet["refresh"]
        return dict(rows=f.rows, ledger=f.ledger, coverage=f.coverage,
                    challenge=t.challenge, public=t.pub, reference=t.ref, **packet)

    def setUp(self):
        self.cases = {v["coverage"]["request"]: v for v in map(self.case, range(3))}
        self.roster = {k: a.digest(v["challenge"]) for k, v in self.cases.items()}
        self.pin = a.digest(self.roster)

    def run_check(self, refresh=None):
        return replay(self.roster, self.pin, self.cases.__getitem__,
                      refresh or (lambda: (self.pin, 30)))

    def test_all_three_no_credit(self):
        self.assertEqual(self.run_check(), dict(requests=3, members=6, actions=6,
                                               request_families=3, admitted=0, activated=False))

    def test_omission(self):
        self.roster.popitem()
        self.pin = a.digest(self.roster)
        with self.assertRaisesRegex(ValueError, "roster"):
            self.run_check()

    def test_substitution(self):
        first, _, last = sorted(self.cases)
        self.cases[last] = self.cases[first]
        with self.assertRaisesRegex(ValueError, "substitution"):
            self.run_check()

    def test_late_expiry_and_revocation(self):
        for changed in [(self.pin, 40), (a.digest("revoked"), 30)]:
            states = iter([(self.pin, 30)] * 12 + [changed])
            with self.assertRaisesRegex(ValueError, "stale"):
                self.run_check(lambda: next(states))
