"""Synthetic controls for the exhaustive audit. No private data."""
import hashlib
import random
import unittest

from lean_corpus.track_e import formalmath_audit_bits as bits
from lean_corpus.track_e import formalmath_audit_compare as scalar
from lean_corpus.track_e.formalmath_admission import digest, frame


def fixture(channel, n, rows):
    rng = random.Random(91)
    key = b"F" * 32
    def tag(i):
        return scalar._seal(key, digest(i))
    candidates, expected = {}, {}
    pool = list(range(128))
    for i in range(n):
        h = digest(i)
        size = (0, 1, 3, 8, 10, 31, 64, 128)[i % 8]
        terms = list(map(digest, rng.sample(pool, size)))
        candidates[h] = dict(name_hash=h, surface=h, structural=h, subtrees=terms, windows=terms)
    lines = []
    for j in range(rows):
        row = [tag(j), [tag(j + 1), sorted(map(tag, rng.sample(pool, j % 33)))]]
        if channel == "surface":
            row.insert(1, j)
        lines.append(frame(row))
    # Full overlap forces carries up through bit seven. Empty members never trigger.
    row = [tag(n + rows), [tag(n + rows), sorted(map(tag, pool))]]
    if channel == "surface":
        row.insert(1, rows)
    lines.append(frame(row))
    for i, h in enumerate(candidates):
        expected[h] = [i < rows, 1 <= i <= rows, bool(i % 8)]
    return dict(selection={"members": {digest("family"): list(candidates)}},
                candidates=candidates, expected=expected, lines=lines,
                key=key, channel=channel, count=len(lines),
                file_pin=hashlib.sha256(b"".join(lines)).hexdigest(), guard=lambda: None)


class BitAudit(unittest.TestCase):
    def test_every_boundary_against_sorted_intersections(self):
        for channel in ("surface", "type"):
            for a in range(33):
                for b in range(33):
                    minimum = bits._minimum(channel, a, b)
                    for x in range(min(a, b) + 1):
                        self.assertEqual(x >= minimum,
                                         scalar.triggered(channel, range(a), range(a-x, a-x+b)))

    def test_multiword_carry_and_empty(self):
        for channel in ("surface", "type"):
            case = fixture(channel, 1025, 7)
            self.assertEqual(bits.check_channel(**case), scalar.check_channel(**case))
            self.assertEqual(bits.check_channel(**fixture(channel, 1, 0))["comparisons"], 1)

    def test_planted_disagreement(self):
        for index in range(3):
            for i in (0, 1, 63, 64, 128):
                case = fixture("surface", 129, 2)
                case["expected"][digest(i)][index] ^= True
                with self.assertRaisesRegex(ValueError, "disagreement"):
                    bits.check_channel(**case)

    def test_coverage_and_stop(self):
        case = fixture("type", 4, 65)
        for change in [dict(count=65), dict(count=67), dict(file_pin=digest("bad")),
                       dict(key=b"K"), dict(expected={}), dict(selection={"members": {}})]:
            with self.assertRaises(ValueError):
                bits.check_channel(**(case | change))
        def stop():
            raise RuntimeError("stop")
        with self.assertRaisesRegex(RuntimeError, "stop"):
            bits.check_channel(**(case | dict(guard=stop)))
        terms = case["candidates"][digest(1)]["subtrees"]
        terms.extend(terms)
        with self.assertRaisesRegex(ValueError, "candidate features"):
            bits.check_channel(**case)

    def test_mixed_hits(self):
        # Each row has its own independent decision, with no final perfect overlap.
        for channel in ("surface", "type"):
            for size in (0, 1, 3, 8, 10, 31, 32, 128):
                case = fixture(channel, 81, 0)
                key = case["key"]
                terms = sorted(scalar._seal(key, digest(i)) for i in range(size))
                tag = scalar._seal(key, digest(999))
                row = [tag, [tag, terms]]
                if channel == "surface":
                    row.insert(1, 0)
                line = frame(row)
                case.update(lines=[line], file_pin=hashlib.sha256(line).hexdigest())
                for h, item in case["candidates"].items():
                    parts = sorted(scalar._seal(key, token) for token in item["windows"])
                    case["expected"][h] = [False, False, scalar.triggered(channel, parts, terms)]
                self.assertEqual(bits.check_channel(**case), scalar.check_channel(**case))
