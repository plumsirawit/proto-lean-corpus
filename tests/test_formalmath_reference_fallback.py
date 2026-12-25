"""Artificial renderer fixtures only."""
from hashlib import sha256, blake2b
import json
from unicodedata import normalize
import unittest

from lean_corpus.track_e.formalmath_reference_fallback import historical, MARKER


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()


def pin(value):
    return sha256(value).hexdigest()


def synthetic(key, terms):
    def seal(x):
        return blake2b(sha256(encode(x)).digest(), key=key, digest_size=24).hexdigest()
    words = [normalize("NFC", t) for t in terms]
    return [seal(words), sorted({seal(words[i:i+5]) for i in range(max(1, len(words)-4))})]


class Fallback(unittest.TestCase):
    def setUp(self):
        self.rows = [[pin(b"one"), 0, [["a", MARKER]]],
                     [pin(b"two"), 0, [["b", "e\u0301", "c", MARKER, "x", "y"]]]]
        original = [[pin(b"one"), 0, [["a", "by", MARKER]]],
                    [pin(b"two"), 0, [["b", "e\u0301", "c", "by", MARKER, "x", "y"]]]]
        before = b"".join(encode(row) + b"\n" for row in original)
        self.options = dict(original_pin=pin(before), length=len(before), key=b"R"*32,
                            primary=synthetic, guard=lambda: None)

    def verify(self):
        raw = b"".join(encode(row) + b"\n" for row in self.rows)
        return historical(raw, transport_pin=pin(raw), **self.options)

    def test_exact_and_sealed(self):
        result = self.verify()
        self.assertEqual(len(result.splitlines()), 2)
        self.assertNotIn(b"elided", result)
        self.assertNotIn(b'"by"', result)

    def test_bad_elision(self):
        for terms in (["x"], ["by", MARKER], [MARKER, MARKER], [MARKER, "\x01extra"]):
            self.rows[0][2] = [terms]
            with self.assertRaises(ValueError):
                self.verify()

    def test_marker_moved(self):
        self.rows[0][2][0].reverse()
        with self.assertRaisesRegex(ValueError, "commitment"):
            self.verify()

    def test_reordered_rows(self):
        self.rows.reverse()
        with self.assertRaisesRegex(ValueError, "commitment"):
            self.verify()

    def test_bad_primary(self):
        self.options["primary"] = lambda k, t: None
        with self.assertRaisesRegex(ValueError, "disagreement"):
            self.verify()

    def test_no_comparison_without_pin(self):
        self.options["original_pin"] = pin(b"wrong")
        self.options["primary"] = lambda k, t: self.fail()
        with self.assertRaisesRegex(ValueError, "commitment"):
            self.verify()
