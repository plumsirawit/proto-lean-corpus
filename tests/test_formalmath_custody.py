"""Synthetic family decisions signed by a disposable test-only identity."""
from copy import deepcopy
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from test_formalmath_admission import fixture, a
from lean_corpus.track_e import formalmath_custody as c


class Custody(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.work = Path(cls.tmp.name)
        cls.key = cls.work/"test"
        subprocess.run(["/usr/bin/ssh-keygen", "-q", "-t", "ed25519", "-N", "",
                        "-C", "synthetic", "-f", str(cls.key)], check=True)
        cls.pub = b" ".join(cls.key.with_suffix(".pub").read_bytes().split()[:2])

    def setUp(self):
        self.rows, self.ledger = fixture()
        units, members = {}, []
        for i, (k, d) in enumerate(self.ledger["decisions"].items()):
            del d["split"]
            for field in ("blind", "withdrawal"):
                d["checks"][field]["status"] = "awaiting_evidence"
            d["checks"]["split"]["status"] = "awaiting_computation"
            for item in (d["chronology"][0], d["origins"][0]):
                item["target_family_match"] = "unresolved"
            handle, binding, family = map(a.digest, [("handle", i), ("binding", i), ("fam", i)])
            units[handle] = dict(request=binding, local_family=d["closed_family"],
                                 screen_family=family, ids=[k])
            members.append(dict(handle=handle, binding=binding, family=family))
        self.coverage = dict(request=a.digest("request"), selection=self.ledger["snapshot"],
                             staging=a.digest("stage"), units=units, uses=[])
        self.group = dict(family=a.digest("closed"), members=members,
                          disposition="continue", withdrawal="active")
        self.manifest = dict(schema=c.SCHEMA, authority="zahedi", scope="candidate-screening-only",
                             request=self.coverage["request"], staging=self.coverage["staging"],
                             issued=20, expires=40, epoch=a.digest("epoch"), policy=a.digest("policy"),
                             coverage="complete", audit="complete")

    def assemble(self, groups=None):
        if groups is None:
            groups = [self.group]
        data = b"".join(map(a.frame, groups))
        approved = [m["handle"] for g in groups for m in g["members"]
                    if g["disposition"] == "continue" and g["withdrawal"] == "active"]
        manifest = a.frame(dict(self.manifest, bytes=len(data), sha256=c.checksum(data),
                                subset=a.digest(sorted(approved))))
        sig = subprocess.run(["/usr/bin/ssh-keygen", "-Y", "sign", "-q", "-n", c.SCHEMA,
                              "-f", str(self.key)], input=manifest, capture_output=True,
                             check=True).stdout
        return dict(manifest=manifest, signature=sig, data=data, ledger_pin=a.digest(self.ledger),
                    coverage_pin=a.digest(self.coverage), manifest_pin=c.checksum(manifest),
                    authority_key=self.pub, current_epoch=a.digest("epoch"), policy=a.digest("policy"),
                    now=30, work=self.work, guard=lambda: None)

    def run_join(self, **params):
        return c.ingest(self.rows, self.ledger, self.coverage, **params)

    def test_complete_still_held(self):
        old = deepcopy(self.ledger)
        out = self.run_join(**self.assemble())
        self.assertEqual(self.ledger, old)
        for d in out["decisions"].values():
            self.assertEqual(d["checks"]["blind"]["status"], "passed")
            self.assertNotIn("split", d)
            self.assertEqual(d["checks"]["withdrawal"]["status"], "awaiting_evidence")
        self.assertFalse(a.reconcile(self.rows, out, a.digest(out), lambda: None)[2])

    def test_nonproduction_states(self):
        for state, withdrawal, expected in [
            ("pending", "active", "awaiting_evidence"), ("exclude", "active", "failed"),
            ("label-dev", "active", "awaiting_evidence"), ("continue", "revoked", "failed"),
            ("continue", "pending", "awaiting_evidence")]:
            self.group.update(disposition=state, withdrawal=withdrawal)
            out = self.run_join(**self.assemble())
            self.assertEqual({d["checks"]["blind"]["status"] for d in out["decisions"].values()},
                             {expected})

    def test_tamper_expiry_and_authentication(self):
        p = self.assemble()
        for change in [dict(data=p["data"]+b" "), dict(signature=b"bad"),
                       dict(manifest_pin=a.digest("other")), dict(now=40), dict(now=19),
                       dict(current_epoch=a.digest("stale")), dict(policy=a.digest("wrong")),
                       dict(coverage_pin=a.digest("drift")), dict(ledger_pin=a.digest("drift"))]:
            with self.assertRaises(ValueError):
                self.run_join(**(p | change))

    def test_signed_but_incomplete(self):
        for field in ("coverage", "audit", "request", "staging", "authority", "scope"):
            original = self.manifest[field]
            self.manifest[field] = "different"
            with self.assertRaises(ValueError):
                self.run_join(**self.assemble())
            self.manifest[field] = original

    def test_crosswalk_and_no_other_fields(self):
        x, y = self.group["members"]
        for members in [[x], [x, x], [x, dict(y, binding=a.digest("wrong"))],
                        [x, dict(y, family=x["family"])], [x, dict(y, extra="forbidden")]]:
            with self.assertRaises(ValueError):
                self.run_join(**self.assemble([dict(self.group, members=members)]))
        with self.assertRaises(ValueError):
            self.run_join(**self.assemble([dict(self.group, extra="forbidden")]))
        with self.assertRaisesRegex(ValueError, "split family"):
            self.run_join(**self.assemble([dict(self.group, members=[x]),
                                         dict(self.group, family=a.digest("other"), members=[y])]))

    def test_stop(self):
        def stop():
            raise InterruptedError
        with self.assertRaises(InterruptedError):
            self.run_join(**(self.assemble() | dict(guard=stop)))
