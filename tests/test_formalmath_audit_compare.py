"""Synthetic audit controls. Never load private samples or reference rows."""
import hashlib
import unittest

from lean_corpus.track_e import formalmath_audit_compare as check
from lean_corpus.track_e.formalmath_admission import digest, frame


class AuditComparison(unittest.TestCase):
    def test_exact_thresholds(self):
        self.assertTrue(check.triggered("surface", range(8), range(1, 10)))  # 7/10
        self.assertFalse(check.triggered("surface", range(8), range(1, 11)))
        for a, b in [(range(10), range(1, 41)), (range(1, 41), range(10))]:
            self.assertTrue(check.triggered("surface", a, b))
        self.assertFalse(check.triggered("surface", range(10), range(2, 42)))
        self.assertTrue(check.triggered("type", range(4), range(1, 20)))
        self.assertFalse(check.triggered("type", range(4), range(2, 20)))
        self.assertFalse(check.triggered("type", range(20), range(4)))
        self.assertFalse(check.triggered("surface", [], []))

    def setUp(self):
        self.key = b"K" * 32
        self.a, self.b = digest("a"), digest("b")
        self.selection = {"members": {digest("one"): [self.a, self.b]}}
        self.candidates = {k: dict(name_hash=k, surface=k, structural=k,
                                   subtrees=[k], windows=[k]) for k in (self.a, self.b)}
        self.expected = {self.a: [True, False, True], self.b: [False, True, False]}

    def sealed(self, s):
        return hashlib.blake2b(bytes.fromhex(s), key=self.key, digest_size=24).hexdigest()

    def run_check(self, channel="surface", size=1, **changes):
        a, b = self.sealed(self.a), self.sealed(self.b)
        row = [a, 0, [b, [a]]] if channel == "surface" else [a, [b, [a]]]
        data = [frame(row)] * size
        args = dict(selection=self.selection, candidates=self.candidates,
                    expected=self.expected, lines=iter(data), key=self.key, channel=channel,
                    file_pin=hashlib.sha256(b"".join(data)).hexdigest(), count=len(data),
                    guard=lambda: None)
        return check.check_channel(**(args | changes))

    def test_overflow_and_full_member_checks(self):
        self.assertEqual(self.run_check(size=2001)["comparisons"], 4002)
        self.assertEqual(self.run_check("type")["comparisons"], 2)
        with self.assertRaisesRegex(ValueError, "member coverage"):
            self.run_check(candidates={self.a: self.candidates[self.a]})

    def test_planted_miss_and_false_positive(self):
        for field in range(3):
            changed = self.expected[self.a].copy()
            changed[field] = not changed[field]
            for channel in ("surface", "type"):
                with self.assertRaisesRegex(ValueError, "disagreement"):
                    self.run_check(channel, expected=self.expected | {self.a: changed})

    def test_truncation_tamper_and_stop(self):
        for change in (dict(lines=[]), dict(size=2, count=1), dict(file_pin=digest("wrong")),
                       dict(key=b"short"), dict(key=b"Z"*32)):
            with self.assertRaises(ValueError):
                self.run_check(**change)
        def stop():
            raise RuntimeError("stopped")
        with self.assertRaisesRegex(RuntimeError, "stopped"):
            self.run_check(guard=stop)
