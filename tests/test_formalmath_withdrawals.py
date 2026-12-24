"""Synthetic receipts only. Never read a production registry or signing key."""

import base64
from copy import deepcopy
import hashlib
import unittest

from lean_corpus.track_e import formalmath_withdrawals as w
from lean_corpus.track_e.formalmath_admission import digest, frame


class WithdrawalReview(unittest.TestCase):
    def setUp(self):
        from test_formalmath_custody import Custody
        Custody.setUpClass()
        self.addCleanup(Custody.doClassCleanups)
        self.t = t = Custody()
        t.setUp()
        self.root, self.mid, self.alias = map(digest, ["root", "middle", "alias"])
        self.nodes = {}
        def node(k, parents):
            self.nodes[k] = dict(state="active", reviewed=True, evidence=digest([k]),
                                 identities=[k], parents=parents)
        node(self.root, [])
        self.nodes[self.root]["identities"].append(self.alias)
        node(self.mid, [self.root])
        self.k, self.other = t.rows
        node(self.k, [self.mid])
        node(self.other, [self.mid])
        self.r = dict(schema="euler-provenance-v2", policy=digest("policy"),
                      previous=digest("previous"), generation=2, scope="private-formal-screening",
                      review=digest("review"), coverage=digest(t.coverage), ledger=digest(t.ledger),
                      nodes=self.nodes, actions={k: k for k in t.rows},
                      withdrawn=[], objections=[], holds=[], issued=10, expires=50)
        self.inputs = dict(current_policy=digest("policy"), generation=2, now=30, guard=lambda: None)

    def issue(self, **inputs):
        return w.issue(self.r, self.t.coverage, self.t.ledger,
                       **(dict(self.inputs, registry_pin=digest(self.r)) | inputs))

    def renewal(self, **kwargs):
        from lean_corpus.track_e.formalmath_renewal import renew
        doc = self.issue()
        review = dict(holds=[], withdrawn=[], objections=[self.alias])
        args = dict(current_policy=digest("amendment"), reviewed=review,
                    registry_pin=digest(self.r), status_pin=digest(doc),
                    evidence_pin=digest("current review"), now=51, expires=70, guard=lambda: None)
        return renew(self.r, self.t.coverage, self.t.ledger, doc, **(args | kwargs))

    def test_renewal_scope_and_ancestry(self):
        old = self.issue()
        reg, doc = self.renewal()
        self.assertEqual(old, self.issue())
        self.assertEqual(reg["previous"], old["epoch"])
        self.assertEqual(doc["generation"], 3)
        self.assertEqual(doc["request"], old["request"])
        self.assertNotEqual(doc["epoch"], old["epoch"])
        self.assertEqual(set(doc["statuses"].values()), {"revoked"})
        with self.assertRaises(ValueError):
            w.issue(reg, self.t.coverage, self.t.ledger, registry_pin=digest(reg),
                    current_policy=old["policy"], generation=3, now=54, guard=lambda: None)

    def test_renewal_stale_or_incomplete(self):
        for delta in [dict(now=9), dict(expires=51), dict(reviewed={}),
                      dict(status_pin=digest("stale")), dict(registry_pin=digest("old"))]:
            with self.assertRaises(ValueError):
                self.renewal(**delta)
        self.r["holds"] = [self.root]
        with self.assertRaises(ValueError):
            self.renewal()

    def test_complete_and_transitive_revocation(self):
        self.assertEqual(set(self.issue()["statuses"].values()), {"active"})
        for key in ["withdrawn", "objections", "holds"]:
            self.r[key] = [self.alias]
            outcome = "pending" if key == "holds" else "revoked"
            self.assertEqual(set(self.issue()["statuses"].values()), {outcome})
            self.r[key] = []
        self.nodes[self.root]["identities"].append(next(iter(w.rights.HISTORICAL_WITHDRAWALS)))
        self.assertEqual(set(self.issue()["statuses"].values()), {"revoked"})

    def test_no_implicit_clearance(self):
        self.nodes[self.root].pop("reviewed")
        self.assertEqual(set(self.issue()["statuses"].values()), {"pending"})
        del self.nodes[self.root]
        self.assertEqual(set(self.issue()["statuses"].values()), {"pending"})
        self.r["actions"].pop(self.k)
        with self.assertRaises(ValueError):
            self.issue()

    def test_stale_scope_and_cycles(self):
        for change in (dict(generation=1), dict(generation=3), dict(now=50), dict(now=9),
                       dict(current_policy=digest("other")), dict(registry_pin=digest("other"))):
            with self.assertRaises(ValueError):
                self.issue(**change)
        self.nodes[self.root]["parents"] = [self.mid]
        with self.assertRaisesRegex(ValueError, "cyclic"):
            self.issue()

    def test_key_binding(self):
        body = base64.b64decode(self.t.pub.split()[1])
        fp = base64.b64encode(hashlib.sha256(body).digest()).decode().rstrip("=")
        trust = dict(confirmed="owner-direct-session", key=self.t.pub.decode(),
                     purpose="formalmath-screen-v1", authority="zahedi", version=1,
                     fingerprint="SHA256:" + fp)
        self.assertEqual(w.trusted_key(trust, digest(trust)), self.t.pub)
        for field in ("fingerprint", "authority", "confirmed", "purpose"):
            bad = dict(trust, **{field: "wrong"})
            with self.assertRaises(ValueError):
                w.trusted_key(bad, digest(bad))

    def join(self, *, mutate=False):
        doc = self.issue()
        t = self.t
        inputs = dict(self.inputs, registry_pin=digest(self.r))
        t.manifest.update(epoch=doc["epoch"], policy=doc["policy"])
        params = t.assemble()
        for k in ("authority_key", "current_epoch", "policy", "now"):
            del params[k]
        review = dict(features={h: dict(normalized=h, qualified=h, structural=h)
                                for h in t.coverage["units"]},
                      coverage=digest(t.coverage), ledger=digest(t.ledger),
                      holds=[], provenance=[], evidence=digest("family review"))
        calls = []
        def refresh():
            if mutate and calls:
                return self.r, dict(inputs, now=40), t.pub
            calls.append(1)
            return self.r, inputs, t.pub
        return w.ingest_current(t.rows, t.ledger, t.coverage, refresh=refresh,
                                delivered=frame(doc), review=review, review_pin=digest(review),
                                **params)

    def test_join_does_not_assign_splits(self):
        old = deepcopy(self.t.ledger)
        out = self.join()
        self.assertEqual(self.t.ledger, old)
        for d in out["decisions"].values():
            self.assertEqual(d["checks"]["withdrawal"]["status"], "passed")
            self.assertNotIn("split", d)
        with self.assertRaisesRegex(ValueError, "authority changed"):
            self.join(mutate=True)

    def test_strictest_family_and_lifetime(self):
        self.r["objections"] = [self.k]
        with self.assertRaisesRegex(ValueError, "disagreement"):
            self.join()
        self.t.group["withdrawal"] = "revoked"
        out = self.join()
        self.assertEqual({d["checks"]["withdrawal"]["status"]
                          for d in out["decisions"].values()}, {"failed"})
        self.t.manifest["expires"] = 51
        with self.assertRaisesRegex(ValueError, "lifetime"):
            self.join()
