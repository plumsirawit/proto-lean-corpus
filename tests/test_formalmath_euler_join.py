"""Disposable identities and generated rows only."""
import unittest

import test_formalmath_euler_authority as fixture
from lean_corpus.track_e import formalmath_euler_join as join
from lean_corpus.track_e.formalmath_admission import digest, frame
from lean_corpus.track_e.formalmath_custody import checksum
from lean_corpus.track_e.formalmath_split import assign


class EulerJoin(unittest.TestCase):
    def setUp(self):
        self.f = f = fixture.EulerAuthority()
        self.addCleanup(f.doCleanups)
        f.setUp()
        self.t = f.t

    def packet(self, groups=None):
        f, t = self.f, self.t
        audit = dict(binding=f.binding, decisions=checksum(t.assemble(groups)["data"]),
                     sample=digest(1), comparison=digest(2), containment=digest(3))
        f.audit = digest(audit)
        return dict(**f.signed(groups=groups), binding=f.binding, audit=audit, audit_pin=f.audit,
                    trust_pin=f.pin, delivered=frame(f.status), policy_inputs=f.policy_inputs,
                    refresh=f.refresh, work=t.work, guard=lambda: None)

    def run_join(self, opts):
        t = self.t
        return join.ingest(t.rows, t.ledger, t.coverage, self.f.review, **opts)

    def test_split_requires_current_review(self):
        before = digest(self.t.ledger)
        opts = self.packet()
        result = self.run_join(opts)
        self.assertEqual(digest(self.t.ledger), before)
        self.assertEqual(result, self.run_join(opts))
        self.assertTrue(all("split" not in d for d in result["decisions"].values()))
        findings = dict(scope="private-train-only", ledger=digest(result),
                        epoch=result["withdrawal_epoch"], evidence=digest(1),
                        held_families=[], material_findings=0)
        for held in ([], [self.t.group["family"]]):
            findings["held_families"] = held
            out = assign(self.t.rows, result, findings, digest(findings), lambda: None, now=30)
            self.assertTrue(all(("split" in d) == (not held) for d in out["decisions"].values()))

    def test_bound_controls(self):
        opts = self.packet()
        for change in (dict(binding=digest("other")), dict(delivered=b"{}"),
                       dict(audit=dict(opts["audit"], containment=digest("other"))),
                       dict(trust_pin=digest("other")), dict(signature=b"wrong")):
            with self.assertRaises(ValueError):
                self.run_join(opts | change)

    def test_dispositions(self):
        for state in ("label-dev", "pending", "exclude"):
            result = self.run_join(self.packet([dict(self.t.group, disposition=state)]))
            for d in result["decisions"].values():
                self.assertNotEqual(d["checks"]["blind"]["status"], "passed")
                if state == "label-dev":
                    self.assertEqual(d["chronology"][0]["target_family_match"], "dev")

    def test_late_expiry(self):
        calls = []
        def refresh():
            key, registry, args = self.f.refresh()
            calls.append(True)
            return key, registry, dict(args, now=40 if len(calls) == 3 else 30)
        with self.assertRaisesRegex(ValueError, "changed join authority"):
            self.run_join(self.packet() | dict(refresh=refresh))
