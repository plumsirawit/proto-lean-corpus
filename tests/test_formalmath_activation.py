"""Interruptions, expiry, source loss and idempotence on invented inputs."""
from pathlib import Path
import tempfile
import unittest

from lean_corpus.track_e.formalmath_activation import checked_term, digest


class Activation(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.path = Path(d.name)
        self.sources = {k: digest(["original", k]) for k in "abc"}
        self.baseline = dict(sources=self.sources, reload=digest("reload"), issued=1, expires=10)
        self.now = 5
        self.inputs = dict(folder=self.path, baseline=self.baseline,
                           predecessor=digest(self.baseline), tips={k: digest(k) for k in "abc"},
                           verify=lambda k, t, n: (self.sources[k], 10, 4, 20),
                           reload=lambda: digest("reload"), guard=lambda: None,
                           clock=lambda: self.now, adopt=True)

    def test_missing_or_invalid(self):
        for change in (dict(tips={"a": digest("a")}), dict(reload=lambda: digest("other")),
                       dict(verify=lambda k, t, n: (self.sources[k], 10, 4, 10 if k == "c" else 20)),
                       dict(adopt=False)):
            with self.assertRaises(ValueError):
                checked_term(**dict(self.inputs, **change))
        self.assertFalse(list(self.path.glob("term-*.json")))
        self.now = 10
        with self.assertRaises(ValueError):
            checked_term(**self.inputs)

    def test_interrupt_and_retry(self):
        def interrupt():
            if list(self.path.glob("term-*.json")):
                raise InterruptedError()
        with self.assertRaises(InterruptedError):
            checked_term(**dict(self.inputs, guard=interrupt))
        a = checked_term(**self.inputs)
        self.now = 10
        self.assertEqual(a, checked_term(**dict(self.inputs, adopt=False)))
        self.assertEqual(len(list(self.path.glob("term-*.json"))), 1)
        b = dict(self.inputs, predecessor=digest(a), tips={k: digest([k]) for k in "abc"},
                 verify=lambda k, t, n: (a["tips"][k], 20, 9, 30))
        self.assertEqual(checked_term(**b)["generation"], 2)
        with self.assertRaises(ValueError):
            checked_term(**self.inputs)
        self.now = 30
        with self.assertRaises(ValueError):
            checked_term(**dict(b, adopt=False))

    def test_interrupt_before_commit(self):
        def fail(k, t, n):
            raise InterruptedError()
        with self.assertRaises(InterruptedError):
            checked_term(**dict(self.inputs, verify=fail))
        self.assertFalse(list(self.path.glob("term-*.json")))
        self.assertEqual(checked_term(**self.inputs)["generation"], 1)
