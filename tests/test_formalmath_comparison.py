"""Disposable synthetic signers only."""
import subprocess
import unittest

import test_formalmath_custody as fixture
from lean_corpus.track_e import formalmath_comparison as c

a = fixture.a


class Comparison(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture.Custody.setUpClass()
        cls.addClassCleanup(fixture.Custody.doClassCleanups)
        cls.key = fixture.Custody.work/"other"
        subprocess.run(["/usr/bin/ssh-keygen", "-q", "-t", "ed25519", "-N", "",
                        "-C", "synthetic", "-f", str(cls.key)], check=True)
        cls.pub = b" ".join(cls.key.with_suffix(".pub").read_bytes().split()[:2])

    def setUp(self):
        self.f = f = fixture.Custody()
        f.setUp()
        self.ref = f.assemble()
        self.challenge = dict(request=f.coverage["request"], staging=f.coverage["staging"],
                              coverage=a.digest(f.coverage), reference=self.ref["manifest_pin"],
                              authority=c.AUTHORITY, key=c.original.checksum(self.pub),
                              source_key=c.original.checksum(f.pub),
                              policy=c.revision(self.ref["policy"]), epoch=self.ref["current_epoch"],
                              generation=3, nonce=a.digest("one"))
        self.pin = a.digest(self.challenge)

    def packet(self, *, key=None, ns=c.NAMESPACE, data=None, **changes):
        raw = self.ref["data"] if data is None else data
        header = dict(self.f.manifest, authority=c.AUTHORITY, scope="comparison-only",
                      schema=c.NAMESPACE, policy=self.challenge["policy"], challenge=self.pin,
                      generation=3, bytes=len(raw), sha256=c.original.checksum(raw),
                      subset=a.digest(sorted(self.f.coverage["units"])))
        header.update(changes)
        body = a.frame(header)
        sig = subprocess.run(["/usr/bin/ssh-keygen", "-Y", "sign", "-q", "-n", ns,
                              "-f", str(key or self.key)], input=body, capture_output=True,
                             check=True).stdout
        return dict(manifest=body, manifest_pin=c.original.checksum(body),
                    signature=sig, decisions=raw, refresh=lambda: (self.pin, 30))

    def compare(self, params):
        f = self.f
        return c.compare(f.rows, f.ledger, f.coverage, self.ref, self.challenge,
                         self.pin, self.pub, **params)

    def test_agreement_no_credit(self):
        raw = a.frame(dict(self.f.group, members=list(reversed(self.f.group["members"]))))
        packet = self.packet(data=raw)
        for _ in range(2):
            self.assertEqual(self.compare(packet), dict(families=1, members=2, admitted=0))

    def test_wrong_signer_namespace_and_cross_request(self):
        for change in [dict(key=self.f.key), dict(ns=c.original.SCHEMA),
                       dict(request=a.digest("other")), dict(authority="zahedi"),
                       dict(policy=self.ref["policy"]), dict(epoch=a.digest("stale")),
                       dict(challenge=a.digest("prior")), dict(generation=2),
                       dict(issued=31), dict(expires=30), dict(expires=41)]:
            with self.subTest(field=list(change)), self.assertRaises(ValueError):
                self.compare(self.packet(**change))

    def test_forged_coverage_omission_and_failed_audit(self):
        for change in [dict(coverage="partial"), dict(audit="failed"),
                       dict(data=self.ref["data"] * 2), dict(subset=a.digest([])),
                       dict(data=a.frame(dict(self.f.group, members=self.f.group["members"][:1]))),
                       dict(data=a.frame(dict(self.f.group, withdrawal="pending")))]:
            with self.subTest(field=list(change)), self.assertRaises(ValueError):
                self.compare(self.packet(**change))

    def test_held_family_cannot_be_promoted(self):
        self.ref = self.f.assemble([dict(self.f.group, disposition="pending")])
        self.challenge["reference"] = self.ref["manifest_pin"]
        self.pin = a.digest(self.challenge)
        with self.assertRaisesRegex(ValueError, "disagreement"):
            self.compare(self.packet(subset=a.digest([]), data=a.frame(self.f.group)))

    def test_tamper_and_revocation_during_comparison(self):
        packet = self.packet()
        with self.assertRaises(ValueError):
            self.compare(dict(packet, decisions=packet["decisions"] + b" "))
        for stop in [(self.pin, 40), (a.digest("revoked"), 31)]:
            current = iter([(self.pin, 30), stop])
            with self.assertRaises(ValueError):
                self.compare(dict(packet, refresh=lambda: next(current)))
