"""Two independent ephemeral signing keys. No production inputs."""
from pathlib import Path
import subprocess
import tempfile
import unittest

from lean_corpus.track_e import formalmath_validity as v
from lean_corpus.track_e.formalmath_admission import digest, frame
from lean_corpus.track_e.formalmath_withdrawals import epoch


class TestValidity(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.keys = {}
        for auth in v.ORIGINAL:
            f = self.work / auth
            subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(f)],
                           check=True, capture_output=True)
            self.keys[auth] = b" ".join(f.with_suffix(".pub").read_bytes().split()[:2])

    def fixture(self, auth):
        args = dict(policy=digest(1), request=digest(2), staging=digest(3))
        docs = []
        for i, (start, end) in enumerate(((1, 50), (20, 100), (70, 150))):
            doc = dict(args, schema=v.STATUS, registry=digest([i]), generation=2+i,
                       statuses={digest(4): "active", digest(5): "pending"},
                       issued=start, expires=end)
            doc["epoch"] = epoch(doc)
            docs.append(doc)
        original = dict(args, schema=v.ORIGINAL[auth], authority=auth, scope=v.SCOPE,
                        issued=10, expires=50, generation=2, sha256=digest("decisions"),
                        epoch=docs[0]["epoch"], subset=digest(6), coverage="complete",
                        audit="complete")
        links, prev = [], None
        params = dict(key=self.keys[auth], authority=auth, limit=150)
        for i, (old, new) in enumerate(zip(docs, docs[1:])):
            review = digest(["evidence", i])
            req = v.request(original, old, new, previous=prev, review=review, **params)
            t = new["issued"] + 1
            prev = dict(req, issued=t, effective=t)
            raw = frame(prev)
            sig = subprocess.run(["ssh-keygen", "-Y", "sign", "-n", v.NAMESPACE,
                                  "-f", str(self.work/auth)], input=raw, capture_output=True,
                                 check=True).stdout
            links.append((new, review, raw, sig, t+1))
        return dict(params, manifest=original, initial=docs[0], links=links,
                    tip=v.checksum(links[-1][2]), work=self.work, guard=lambda: None, now=100)

    def test_continuity(self):
        for auth in v.ORIGINAL:
            kw = self.fixture(auth)
            self.assertEqual(v.chain(**kw)["generation"], 4)
            a, b = kw["links"]
            first = dict(kw, links=[a], tip=v.checksum(a[2]), now=50)
            self.assertEqual(v.chain(**first)["generation"], 3)
            for bad in (dict(first, now=100), dict(first, links=[]), dict(kw, now=150),
                        dict(kw, now=71), dict(kw, links=[b]), dict(kw, links=[a]),
                        dict(kw, links=[a, a]), dict(kw, limit=149), dict(kw, tip=digest("fork")),
                        dict(kw, links=[a, (*b[:4], 100)]),
                        dict(kw, links=[a, (*b[:3], a[3], b[4])]),
                        dict(kw, links=[a, (*b[:3], b"", b[4])]),
                        dict(kw, links=[a, (b[0], a[1], *b[2:])]),
                        dict(kw, key=next(x for k, x in self.keys.items() if k != auth)),
                        dict(kw, manifest=dict(kw["manifest"], subset=digest("change")))):
                with self.assertRaises(ValueError):
                    v.chain(**bad)

    def test_changed_hold(self):
        for auth in v.ORIGINAL:
            kw = self.fixture(auth)
            d = kw["links"][1][0]
            d["statuses"][digest(5)] = "active"
            d["epoch"] = epoch(d)
            with self.assertRaises(ValueError):
                v.chain(**kw)
