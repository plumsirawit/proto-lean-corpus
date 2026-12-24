"""Synthetic Euler authority only. No production key or reference access."""
import base64
from copy import deepcopy
import hashlib
import subprocess
import unittest

import test_formalmath_withdrawals as fixtures
from lean_corpus.track_e import formalmath_euler_authority as e
from lean_corpus.track_e import formalmath_custody as old
from lean_corpus.track_e.formalmath_admission import frame, digest


class EulerAuthority(unittest.TestCase):
    def setUp(self):
        self.f = f = fixtures.WithdrawalReview()
        self.addCleanup(f.doCleanups)
        f.setUp()
        self.t = t = f.t
        self.policy_inputs = tuple(map(digest, ["base", "procedure", "reference", "audit"]))
        f.r["policy"] = f.inputs["current_policy"] = e.policy(*self.policy_inputs)
        self.status = f.issue()
        self.review = dict(features={h: dict(normalized=h, qualified=h, structural=h)
                                     for h in t.coverage["units"]}, holds=[], provenance=[],
                           coverage=digest(t.coverage), ledger=digest(t.ledger),
                           evidence=digest("family review"))
        self.key = t.work / "euler"
        subprocess.run(["/usr/bin/ssh-keygen", "-q", "-t", "ed25519", "-N", "",
                        "-C", "synthetic", "-f", str(self.key)], check=True)
        pub = " ".join(self.key.with_suffix(".pub").read_text().split()[:2])
        fp = hashlib.sha256(base64.b64decode(pub.split()[1])).digest()
        self.trust = dict(key=pub, fingerprint="SHA256:" + base64.b64encode(fp).decode().rstrip("="),
                          authority=e.AUTHORITY, purpose=e.NAMESPACE, confirmed="independent",
                          revoked=False)
        self.pin = digest(self.trust)
        self.audit = digest("independent audit")
        self.bind()

    def bind(self):
        self.binding = e.freeze(self.t.coverage, self.t.ledger, self.review, self.status, self.pin)

    def refresh(self):
        return self.trust, self.f.r, dict(self.f.inputs, registry_pin=digest(self.f.r))

    def signed(self, *, key=None, ns=e.NAMESPACE, groups=None, **change):
        t = self.t
        assembled = t.assemble(groups)
        import json
        m = dict(json.loads(assembled["manifest"]), authority=e.AUTHORITY, schema=e.NAMESPACE,
                 binding=self.binding, generation=self.status["generation"],
                 epoch=self.status["epoch"], policy=self.status["policy"], audit_pin=self.audit)
        raw = frame(m | change)
        sig = subprocess.run(["/usr/bin/ssh-keygen", "-Y", "sign", "-q", "-n", ns,
                              "-f", str(key or self.key)], input=raw, capture_output=True,
                             check=True).stdout
        return dict(manifest=raw, signature=sig, manifest_pin=e.checksum(raw), data=assembled["data"])

    def verify(self, **kwargs):
        opts = dict(binding=self.binding, trust_pin=self.pin, refresh=self.refresh,
                    audit_pin=self.audit, work=self.t.work, guard=lambda: None,
                    policy_inputs=self.policy_inputs)
        return e.verify(self.t.coverage, self.t.ledger, self.review, **(opts | kwargs))

    def test_only_aggregate_no_admission(self):
        before = deepcopy(self.t.ledger)
        pkt = self.signed()
        result = self.verify(**pkt)
        self.assertEqual(result["passing"], 2)
        self.assertEqual(result["admitted"], 0)
        self.assertEqual(before, self.t.ledger)
        self.assertEqual(result, self.verify(**pkt))

    def test_no_authority_fallback(self):
        for change in (dict(key=self.t.key), dict(ns=old.SCHEMA), dict(authority="zahedi"),
                       dict(schema=old.SCHEMA)):
            with self.assertRaises(ValueError):
                self.verify(**self.signed(**change))
        pkt = self.signed()
        with self.assertRaises(ValueError):
            old.authenticate(pkt["manifest"], pkt["signature"], authority_key=self.t.pub,
                             manifest_pin=pkt["manifest_pin"], work=self.t.work)

    def test_signed_scope_and_subset(self):
        for field in ("request", "staging", "policy", "epoch", "binding", "subset",
                      "audit_pin", "coverage", "audit"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.verify(**self.signed(**{field: digest("wrong")}))
        for change in (dict(generation=3), dict(issued=31), dict(expires=30), dict(expires=51)):
            with self.assertRaises(ValueError):
                self.verify(**self.signed(**change))

    def test_recheck_on_use(self):
        pkt = self.signed()
        calls = []
        def refresh():
            result = self.refresh()
            if calls:
                return dict(self.trust, revoked=True), *result[1:]
            calls.append(True)
            return result
        for opts in (dict(data=pkt["data"] + b" "), dict(signature=b"invalid"),
                     dict(refresh=refresh), dict(manifest_pin=digest("stale")),
                     dict(policy_inputs=tuple(reversed(self.policy_inputs)))):
            with self.assertRaises(ValueError):
                self.verify(**(pkt | opts))
        self.f.r["objections"] = [self.f.alias]
        with self.assertRaises(ValueError):
            self.verify(**pkt)
        self.status = self.f.issue()
        self.bind()
        with self.assertRaisesRegex(ValueError, "withdrawal mismatch"):
            self.verify(**self.signed())

    def test_linked_members_cannot_split(self):
        self.review["provenance"] = [list(self.t.coverage["units"])]
        self.bind()
        groups = [dict(self.t.group, family=digest(i), members=[m])
                  for i, m in enumerate(self.t.group["members"])]
        with self.assertRaisesRegex(ValueError, "split family"):
            self.verify(**self.signed(groups=groups))

    def test_incomplete_and_held_groups(self):
        g = self.t.group
        for members in (g["members"][:1], g["members"] * 2):
            with self.assertRaises(ValueError):
                self.verify(**self.signed(groups=[dict(g, members=members)]))
        for state in ("pending", "exclude", "label-dev"):
            result = self.verify(**self.signed(groups=[dict(g, disposition=state)]))
            self.assertEqual(result["passing"], 0)

    def test_invalid_trust_even_if_frozen(self):
        original = self.trust
        for change in (dict(confirmed="unverified"), dict(authority="zahedi"),
                       dict(purpose=old.SCHEMA), dict(revoked=True),
                       dict(fingerprint="SHA256:unknown")):
            self.trust = original | change
            self.pin = digest(self.trust)
            self.bind()
            with self.assertRaises(ValueError):
                self.verify(**self.signed())
