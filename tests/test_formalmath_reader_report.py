"""Synthetic disk framing and replay checks."""
from hashlib import sha256
import unittest

from lean_corpus.track_e.formalmath_admission import digest, frame
from lean_corpus.track_e.formalmath_reader_report import check_completion


class ReaderReport(unittest.TestCase):
    def setUp(self):
        self.expected = dict(epoch=digest(1), receipt=digest(2), manifest=digest(3), count=1)
        self.report = dict(withdrawal_epoch=digest(1), receipt=digest(2),
                           exported_manifest=digest(3), admitted=1)
        self.raw = frame(self.report)
        self.pin = digest(self.report)

    def test_wire_and_object(self):
        self.assertEqual(check_completion(self.raw, self.pin, **self.expected), self.report)
        with self.assertRaisesRegex(ValueError, "report commitment"):
            check_completion(self.raw, sha256(self.raw).hexdigest(), **self.expected)

    def test_equivalent_json_is_insufficient(self):
        for raw in (self.raw.rstrip(), self.raw + b"\n", b" " + self.raw,
                    b'{"admitted":1,' + self.raw[1:]):
            with self.subTest(raw=raw), self.assertRaisesRegex(ValueError, "frame"):
                check_completion(raw, self.pin, **self.expected)

    def test_rebinding(self):
        for key in self.expected:
            changed = dict(self.expected)
            changed[key] = 2 if key == "count" else digest("other")
            with self.subTest(key=key), self.assertRaises(ValueError):
                check_completion(self.raw, self.pin, **changed)

    def test_boolean_count(self):
        bad = dict(self.report, admitted=True)
        with self.assertRaisesRegex(ValueError, "admitted count"):
            check_completion(frame(bad), digest(bad), **self.expected)
