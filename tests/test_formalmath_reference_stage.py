"""Bounded synthetic byte streams only."""
import hashlib
import io
import os
from pathlib import Path
import tempfile
import unittest

from lean_corpus.track_e import formalmath_reference_stage as stage
from lean_corpus.track_e.formalmath_queue import digest


class Transport(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.data = {n: n.encode() for n in stage.LIMITS}
        self.files = {n: dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
                      for n, b in self.data.items()}
        self.opts = dict(previous=digest("old"), manifest=digest("current"))
        self.expected = digest(stage._binding(self.files, **self.opts))
        self.calls = []

    def run_stage(self, fail=None, guard=lambda: None):
        def open_member(name):
            self.calls.append(name)
            if name == fail:
                raise InterruptedError
            return io.BytesIO(self.data[name])
        return stage.receive(self.root, self.files, expected=self.expected,
                             open_member=open_member, guard=guard, **self.opts)

    def test_resume_rehash_and_no_redownload(self):
        with self.assertRaises(InterruptedError):
            self.run_stage(fail=stage.STREAMS[2])
        self.assertFalse((self.root / "complete.json").exists())
        self.calls.clear()
        self.assertFalse(self.run_stage()["activated"])
        self.assertEqual(self.calls, list(stage.STREAMS[2:]))
        self.calls.clear()
        self.run_stage()
        self.assertFalse(self.calls)

    def test_changed_generation(self):
        with self.assertRaises(InterruptedError):
            self.run_stage(fail=stage.STREAMS[0])
        self.opts["manifest"] = digest("next")
        self.expected = digest(stage._binding(self.files, **self.opts))
        with self.assertRaisesRegex(ValueError, "reservation"):
            self.run_stage()

    def test_bad_size_and_digest(self):
        n = "plan.json"
        for raw in (b"small", b"x"*len(n), b"oversized-content"):
            self.data[n] = raw
            with self.assertRaises(ValueError):
                self.run_stage()
            self.assertFalse((self.root / n).exists())

    def test_unknown_name(self):
        self.files["../extra"] = self.files["plan.json"]
        with self.assertRaisesRegex(ValueError, "scope"):
            self.run_stage()

    def test_link(self):
        with self.assertRaises(InterruptedError):
            self.run_stage(fail=stage.STREAMS[0])
        (self.root / "streams" / stage.STREAMS[0]).symlink_to(self.root / "plan.json")
        with self.assertRaises(OSError):
            self.run_stage()

    def test_closed_member_loss(self):
        self.run_stage()
        self.calls.clear()
        (self.root / "sources.json").unlink()
        with self.assertRaisesRegex(ValueError, "missing"):
            self.run_stage()
        self.assertFalse(self.calls)

    def test_closed_member_corruption(self):
        self.run_stage()
        name = self.root / "plan.json"
        name.chmod(0o600)
        name.write_bytes(b"Z"*len(self.data[name.name]))
        name.chmod(0o400)
        with self.assertRaisesRegex(ValueError, "digest"):
            self.run_stage()

    def test_guard_before_completion(self):
        def stop():
            if (self.root / "streams" / stage.STREAMS[-1]).exists():
                raise InterruptedError
        with self.assertRaises(InterruptedError):
            self.run_stage(guard=stop)
        self.assertFalse((self.root / "complete.json").exists())

    def test_exposed_directory(self):
        os.chmod(self.root, 0o750)
        with self.assertRaisesRegex(ValueError, "private"):
            self.run_stage()
