import tempfile
import unittest
from pathlib import Path

from lean_corpus.track_e.formalmath_queue import Queue, digest


class Restart(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.clock = 1
        self.plan = {"units": ["x", "y"]}
        self.q = self.open_queue()

    def open_queue(self):
        return Queue(self.root, self.plan, pin=digest(self.plan), deadline=10,
                     guard=lambda: None, clock=lambda: self.clock)

    def test_interruption_retry_and_restart(self):
        def stop():
            (self.root / "STOP").touch()
            return 1
        with self.assertRaises(InterruptedError):
            self.q.run(0, "check", stop, self.assertTrue, revision="first")
        (self.root / "STOP").unlink()
        with self.assertRaises(ValueError):
            self.open_queue().run(0, "check", self.fail, self.assertTrue, revision="first")
        self.assertEqual(self.open_queue().run(0, "check", lambda: 1, self.assertTrue,
                                               revision="stop lifted"), (1, True))
        self.assertEqual(self.open_queue().run(0, "check", self.fail, self.assertTrue,
                                               revision="again"), (1, False))

    def test_deadline_and_claim(self):
        with self.q.claim("worker"), self.assertRaises(BlockingIOError):
            with self.q.claim("worker"):
                self.fail()
        self.clock = 10
        with self.assertRaises(InterruptedError):
            self.q.run(0, "worker", self.fail, self.fail, revision="late")

    def test_count_first_transition_only(self):
        first = dict(family="A", pairs=["x", "y"])
        self.assertEqual(self.q.publish_local(first, self.assertTrue, limit=2), 2)
        self.assertEqual(self.open_queue().publish_local(first, self.assertTrue, limit=2), 0)
        with self.assertRaises(ValueError):
            self.q.publish_local(dict(family="B", pairs=["x"]), self.assertTrue, limit=4)
        with self.assertRaises(BlockingIOError):
            self.q.publish_local(dict(family="B", pairs=["z"]), self.assertTrue, limit=2)
        with self.assertRaises(AssertionError):
            self.q.publish_local(first, self.fail, limit=2)
