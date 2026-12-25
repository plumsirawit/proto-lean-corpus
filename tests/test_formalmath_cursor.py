import sys
import unittest
from hashlib import sha256
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from formalmath_cursor import continuation, remaining


class Cursor(unittest.TestCase):
    def test_resume(self):
        data = b"a\nb\r\nc"
        h = sha256(b"b\r\n").hexdigest()
        cursor = continuation(4, 9, {4, 5}, [(5, 2, h)], 1)
        self.assertEqual(cursor, (5, 2, h))
        self.assertEqual(list(remaining(data, *cursor[1:])), [(3, b"c")])
        self.assertEqual(list(remaining(data[:-1], 2, h)), [])
        self.assertEqual(continuation(5, 6, {5}, [], 2), (6, 0, None))
        self.assertEqual(len(list(remaining(data, 0, None))), 3)

    def test_reject_drift(self):
        h = "a" * 64
        for visited, selected in [({4, 6}, []), ({4}, []), ({4, 5}, [(4, 1, h)]),
                                  ({4}, [(4, True, h)]), ({4}, [(4, 2, "x")])]:
            with self.assertRaises(ValueError):
                continuation(4, 7, visited, selected, 1)
        with self.assertRaises(ValueError):
            continuation(4, 6, {4}, [(4, 1, h), (4, 1, h)], 2)
        for n in (1, 2, -1):
            with self.assertRaises(ValueError):
                list(remaining(b"a", n, h))
