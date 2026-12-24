import copy
import hashlib
import json
import unittest

from lean_corpus.track_e.formalmath_reference_sources import SourceCoverage, POPULATIONS


def fixture():
    index, empty, good = {}, [], []
    for name, (files, diag, unresolved, emitted) in POPULATIONS.items():
        rows = [[hashlib.sha256(f"{name}-{i}".encode()).hexdigest(),
                 int(i < diag), int(i >= unresolved)] for i in range(files)]
        index[name] = rows
        empty.extend(r[0] for r in rows[:unresolved])
        good.extend(r[0] for r in rows[unresolved:])
    return index, empty, good


def check(index):
    raw = json.dumps(index).encode()+b"\n"
    return SourceCoverage(raw, expected=hashlib.sha256(raw).hexdigest(), guard=lambda: None)


class SourceTest(unittest.TestCase):
    def test_population(self):
        idx, empty, good = fixture()
        coverage = check(idx)
        for pop, rows in idx.items():
            for group, errors, count in rows:
                if count:
                    coverage.observe(pop+"_surface", [group, errors, [["x"]]])
        for stream, groups in (("scoped_native", empty[:-2]+good[:18]),
                               ("fallback", empty[-2:]), ("scoped_common", good[:6])):
            for group in groups:
                coverage.observe(stream, [group, 0, [["x"]]])
        self.assertEqual(coverage.finish(), dict(files=1160, recovered=39))

    def test_omitted_file(self):
        idx, _, _ = fixture()
        idx["mini"].pop(0)
        with self.assertRaises(ValueError):
            check(idx)

    def test_duplicate(self):
        idx, _, _ = fixture()
        idx["mini"][1] = copy.copy(idx["mini"][0])
        with self.assertRaises(ValueError):
            check(idx)

    def test_group_order(self):
        idx, _, good = fixture()
        with self.assertRaises(ValueError):
            check(idx).observe("mini_surface", [good[1], 1, [["x"]]])

    def test_unbound_source(self):
        with self.assertRaises(ValueError):
            check(fixture()[0]).observe("fallback", ["0"*64, 0, [["x"]]])

    def test_unresolved_supplement(self):
        idx, empty, _ = fixture()
        with self.assertRaises(ValueError):
            check(idx).observe("scoped_native", [empty[0], 1, [["x"]]])
