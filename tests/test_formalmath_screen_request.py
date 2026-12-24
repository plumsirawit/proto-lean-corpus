import unittest
from hashlib import sha256

from lean_corpus.common import canonical, digest
from lean_corpus.track_e.formalmath_screen_request import bind_local, project_batches


def packet(n, family=None, action=None):
    stage, h = digest(["stage", n]), digest(n)
    family = family or h
    x = dict(surface=h, structural=h, name_hash=h, environment=h, source_review=h,
             origins=[h, h], windows=[h], subtrees=[], dependencies=[])
    e = dict(role="proof_supervision", handle=h, staging=stage, family=family,
             ids=[action or h], environment=h, candidate=x, local_only="private")
    row = dict(handle=h, family=family, role=e["role"], binding=digest(e), **x)
    return stage, {h: e}, sha256((canonical(row) + "\n").encode()).hexdigest()


class ScreeningProjection(unittest.TestCase):
    def run_batches(self, *args):
        return project_batches(args, selection=digest("selection"), guard=lambda: None)

    def test_reload(self):
        out = self.run_batches(packet(1), packet(2))
        self.assertEqual(out, self.run_batches(packet(2), packet(1)))
        data, stage, units = out
        self.assertNotIn(b"private", data)
        self.assertEqual(len(data.splitlines()), 2)
        ledger = dict(snapshot=digest("selection"), decisions={k: dict(closed_family=k) for k in units})
        bind_local(units, stage, ledger, manifest_pin=digest("manifest"))
        ledger["decisions"].popitem()
        with self.assertRaises(ValueError):
            bind_local(units, stage, ledger, manifest_pin=digest("manifest"))

    def test_reject_unsafe_and_split_inputs(self):
        for second in (packet(1), packet(2, family=digest(1)), packet(2, action=digest(1))):
            with self.assertRaises(ValueError):
                self.run_batches(packet(1), second)
        for field in ("local_only", "extra", "dependencies"):
            step = packet(1)
            item = step[1][digest(1)]
            if field == "local_only":
                item[field] = "changed"
            else:
                item["candidate"][field] = ["unapproved"]
            with self.assertRaises(ValueError):
                self.run_batches(step)
